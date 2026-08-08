"""A tiny LLM boundary with a deterministic offline implementation.

The production adapter is deliberately an interface: students can connect any
current provider without changing the rest of the course project.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import re
from typing import Any, Protocol


@dataclass(frozen=True)
class StructuredReply:
    answer: str
    confidence: float
    tags: list[str]

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, indent=2)


class LLMClient(Protocol):
    def complete(self, prompt: str, *, system: str = "") -> str:
        """Return plain text for a prompt."""

    def complete_structured(self, prompt: str) -> StructuredReply:
        """Return an application-owned, validated response object."""


class MockLLMClient:
    """Deterministic client used in class, CI, and homework grading."""

    def __init__(self, knowledge: dict[str, str] | None = None) -> None:
        self.knowledge = knowledge or {
            "退款": "退款通常在审核通过后 1–3 个工作日原路返回。",
            "运费": "订单满 99 元免基础运费，偏远地区规则以结算页为准。",
            "库存": "库存以工具查询结果为准，请提供商品编号。",
        }

    def complete(self, prompt: str, *, system: str = "") -> str:
        normalized = re.sub(r"\s+", " ", prompt).strip()
        for keyword, answer in self.knowledge.items():
            if keyword in normalized:
                return answer
        if "总结" in normalized:
            body = normalized.split("：", 1)[-1]
            return f"要点：{body[:80]}"
        return "我目前没有足够依据回答，请补充上下文或调用相应工具。"

    def complete_structured(self, prompt: str) -> StructuredReply:
        answer = self.complete(prompt)
        refused = "没有足够依据" in answer
        tags = [key for key in self.knowledge if key in prompt] or ["需澄清"]
        return StructuredReply(
            answer=answer,
            confidence=0.2 if refused else 0.82,
            tags=tags,
        )


def parse_structured_reply(payload: str | dict[str, Any]) -> StructuredReply:
    """Validate a provider response at the application boundary."""

    raw = json.loads(payload) if isinstance(payload, str) else payload
    if not isinstance(raw, dict):
        raise ValueError("structured reply must be a JSON object")
    answer = raw.get("answer")
    confidence = raw.get("confidence")
    tags = raw.get("tags")
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("answer must be a non-empty string")
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
        raise ValueError("confidence must be between 0 and 1")
    if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
        raise ValueError("tags must be a list of strings")
    return StructuredReply(answer.strip(), float(confidence), tags)
