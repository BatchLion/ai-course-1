"""第38课：真实本地门、超时、必需门清单与安全 RC 制品。"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Any, Callable


REQUIRED_GATES = ("doctor", "links", "quality", "secrets", "security", "tests")
VERSION_PATTERN = re.compile(r"^v\d+\.\d+\.\d+-rc1$")
SECRET_MARKERS = (b"test_secret_do_not_use", b"sk-", b"password=", b"token=")


@dataclass(frozen=True)
class GateSpec:
    name: str
    command: tuple[str, ...]
    timeout_seconds: float


@dataclass(frozen=True)
class GateResult:
    name: str
    status: str
    exit_code: int | None


def run_gate(spec: GateSpec) -> GateResult:
    if spec.name not in REQUIRED_GATES:
        return GateResult(spec.name, "invalid", None)
    if not spec.command or spec.timeout_seconds <= 0:
        return GateResult(spec.name, "invalid", None)
    try:
        completed = subprocess.run(
            list(spec.command),
            capture_output=True,
            check=False,
            text=True,
            timeout=spec.timeout_seconds,
        )
    except subprocess.TimeoutExpired:
        return GateResult(spec.name, "timeout", 124)
    except OSError:
        return GateResult(spec.name, "unavailable", 127)
    return GateResult(spec.name, "passed" if completed.returncode == 0 else "failed", completed.returncode)


def execute_required_gates(specs: list[GateSpec]) -> list[GateResult]:
    by_name: dict[str, GateSpec] = {}
    duplicates: set[str] = set()
    for spec in specs:
        if spec.name in by_name:
            duplicates.add(spec.name)
        by_name[spec.name] = spec
    results = []
    for name in REQUIRED_GATES:
        if name in duplicates:
            results.append(GateResult(name, "duplicate", None))
        elif name not in by_name:
            results.append(GateResult(name, "missing", None))
        else:
            results.append(run_gate(by_name[name]))
    for name in sorted(set(by_name) - set(REQUIRED_GATES)):
        results.append(GateResult(name, "unexpected", None))
    return results


def safe_release_path(value: Any) -> bool:
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or path.parts[0] in {"", "."}:
        return False
    if "__pycache__" in path.parts or path.suffix == ".pyc":
        return False
    if path.name.startswith(".env") and path.name != ".env.example":
        return False
    return True


def package_release(version: str, tag: str, files: dict[str, bytes]) -> dict[str, Any]:
    if not VERSION_PATTERN.fullmatch(version):
        return {"error_code": "INVALID_RC_VERSION", "ok": False}
    if tag != version:
        return {"error_code": "TAG_VERSION_MISMATCH", "ok": False}
    if not files:
        return {"error_code": "EMPTY_PACKAGE", "ok": False}
    manifest = []
    for path, content in sorted(files.items()):
        if not safe_release_path(path):
            return {"error_code": "UNSAFE_PACKAGE_PATH", "ok": False}
        if not isinstance(content, bytes) or not content:
            return {"error_code": "EMPTY_PACKAGE_FILE", "ok": False}
        lowered = content.lower()
        if any(marker in lowered for marker in SECRET_MARKERS):
            return {"error_code": "SECRET_DETECTED", "ok": False}
        manifest.append({"path": path, "sha256": hashlib.sha256(content).hexdigest(), "size": len(content)})
    manifest_raw = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {
        "artifact": f"ai-copilot-{version}.zip",
        "manifest": manifest,
        "manifest_sha256": hashlib.sha256(manifest_raw).hexdigest(),
        "ok": True,
        "tag": tag,
        "version": version,
    }


def gate_contract_errors(gates: list[GateResult]) -> list[str]:
    names = [gate.name for gate in gates]
    errors = []
    for name in REQUIRED_GATES:
        count = names.count(name)
        if count == 0:
            errors.append(f"missing:{name}")
        elif count > 1:
            errors.append(f"duplicate:{name}")
    errors.extend(f"unexpected:{name}" for name in sorted(set(names) - set(REQUIRED_GATES)))
    return sorted(errors)


def run_release(specs: list[GateSpec], builder: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    # 在信任边界内执行门，不接收调用者预填的 GateResult。
    gates = execute_required_gates(specs)
    contract_errors = gate_contract_errors(gates)
    non_passed = sorted(
        f"{gate.status}:{gate.name}"
        if gate.status in {"duplicate", "missing", "unexpected"}
        else gate.name
        for gate in gates
        if gate.status != "passed"
    )
    failed = sorted(set(contract_errors + non_passed))
    if failed:
        return {"artifact": None, "exit_code": 1, "failed_gates": failed, "packaged": False, "status": "BLOCKED"}
    package = builder()
    if not package.get("ok"):
        return {
            "artifact": None,
            "exit_code": 2,
            "failed_gates": [package.get("error_code", "PACKAGE_FAILED")],
            "packaged": False,
            "status": "BLOCKED",
        }
    manifest_bound = (
        package.get("tag") == package.get("version")
        and isinstance(package.get("manifest_sha256"), str)
        and len(package["manifest_sha256"]) == 64
        and bool(package.get("manifest"))
    )
    if not manifest_bound:
        return {"artifact": None, "exit_code": 2, "failed_gates": ["MANIFEST_BINDING_FAILED"], "packaged": False, "status": "BLOCKED"}
    return {
        "artifact": package["artifact"],
        "exit_code": 0,
        "failed_gates": [],
        "manifest_bound": True,
        "manifest_entries": len(package["manifest"]),
        "packaged": True,
        "status": "RELEASED",
        "version": package["version"],
    }


def local_gate_specs(*, failing: str | None = None) -> list[GateSpec]:
    specs = []
    for name in REQUIRED_GATES:
        exit_code = 1 if name == failing else 0
        specs.append(GateSpec(name, (sys.executable, "-c", f"raise SystemExit({exit_code})"), 1.0))
    return specs


def main() -> None:
    files = {"README.md": b"offline runbook", "app.py": b"print('mock')"}
    calls = {"count": 0}

    def builder() -> dict[str, Any]:
        calls["count"] += 1
        return package_release("v1.0.0-rc1", "v1.0.0-rc1", files)

    blocked = run_release(local_gate_specs(failing="quality"), builder)
    calls_after_blocked = calls["count"]
    released = run_release(local_gate_specs(), builder)
    timeout_gate = run_gate(
        GateSpec("security", (sys.executable, "-c", "import time; time.sleep(0.2)"), 0.02)
    )
    output = {
        "blocked": blocked,
        "builder_calls_while_blocked": calls_after_blocked,
        "lesson": 38,
        "released": released,
        "timeout_gate_status": timeout_gate.status,
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
