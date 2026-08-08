"""第40课：真实监督本地 provider 子进程，透明切换同 case Mock。"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Sequence


CASE_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
PROVIDERS = {"real", "mock"}
SIMULATIONS = {"success", "timeout", "failure"}
LOCAL_SLOW_PROVIDER_SECONDS = 1.5


def validate_demo_args(case_id: str, provider: str, timeout: float, simulate: str) -> None:
    if not isinstance(case_id, str) or not CASE_PATTERN.fullmatch(case_id):
        raise ValueError("invalid_case_id")
    if provider not in PROVIDERS:
        raise ValueError("invalid_provider")
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0.05 <= timeout <= 60:
        raise ValueError("timeout_must_be_between_0.05_and_60")
    if simulate not in SIMULATIONS:
        raise ValueError("invalid_simulation")


def _timeout_text(timeout: float) -> str:
    return format(float(timeout), ".12g")


def provider_command(case_id: str, provider: str, simulate: str) -> list[str]:
    """使用当前解释器和已解析脚本路径，避免依赖调用者的 cwd。"""
    validate_demo_args(case_id, provider, 1.0, simulate)
    script = Path(__file__).resolve(strict=True)
    return [
        sys.executable,
        str(script),
        "--worker",
        "--case",
        case_id,
        "--provider",
        provider,
        "--simulate",
        simulate,
    ]


def fallback_command(case_id: str, timeout: float) -> list[str]:
    """返回从任意 cwd 可执行、保持同 case/同超时阈值的 Mock 命令参数列表。"""
    validate_demo_args(case_id, "mock", timeout, "success")
    script = Path(__file__).resolve(strict=True)
    return [
        sys.executable,
        str(script),
        "--case",
        case_id,
        "--provider",
        "mock",
        "--timeout",
        _timeout_text(timeout),
        "--simulate",
        "success",
    ]


def _parse_provider_output(stdout: str, *, case_id: str, provider: str) -> dict[str, Any] | None:
    try:
        payload = json.loads(stdout)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(payload, dict):
        return None
    if payload.get("case_id") != case_id or payload.get("provider") != provider:
        return None
    expected_ref = f"episodes/{case_id}.json"
    if payload.get("evidence_ref") != expected_ref or payload.get("result") != "answer-ready":
        return None
    return payload


def run_demo(
    *,
    case_id: str,
    provider: str,
    timeout: float,
    simulate: str,
) -> dict[str, Any]:
    """实际启动一个本地 provider 子进程，由父进程强制超时。"""
    validate_demo_args(case_id, provider, timeout, simulate)
    base: dict[str, Any] = {
        "case_id": case_id,
        "provider": provider,
        "timeout_seconds": float(timeout),
    }
    command = provider_command(case_id, provider, simulate)
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            check=False,
            text=True,
            timeout=float(timeout),
        )
    except subprocess.TimeoutExpired:
        return {
            **base,
            "exit_code": 2,
            "fallback_command": fallback_command(case_id, timeout) if provider == "real" else None,
            "status": "LIVE_TIMEOUT" if provider == "real" else "MOCK_TIMEOUT",
        }

    if completed.returncode != 0:
        return {
            **base,
            "error_code": "PROVIDER_FAILED",
            "exit_code": completed.returncode,
            "fallback_command": fallback_command(case_id, timeout) if provider == "real" else None,
            "status": "LIVE_FAILED" if provider == "real" else "MOCK_FAILED",
        }
    payload = _parse_provider_output(completed.stdout, case_id=case_id, provider=provider)
    if payload is None:
        return {
            **base,
            "error_code": "INVALID_PROVIDER_OUTPUT",
            "exit_code": 4,
            "fallback_command": fallback_command(case_id, timeout) if provider == "real" else None,
            "status": "LIVE_FAILED" if provider == "real" else "MOCK_FAILED",
        }
    return {
        **base,
        "evidence_ref": payload["evidence_ref"],
        "exit_code": 0,
        "mode_disclosed": True,
        "status": "LIVE_SUCCESS" if provider == "real" else "MOCK_SUCCESS",
    }


def _provider_worker(case_id: str, provider: str, simulate: str) -> int:
    """离线 provider：可成功、非零失败，或真实挂起等待父进程终止。"""
    validate_demo_args(case_id, provider, 1.0, simulate)
    if simulate == "timeout":
        time.sleep(LOCAL_SLOW_PROVIDER_SECONDS)
    if simulate == "failure":
        return 3
    payload = {
        "case_id": case_id,
        "evidence_ref": f"episodes/{case_id}.json",
        "provider": provider,
        "result": "answer-ready",
    }
    print(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    return 0


def _public_timeout_result(result: dict[str, Any]) -> dict[str, Any]:
    command = result.get("fallback_command")
    if not isinstance(command, list):
        raise RuntimeError("fallback_command_missing")
    script = Path(command[1])
    return {
        "case_id": result["case_id"],
        "exit_code": result["exit_code"],
        "fallback": {
            "case_id": command[command.index("--case") + 1],
            "provider": command[command.index("--provider") + 1],
            "resolvable": script.is_absolute() and script.is_file(),
            "same_timeout": command[command.index("--timeout") + 1]
            == _timeout_text(result["timeout_seconds"]),
            "script": script.name,
        },
        "provider": result["provider"],
        "status": result["status"],
        "timeout_seconds": result["timeout_seconds"],
    }


def showcase() -> dict[str, Any]:
    timeout = 0.4
    live_timeout = run_demo(case_id="faq-07", provider="real", timeout=timeout, simulate="timeout")
    command = live_timeout.get("fallback_command")
    if not isinstance(command, list):
        raise RuntimeError("expected_live_timeout")
    # 从与课程代码无关的目录执行，证明 fallback 不依赖当前工作目录。
    with tempfile.TemporaryDirectory(prefix="lesson40-cwd-") as other_cwd:
        recovered = subprocess.run(
            command,
            capture_output=True,
            check=False,
            cwd=other_cwd,
            text=True,
            timeout=3,
        )
    if recovered.returncode != 0:
        raise RuntimeError("fallback_execution_failed")
    mock_recovery = json.loads(recovered.stdout)
    return {
        "lesson": 40,
        "live_timeout": _public_timeout_result(live_timeout),
        "mock_recovery": mock_recovery,
        "same_episode": live_timeout["case_id"] == mock_recovery["case_id"],
    }


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="第40课离线 Demo Ladder")
    parser.add_argument("--case", default="faq-07")
    parser.add_argument("--provider", choices=sorted(PROVIDERS))
    parser.add_argument("--timeout", type=float, default=0.4)
    parser.add_argument("--simulate", choices=sorted(SIMULATIONS), default="success")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if args.worker:
        return _provider_worker(args.case, args.provider or "mock", args.simulate)
    if args.provider is None:
        output = showcase()
        exit_code = 0
    else:
        try:
            output = run_demo(
                case_id=args.case,
                provider=args.provider,
                timeout=args.timeout,
                simulate=args.simulate,
            )
            exit_code = output["exit_code"]
        except ValueError as exc:
            output = {"error_code": str(exc), "exit_code": 64, "status": "INVALID_ARGUMENT"}
            exit_code = 64
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
