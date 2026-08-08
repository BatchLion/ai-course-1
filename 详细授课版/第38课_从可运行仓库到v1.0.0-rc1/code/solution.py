"""第38课：失败或超时即阻断、全门通过才打包的 RC 发布门。"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class GateResult:
    name: str
    status: str  # passed | failed | timeout


def validate_gates(gates: list[GateResult]) -> None:
    names = [gate.name for gate in gates]
    if not names or len(names) != len(set(names)):
        raise ValueError("gates_must_be_non_empty_and_unique")
    for gate in gates:
        if gate.status not in {"passed", "failed", "timeout"}:
            raise ValueError(f"invalid_gate_status:{gate.name}:{gate.status}")


def package_release(version: str, files: dict[str, bytes]) -> dict[str, Any]:
    if not version.endswith("-rc1"):
        return {"ok": False, "error_code": "INVALID_RC_VERSION"}
    manifest = [
        {
            "path": path,
            "sha256": hashlib.sha256(content).hexdigest(),
            "size": len(content),
        }
        for path, content in sorted(files.items())
    ]
    return {
        "artifact": f"ai-copilot-{version}.zip",
        "manifest": manifest,
        "ok": True,
        "version": version,
    }


def run_release(
    gates: list[GateResult],
    builder: Callable[[], dict[str, Any]],
) -> dict[str, Any]:
    validate_gates(gates)
    failed = sorted(gate.name for gate in gates if gate.status != "passed")
    if failed:
        return {
            "artifact": None,
            "exit_code": 1,
            "failed_gates": failed,
            "packaged": False,
            "status": "BLOCKED",
        }
    package = builder()
    if not package.get("ok"):
        return {
            "artifact": None,
            "exit_code": 2,
            "failed_gates": [package.get("error_code", "PACKAGE_FAILED")],
            "packaged": False,
            "status": "BLOCKED",
        }
    return {
        "artifact": package["artifact"],
        "exit_code": 0,
        "failed_gates": [],
        "manifest_entries": len(package["manifest"]),
        "packaged": True,
        "status": "RELEASED",
        "version": package["version"],
    }


def main() -> None:
    files = {"README.md": b"offline runbook", "app.py": b"print('mock')"}
    calls = {"count": 0}

    def builder() -> dict[str, Any]:
        calls["count"] += 1
        return package_release("v1.0.0-rc1", files)

    blocked = run_release(
        [GateResult("tests", "passed"), GateResult("quality", "failed"), GateResult("security", "passed")],
        builder,
    )
    calls_after_blocked = calls["count"]
    released = run_release(
        [GateResult("tests", "passed"), GateResult("quality", "passed"), GateResult("security", "passed")],
        builder,
    )
    output = {
        "blocked": blocked,
        "builder_calls_while_blocked": calls_after_blocked,
        "lesson": 38,
        "released": released,
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
