"""第40课：透明 Demo Ladder 与同 case 的安全 fallback 命令。"""

from __future__ import annotations

import argparse
import json
import re
import shlex
from typing import Any


CASE_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


def validate_demo_args(case_id: str, provider: str, timeout: int, simulate: str) -> None:
    if not CASE_PATTERN.fullmatch(case_id):
        raise ValueError("invalid_case_id")
    if provider not in {"real", "mock"}:
        raise ValueError("invalid_provider")
    if isinstance(timeout, bool) or not isinstance(timeout, int) or not 1 <= timeout <= 60:
        raise ValueError("timeout_must_be_between_1_and_60")
    if simulate not in {"success", "timeout", "failure"}:
        raise ValueError("invalid_simulation")


def fallback_command(case_id: str, timeout: int) -> str:
    validate_demo_args(case_id, "mock", timeout, "success")
    command = [
        "python3",
        "solution.py",
        "--case",
        case_id,
        "--provider",
        "mock",
        "--timeout",
        str(timeout),
        "--simulate",
        "success",
    ]
    return shlex.join(command)


def run_demo(
    *,
    case_id: str,
    provider: str,
    timeout: int,
    simulate: str,
) -> dict[str, Any]:
    """本地模拟 provider 结果；不会访问网络，也不会真的等待。"""
    validate_demo_args(case_id, provider, timeout, simulate)
    base: dict[str, Any] = {
        "case_id": case_id,
        "provider": provider,
        "timeout_seconds": timeout,
    }
    if simulate == "timeout":
        return {
            **base,
            "exit_code": 2,
            "fallback": fallback_command(case_id, timeout) if provider == "real" else None,
            "status": "LIVE_TIMEOUT" if provider == "real" else "MOCK_TIMEOUT",
        }
    if simulate == "failure":
        return {
            **base,
            "error_code": "PROVIDER_FAILED",
            "exit_code": 3,
            "fallback": fallback_command(case_id, timeout) if provider == "real" else None,
            "status": "LIVE_FAILED" if provider == "real" else "MOCK_FAILED",
        }
    return {
        **base,
        "evidence_ref": f"episodes/{case_id}.json",
        "exit_code": 0,
        "mode_disclosed": True,
        "status": "LIVE_SUCCESS" if provider == "real" else "MOCK_SUCCESS",
    }


def showcase() -> dict[str, Any]:
    live_timeout = run_demo(case_id="faq-07", provider="real", timeout=10, simulate="timeout")
    mock_recovery = run_demo(case_id="faq-07", provider="mock", timeout=10, simulate="success")
    return {
        "lesson": 40,
        "live_timeout": live_timeout,
        "mock_recovery": mock_recovery,
        "same_episode": live_timeout["case_id"] == mock_recovery["case_id"],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="第40课离线 Demo Ladder")
    parser.add_argument("--case", default="faq-07")
    parser.add_argument("--provider", choices=["real", "mock"])
    parser.add_argument("--timeout", type=int, default=10)
    parser.add_argument("--simulate", choices=["success", "timeout", "failure"], default="success")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.provider is None:
        output = showcase()
        exit_code = 0
    else:
        try:
            output = run_demo(case_id=args.case, provider=args.provider, timeout=args.timeout, simulate=args.simulate)
            exit_code = output["exit_code"]
        except ValueError as exc:
            output = {"error_code": str(exc), "exit_code": 64, "status": "INVALID_ARGUMENT"}
            exit_code = 64
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
