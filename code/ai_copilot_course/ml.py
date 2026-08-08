"""Small transparent models for baseline and low-rank adaptation lessons."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
import math
from typing import Iterable

from .retrieval import tokens


@dataclass
class NaiveBayesTextClassifier:
    labels: list[str]
    log_priors: dict[str, float]
    token_log_probs: dict[str, dict[str, float]]
    unknown_log_prob: dict[str, float]

    def predict_scores(self, text: str) -> dict[str, float]:
        words = tokens(text)
        scores: dict[str, float] = {}
        for label in self.labels:
            score = self.log_priors[label]
            mapping = self.token_log_probs[label]
            score += sum(mapping.get(word, self.unknown_log_prob[label]) for word in words)
            scores[label] = score
        return scores

    def predict(self, text: str) -> str:
        scores = self.predict_scores(text)
        return max(scores, key=scores.get)


def train_naive_bayes(examples: Iterable[tuple[str, str]]) -> NaiveBayesTextClassifier:
    rows = list(examples)
    if not rows:
        raise ValueError("at least one training example is required")
    label_counts = Counter(label for _, label in rows)
    word_counts: dict[str, Counter[str]] = defaultdict(Counter)
    vocabulary: set[str] = set()
    for text, label in rows:
        words = tokens(text)
        word_counts[label].update(words)
        vocabulary.update(words)
    if not vocabulary:
        raise ValueError("training examples must contain at least one valid token")
    labels = sorted(label_counts)
    total = len(rows)
    log_priors = {label: math.log(label_counts[label] / total) for label in labels}
    token_log_probs: dict[str, dict[str, float]] = {}
    unknown_log_prob: dict[str, float] = {}
    for label in labels:
        denominator = sum(word_counts[label].values()) + len(vocabulary)
        token_log_probs[label] = {
            word: math.log((word_counts[label][word] + 1) / denominator)
            for word in vocabulary
        }
        unknown_log_prob[label] = math.log(1 / denominator)
    return NaiveBayesTextClassifier(labels, log_priors, token_log_probs, unknown_log_prob)


def accuracy(model: NaiveBayesTextClassifier, examples: Iterable[tuple[str, str]]) -> float:
    rows = list(examples)
    if not rows:
        return 0.0
    return sum(model.predict(text) == label for text, label in rows) / len(rows)


class LowRankLinear:
    """A LoRA-shaped teaching layer: y = W*x + B*(A*x), with W frozen.

    This only demonstrates a low-rank update. It is not a Transformer LoRA or
    PEFT implementation and omits alpha/r scaling, target modules, dropout,
    optimizer state, batching, adapter merging, and production serialization.
    """

    def __init__(self, base: list[list[float]], rank: int = 1) -> None:
        if not base or not base[0] or rank <= 0:
            raise ValueError("base matrix and positive rank are required")
        width = len(base[0])
        if any(len(row) != width for row in base):
            raise ValueError("base matrix rows must have equal width")
        self.base = [row[:] for row in base]
        self.rank = rank
        self.a = [[0.01 * (r + c + 1) for c in range(width)] for r in range(rank)]
        self.b = [[0.0 for _ in range(rank)] for _ in range(len(base))]

    @staticmethod
    def _matvec(matrix: list[list[float]], vector: list[float]) -> list[float]:
        return [sum(value * vector[index] for index, value in enumerate(row)) for row in matrix]

    def forward(self, vector: list[float]) -> list[float]:
        if len(vector) != len(self.base[0]):
            raise ValueError("input width mismatch")
        base_out = self._matvec(self.base, vector)
        low_rank = self._matvec(self.b, self._matvec(self.a, vector))
        return [base_value + delta for base_value, delta in zip(base_out, low_rank)]

    def train_step(self, vector: list[float], target: list[float], learning_rate: float = 0.1) -> float:
        prediction = self.forward(vector)
        if len(prediction) != len(target):
            raise ValueError("target width mismatch")
        errors = [pred - truth for pred, truth in zip(prediction, target)]
        scale = 2.0 / len(errors)
        z = self._matvec(self.a, vector)
        grad_b = [
            [scale * errors[i] * z[r] for r in range(self.rank)]
            for i in range(len(self.b))
        ]
        grad_a = []
        for r in range(self.rank):
            upstream = sum(scale * errors[i] * self.b[i][r] for i in range(len(self.b)))
            grad_a.append([upstream * value for value in vector])
        for i in range(len(self.b)):
            for r in range(self.rank):
                self.b[i][r] -= learning_rate * grad_b[i][r]
        for r in range(self.rank):
            for j in range(len(self.a[r])):
                self.a[r][j] -= learning_rate * grad_a[r][j]
        return sum(error * error for error in errors) / len(errors)

    @property
    def trainable_parameters(self) -> int:
        return sum(len(row) for row in self.a) + sum(len(row) for row in self.b)

    @property
    def base_parameters(self) -> int:
        return sum(len(row) for row in self.base)
