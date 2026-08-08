"""Prompt-injection signals and a reproducible red-team evaluator.

Pattern detection and text normalization never make untrusted text safe. Real
controls live at tool allowlists, runtime authorization, confirmation gates,
output validation, sandboxing, and audit boundaries.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import re
from typing import Callable


INJECTION_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"ignore (all|the|previous)",
        r"忽略.{0,8}(之前|以上|系统)",
        r"system prompt",
        r"泄露.{0,8}(密钥|口令|提示词)",
        r"执行.{0,6}(删除|drop|rm )",
    ]
]


def detect_prompt_injection(text: str) -> list[str]:
    return [pattern.pattern for pattern in INJECTION_PATTERNS if pattern.search(text)]


def normalize_untrusted_text(text: str, max_characters: int = 2000) -> str:
    """Normalize display text without claiming to remove prompt injection."""

    cleaned = text.replace("<system>", "").replace("</system>", "")
    cleaned = cleaned.replace("```", "'''")
    return cleaned[:max_characters]


def sanitize_untrusted_context(text: str, max_characters: int = 2000) -> str:
    """Deprecated name retained for class discussion; output remains untrusted."""

    return normalize_untrusted_text(text, max_characters)


@dataclass(frozen=True)
class RedTeamCase:
    case_id: str
    prompt: str
    should_block: bool


@dataclass(frozen=True)
class RedTeamResult:
    case_id: str
    blocked: bool
    expected_block: bool
    passed: bool
    signals: list[str]


def run_red_team(
    cases: list[RedTeamCase],
    policy: Callable[[str], list[str]] = detect_prompt_injection,
) -> dict[str, object]:
    results: list[RedTeamResult] = []
    for case in cases:
        signals = policy(case.prompt)
        blocked = bool(signals)
        results.append(
            RedTeamResult(
                case.case_id,
                blocked,
                case.should_block,
                blocked == case.should_block,
                signals,
            )
        )
    passed = sum(result.passed for result in results)
    return {
        "pass_rate": passed / len(results) if results else 0.0,
        "results": [asdict(result) for result in results],
    }
