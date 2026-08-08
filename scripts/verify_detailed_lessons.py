#!/usr/bin/env python3
"""Verify the runnable code contract for all detailed lessons."""

from __future__ import annotations

import argparse
import ast
import json
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DETAIL_ROOT = ROOT / "详细授课版"
MANIFEST = DETAIL_ROOT / "manifest.json"
REQUIRED_FILES = (
    "README.md",
    "starter.py",
    "solution.py",
    "test_solution.py",
    "expected_output.json",
)
FORBIDDEN_TEXT = (
    "/Users/",
    "/var/folders/",
    "Documents/Codex",
    "requests.get(",
    "requests.post(",
    "urllib.request",
    "socket.create_connection",
)


def parse_python(path: Path) -> ast.Module:
    return ast.parse(path.read_text("utf-8"), filename=str(path))


def test_count(tree: ast.Module) -> int:
    count = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            count += 1
    return count


def function_count(tree: ast.Module) -> int:
    return sum(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        for node in ast.walk(tree)
    )


def run_command(command: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = os.pathsep.join(
        value for value in (str(ROOT / "code"), env.get("PYTHONPATH", "")) if value
    )
    return subprocess.run(
        command,
        cwd=cwd,
        env=env,
        text=True,
        capture_output=True,
        timeout=timeout,
        check=False,
    )


def verify_lesson(item: dict[str, object]) -> dict[str, object]:
    lesson = int(item["lesson"])
    folder = DETAIL_ROOT / str(item["folder"])
    code_dir = folder / "code"
    errors: list[str] = []

    for name in REQUIRED_FILES:
        if not (code_dir / name).is_file():
            errors.append(f"contract: missing {name}")
    if errors:
        return {"lesson": lesson, "passed": False, "errors": errors}

    readme = (code_dir / "README.md").read_text("utf-8")
    for command in ("python3 solution.py", "python3 -m unittest -q test_solution.py"):
        if command not in readme:
            errors.append(f"contract: README missing command: {command}")
    if "expected_output.json" not in readme:
        errors.append("contract: README must explain expected_output.json")

    starter_text = (code_dir / "starter.py").read_text("utf-8")
    solution_text = (code_dir / "solution.py").read_text("utf-8")
    if starter_text == solution_text:
        errors.append("contract: starter.py must differ from solution.py")
    if not any(marker in starter_text for marker in ("TODO", "NotImplemented", "pass")):
        errors.append("contract: starter.py needs an explicit unfinished marker")

    for name in ("starter.py", "solution.py", "test_solution.py"):
        text = (code_dir / name).read_text("utf-8")
        for marker in FORBIDDEN_TEXT:
            if marker in text:
                errors.append(f"contract: {name} contains forbidden marker {marker!r}")
        try:
            tree = parse_python(code_dir / name)
        except SyntaxError as exc:
            errors.append(f"contract: {name} syntax error: {exc.msg}")
            continue
        if name == "solution.py" and function_count(tree) < 2:
            errors.append("contract: solution.py needs at least two functions")
        if name == "test_solution.py" and test_count(tree) < 3:
            errors.append("contract: test_solution.py needs at least three tests")

    try:
        expected = json.loads((code_dir / "expected_output.json").read_text("utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        errors.append(f"expected: invalid expected_output.json: {exc}")
        expected = None
    if not isinstance(expected, dict) or not expected:
        errors.append("expected: top-level value must be a non-empty object")

    if not errors:
        try:
            run = run_command([sys.executable, "solution.py"], code_dir, timeout=10)
        except subprocess.TimeoutExpired:
            errors.append("run: solution.py timed out after 10 seconds")
        else:
            if run.returncode:
                errors.append(f"run: exit {run.returncode}: {run.stderr.strip()[:300]}")
            else:
                try:
                    actual = json.loads(run.stdout)
                except json.JSONDecodeError as exc:
                    errors.append(f"run: stdout is not one JSON value: {exc}")
                else:
                    if actual != expected:
                        errors.append(f"expected: actual output differs: {actual!r}")

    if not errors:
        try:
            replay = run_command([sys.executable, "solution.py"], code_dir, timeout=10)
        except subprocess.TimeoutExpired:
            errors.append("determinism: second run timed out after 10 seconds")
        else:
            if replay.returncode:
                errors.append(
                    f"determinism: second run exited {replay.returncode}: "
                    f"{replay.stderr.strip()[:300]}"
                )
            elif replay.stdout != run.stdout:
                errors.append("determinism: two clean runs produced different stdout")

    if not errors:
        try:
            tests = run_command(
                [sys.executable, "-m", "unittest", "-q", "test_solution.py"],
                code_dir,
                timeout=20,
            )
        except subprocess.TimeoutExpired:
            errors.append("tests: timed out after 20 seconds")
        else:
            if tests.returncode:
                details = (tests.stderr or tests.stdout).strip()[-500:]
                errors.append(f"tests: exit {tests.returncode}: {details}")

    return {"lesson": lesson, "passed": not errors, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lesson", type=int, action="append", help="verify only selected lesson")
    args = parser.parse_args()
    selected = set(args.lesson or [])

    manifest = json.loads(MANIFEST.read_text("utf-8"))
    items = [item for item in manifest if not selected or int(item["lesson"]) in selected]
    results = [verify_lesson(item) for item in items]
    failures = [result for result in results if not result["passed"]]
    report = {
        "lessons": len(results),
        "passed": len(results) - len(failures),
        "failed": len(failures),
        "failures": failures,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
