#!/usr/bin/env python3
"""Verify the runnable code contract for all 40 detailed lessons."""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DETAIL_ROOT = ROOT / "详细授课版"
MANIFEST = DETAIL_ROOT / "manifest.json"
EXPECTED_LESSONS = set(range(1, 41))
COURSE_FOLDER = re.compile(r"^第(\d{2})课_.+")
TEST_SUMMARY = re.compile(r"Ran\s+(\d+)\s+tests?\s+in\s+")
SKIP_SUMMARY = re.compile(r"skipped=(\d+)")
REQUIRED_FILES = (
    "README.md",
    "starter.py",
    "solution.py",
    "test_solution.py",
    "expected_output.json",
)
README_COMMANDS = (
    "python3 solution.py",
    "python3 -m unittest -q test_solution.py",
)
FORBIDDEN_TEXT = (
    "/Users/",
    "/var/folders/",
    "Documents/Codex",
)
NETWORK_MODULES = {
    "aiohttp",
    "ftplib",
    "http",
    "httpx",
    "imaplib",
    "nntplib",
    "paramiko",
    "poplib",
    "requests",
    "smtplib",
    "socket",
    "telnetlib",
    "urllib3",
    "webbrowser",
    "websocket",
    "websockets",
    "xmlrpc",
}
SUBPROCESS_CALLS = {
    "subprocess.call",
    "subprocess.check_call",
    "subprocess.check_output",
    "subprocess.getoutput",
    "subprocess.getstatusoutput",
    "subprocess.Popen",
    "subprocess.run",
}
LOCAL_SUBPROCESS_LESSONS = {38, 40}
SUSPICIOUS_COMMAND_TOKEN = re.compile(
    r"(?i)(?<![A-Za-z0-9_])(?:curl|wget|bash|zsh|sh|powershell|pwsh|cmd(?:\.exe)?)(?![A-Za-z0-9_])"
)
SAFE_INLINE_PYTHON = re.compile(
    r"(?:raise SystemExit\(\d+\)|import time; time\.sleep\(\d+(?:\.\d+)?\))"
)
SAFE_ENV_KEYS = (
    "LANG",
    "LC_ALL",
    "LC_CTYPE",
    "PATH",
    "SYSTEMROOT",
    "TEMP",
    "TMP",
    "TMPDIR",
    "WINDIR",
)


def parse_python(path: Path) -> ast.Module:
    return ast.parse(path.read_text("utf-8"), filename=str(path))


def dotted_name(node: ast.AST, aliases: dict[str, str] | None = None) -> str:
    aliases = aliases or {}
    if isinstance(node, ast.Name):
        return aliases.get(node.id, node.id)
    if isinstance(node, ast.Attribute):
        parent = dotted_name(node.value, aliases)
        return f"{parent}.{node.attr}" if parent else node.attr
    return ""


def import_aliases(tree: ast.Module) -> dict[str, str]:
    aliases: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for item in node.names:
                bound = item.asname or item.name.split(".", 1)[0]
                aliases[bound] = item.name if item.asname else item.name.split(".", 1)[0]
        elif isinstance(node, ast.ImportFrom) and node.module:
            for item in node.names:
                bound = item.asname or item.name
                aliases[bound] = f"{node.module}.{item.name}"
    return aliases


def imported_modules(tree: ast.Module) -> list[str]:
    modules = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.extend(item.name for item in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.append(node.module)
    return modules


def is_forbidden_network_name(name: str) -> bool:
    root = name.split(".", 1)[0]
    if root in NETWORK_MODULES:
        return True
    if root != "urllib":
        return False
    return not (name == "urllib.parse" or name.startswith("urllib.parse."))


def is_sys_executable(node: ast.AST, aliases: dict[str, str]) -> bool:
    return dotted_name(node, aliases) == "sys.executable"


def allowed_python_subprocess(call: ast.Call, aliases: dict[str, str]) -> bool:
    for keyword in call.keywords:
        if keyword.arg == "shell":
            if not isinstance(keyword.value, ast.Constant) or keyword.value.value is not False:
                return False
    if not call.args:
        return False
    command = call.args[0]
    if not isinstance(command, (ast.List, ast.Tuple)) or len(command.elts) < 2:
        return False
    if not is_sys_executable(command.elts[0], aliases):
        return False
    script = command.elts[1]
    return isinstance(script, ast.Constant) and script.value == "solution.py"


def constant_keyword(call: ast.Call, name: str, expected: object) -> bool:
    for keyword in call.keywords:
        if keyword.arg == name:
            return isinstance(keyword.value, ast.Constant) and keyword.value.value == expected
    return False


def allowed_local_gate_subprocess(
    call: ast.Call,
    aliases: dict[str, str],
    filename: str,
    lesson: int,
) -> bool:
    """Allow only lesson 38's timeout-bounded, no-shell local gate runner."""
    if lesson != 38 or filename != "solution.py":
        return False
    if dotted_name(call.func, aliases) != "subprocess.run" or len(call.args) != 1:
        return False
    if any(keyword.arg is None for keyword in call.keywords):
        return False
    keyword_names = {keyword.arg for keyword in call.keywords}
    if not {"capture_output", "check", "text", "timeout"}.issubset(keyword_names):
        return False
    if not keyword_names.issubset(
        {"capture_output", "check", "text", "timeout", "shell"}
    ):
        return False
    if not (
        constant_keyword(call, "capture_output", True)
        and constant_keyword(call, "check", False)
        and constant_keyword(call, "text", True)
    ):
        return False
    if "shell" in keyword_names and not constant_keyword(call, "shell", False):
        return False
    timeout = next(
        keyword.value for keyword in call.keywords if keyword.arg == "timeout"
    )
    if dotted_name(timeout, aliases) != "spec.timeout_seconds":
        return False
    command = call.args[0]
    return (
        isinstance(command, ast.Call)
        and isinstance(command.func, ast.Name)
        and command.func.id == "list"
        and len(command.args) == 1
        and not command.keywords
        and dotted_name(command.args[0], aliases) == "spec.command"
    )


def positive_lesson40_timeout(node: ast.AST, aliases: dict[str, str]) -> bool:
    if (
        isinstance(node, ast.Constant)
        and isinstance(node.value, (int, float))
        and not isinstance(node.value, bool)
    ):
        return node.value > 0
    return (
        isinstance(node, ast.Call)
        and dotted_name(node.func, aliases) == "float"
        and len(node.args) == 1
        and not node.keywords
        and dotted_name(node.args[0], aliases) == "timeout"
    )


def allowed_lesson40_subprocess(
    call: ast.Call,
    aliases: dict[str, str],
    filename: str,
    lesson: int,
) -> bool:
    """Allow lesson 40's audited local-provider and cross-cwd fallback runs."""
    if lesson != 40 or filename not in {"solution.py", "test_solution.py"}:
        return False
    if dotted_name(call.func, aliases) != "subprocess.run" or len(call.args) != 1:
        return False
    command = call.args[0]
    if not isinstance(command, ast.Name) or command.id != "command":
        return False
    if any(keyword.arg is None for keyword in call.keywords):
        return False
    keyword_names = {keyword.arg for keyword in call.keywords}
    required = {"capture_output", "check", "text", "timeout"}
    if not required.issubset(keyword_names):
        return False
    if not keyword_names.issubset(required | {"cwd", "shell"}):
        return False
    if not (
        constant_keyword(call, "capture_output", True)
        and constant_keyword(call, "check", False)
        and constant_keyword(call, "text", True)
    ):
        return False
    if "shell" in keyword_names and not constant_keyword(call, "shell", False):
        return False
    if "cwd" in keyword_names:
        cwd = next(keyword.value for keyword in call.keywords if keyword.arg == "cwd")
        if not isinstance(cwd, ast.Name) or cwd.id != "other_cwd":
            return False
    timeout = next(keyword.value for keyword in call.keywords if keyword.arg == "timeout")
    return positive_lesson40_timeout(timeout, aliases)


def safe_inline_python_fixture(node: ast.AST) -> bool:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return SAFE_INLINE_PYTHON.fullmatch(node.value) is not None
    if not isinstance(node, ast.JoinedStr) or len(node.values) != 3:
        return False
    prefix, interpolation, suffix = node.values
    return (
        isinstance(prefix, ast.Constant)
        and prefix.value == "raise SystemExit("
        and isinstance(interpolation, ast.FormattedValue)
        and isinstance(interpolation.value, ast.Name)
        and interpolation.value.id == "exit_code"
        and interpolation.conversion == -1
        and interpolation.format_spec is None
        and isinstance(suffix, ast.Constant)
        and suffix.value == ")"
    )


def safe_local_gate_spec(call: ast.Call, aliases: dict[str, str]) -> bool:
    """Accept the deterministic Python fixtures used by lesson 38 and its tests."""
    if len(call.args) != 3 or call.keywords:
        return False
    command = call.args[1]
    timeout = call.args[2]
    if not isinstance(command, (ast.List, ast.Tuple)) or len(command.elts) != 3:
        return False
    executable, flag, inline_code = command.elts
    if not is_sys_executable(executable, aliases):
        return False
    if not isinstance(flag, ast.Constant) or flag.value != "-c":
        return False
    if not safe_inline_python_fixture(inline_code):
        return False
    return (
        isinstance(timeout, ast.Constant)
        and isinstance(timeout.value, (int, float))
        and not isinstance(timeout.value, bool)
        and timeout.value > 0
    )


def policy_violations(tree: ast.Module, filename: str, lesson: int) -> list[str]:
    errors: list[str] = []
    aliases = import_aliases(tree)
    local_subprocess_file = (
        lesson in LOCAL_SUBPROCESS_LESSONS and filename == "solution.py"
    )
    for module in imported_modules(tree):
        if is_forbidden_network_name(module):
            errors.append(f"forbidden network module: {module}")
        root = module.split(".", 1)[0]
        if (
            root == "subprocess"
            and filename != "test_solution.py"
            and not local_subprocess_file
        ):
            errors.append("subprocess is allowed only in test_solution.py")

    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and SUSPICIOUS_COMMAND_TOKEN.search(node.value)
        ):
            errors.append(
                "forbidden command token in string literal: "
                f"{SUSPICIOUS_COMMAND_TOKEN.search(node.value).group(0)}"
            )
        if not isinstance(node, ast.Call):
            continue
        name = dotted_name(node.func, aliases)
        if is_forbidden_network_name(name):
            errors.append(f"forbidden network call: {name}")
        if name in {"os.system", "os.popen", "pty.spawn"}:
            errors.append(f"forbidden external command call: {name}")
        if name.startswith(("os.exec", "os.spawn", "asyncio.create_subprocess")):
            errors.append(f"forbidden external command call: {name}")
        if name in SUBPROCESS_CALLS and not (
            allowed_python_subprocess(node, aliases)
            or allowed_local_gate_subprocess(node, aliases, filename, lesson)
            or allowed_lesson40_subprocess(node, aliases, filename, lesson)
        ):
            errors.append(
                "subprocess may only run [sys.executable, 'solution.py', ...] "
                "without shell=True, except audited lesson 38/40 local runners"
            )
        if (
            lesson == 38
            and filename in {"solution.py", "test_solution.py"}
            and name.rsplit(".", 1)[-1] == "GateSpec"
            and not safe_local_gate_spec(node, aliases)
        ):
            errors.append(
                "lesson 38 GateSpec must use a fixed sys.executable -c fixture "
                "and a positive timeout"
            )
        if name == "__import__" and node.args:
            target = node.args[0]
            if (
                isinstance(target, ast.Constant)
                and isinstance(target.value, str)
                and is_forbidden_network_name(target.value)
            ):
                errors.append(f"forbidden dynamic network import: {target.value}")
    return sorted(set(errors))


def top_level_function_count(tree: ast.Module) -> int:
    return sum(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        for node in tree.body
    )


def is_testcase_base(node: ast.AST) -> bool:
    name = dotted_name(node)
    return name in {"TestCase", "unittest.TestCase"}


def discoverable_test_methods(tree: ast.Module) -> list[ast.AST]:
    methods: list[ast.AST] = []
    for node in tree.body:
        if not isinstance(node, ast.ClassDef) or not any(is_testcase_base(base) for base in node.bases):
            continue
        methods.extend(
            child
            for child in node.body
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
            and child.name.startswith("test_")
        )
    return methods


def assertion_call_count(methods: list[ast.AST]) -> int:
    count = 0
    for method in methods:
        for node in ast.walk(method):
            if not isinstance(node, ast.Call):
                continue
            name = dotted_name(node.func)
            leaf = name.rsplit(".", 1)[-1]
            if leaf.startswith("assert"):
                count += 1
    return count


def imports_solution(tree: ast.Module) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            if any(item.name == "solution" for item in node.names):
                return True
        elif isinstance(node, ast.ImportFrom) and node.module == "solution":
            return True
    return False


def safe_leaf(parent: Path, value: object, label: str, errors: list[str]) -> Path | None:
    if not isinstance(value, str) or not value:
        errors.append(f"manifest: {label} must be a non-empty string")
        return None
    relative = Path(value)
    if relative.is_absolute() or len(relative.parts) != 1 or value in {".", ".."}:
        errors.append(f"manifest: unsafe {label}: {value!r}")
        return None
    candidate = parent / relative
    try:
        candidate.resolve().relative_to(parent.resolve())
    except ValueError:
        errors.append(f"manifest: {label} escapes its parent: {value!r}")
        return None
    return candidate


def load_and_validate_manifest() -> tuple[list[dict[str, object]], list[str]]:
    errors: list[str] = []
    try:
        value = json.loads(MANIFEST.read_text("utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [], [f"manifest: cannot read valid JSON: {exc}"]
    if not isinstance(value, list):
        return [], ["manifest: top-level value must be a list"]
    if len(value) != 40:
        errors.append(f"manifest: expected 40 entries, found {len(value)}")

    items: list[dict[str, object]] = []
    lessons: list[int] = []
    folders: list[str] = []
    for index, raw_item in enumerate(value, start=1):
        if not isinstance(raw_item, dict):
            errors.append(f"manifest: item {index} must be an object")
            continue
        item = dict(raw_item)
        lesson = item.get("lesson")
        folder = item.get("folder")
        if type(lesson) is not int:
            errors.append(f"manifest: item {index} lesson must be an integer")
            continue
        lessons.append(lesson)
        if not isinstance(folder, str):
            errors.append(f"manifest: lesson {lesson} folder must be a string")
            continue
        folders.append(folder)
        folder_path = safe_leaf(DETAIL_ROOT, folder, f"lesson {lesson} folder", errors)
        if not folder.startswith(f"第{lesson:02d}课_"):
            errors.append(
                f"manifest: lesson {lesson} folder must start with 第{lesson:02d}课_"
            )
        if folder_path is not None:
            if not folder_path.is_dir():
                errors.append(f"manifest: lesson {lesson} folder does not exist: {folder}")
            for field in ("handbook", "deck"):
                artifact = safe_leaf(
                    folder_path,
                    item.get(field),
                    f"lesson {lesson} {field}",
                    errors,
                )
                if artifact is not None and not artifact.is_file():
                    errors.append(
                        f"manifest: lesson {lesson} {field} does not exist: "
                        f"{item.get(field)!r}"
                    )
        items.append(item)

    lesson_set = set(lessons)
    if len(lessons) != len(lesson_set):
        errors.append("manifest: lesson numbers must be unique")
    if lesson_set != EXPECTED_LESSONS:
        missing = sorted(EXPECTED_LESSONS - lesson_set)
        extra = sorted(lesson_set - EXPECTED_LESSONS)
        errors.append(f"manifest: lessons must be exactly 1-40; missing={missing}, extra={extra}")
    if len(folders) != len(set(folders)):
        errors.append("manifest: folder names must be unique")

    actual_folders = {
        path.name
        for path in DETAIL_ROOT.iterdir()
        if path.is_dir() and COURSE_FOLDER.fullmatch(path.name)
    }
    manifest_folders = set(folders)
    if actual_folders != manifest_folders:
        missing_on_disk = sorted(manifest_folders - actual_folders)
        unlisted_on_disk = sorted(actual_folders - manifest_folders)
        errors.append(
            "manifest: course directory set mismatch; "
            f"missing_on_disk={missing_on_disk}, unlisted_on_disk={unlisted_on_disk}"
        )
    return items, errors


def minimal_environment() -> dict[str, str]:
    environment = {
        key: os.environ[key]
        for key in SAFE_ENV_KEYS
        if key in os.environ
    }
    environment.update(
        {
            "NO_COLOR": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONHASHSEED": "0",
            "PYTHONIOENCODING": "utf-8",
            "PYTHONPATH": str(ROOT / "code"),
            "PYTHONUNBUFFERED": "1",
            "TZ": "UTC",
        }
    )
    return environment


def run_command(command: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=cwd,
        env=minimal_environment(),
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
    readme_lines = {line.strip() for line in readme.splitlines()}
    for command in README_COMMANDS:
        if command not in readme_lines:
            errors.append(f"contract: README missing visible command line: {command}")
    if "expected_output.json" not in readme:
        errors.append("contract: README must explain expected_output.json")

    starter_text = (code_dir / "starter.py").read_text("utf-8")
    solution_text = (code_dir / "solution.py").read_text("utf-8")
    if starter_text == solution_text:
        errors.append("contract: starter.py must differ from solution.py")
    if not any(marker in starter_text for marker in ("TODO", "NotImplemented", "pass")):
        errors.append("contract: starter.py needs an explicit unfinished marker")
    if "expected_output.json" in solution_text:
        errors.append("contract: solution.py must not read or reference expected_output.json")

    test_method_count = 0
    assertion_count = 0
    for name in ("starter.py", "solution.py", "test_solution.py"):
        path = code_dir / name
        text = path.read_text("utf-8")
        for marker in FORBIDDEN_TEXT:
            if marker in text:
                errors.append(f"contract: {name} contains forbidden marker {marker!r}")
        try:
            tree = parse_python(path)
        except SyntaxError as exc:
            errors.append(f"contract: {name} syntax error: {exc.msg}")
            continue
        for violation in policy_violations(tree, name, lesson):
            errors.append(f"contract: {name}: {violation}")
        if name == "solution.py" and top_level_function_count(tree) < 2:
            errors.append("contract: solution.py needs at least two top-level functions")
        if name == "test_solution.py":
            if not imports_solution(tree):
                errors.append("contract: test_solution.py must import solution")
            methods = discoverable_test_methods(tree)
            test_method_count = len(methods)
            assertion_count = assertion_call_count(methods)
            if test_method_count < 3:
                errors.append(
                    "contract: test_solution.py needs at least three discoverable "
                    "unittest.TestCase test methods"
                )
            if assertion_count < 3:
                errors.append(
                    "contract: discoverable tests need at least three assert* call sites"
                )

    expected_path = code_dir / "expected_output.json"
    try:
        expected_text = expected_path.read_text("utf-8")
        expected = json.loads(expected_text)
    except (json.JSONDecodeError, OSError) as exc:
        errors.append(f"expected: invalid expected_output.json: {exc}")
        expected_text = ""
        expected = None
    if not isinstance(expected, dict) or not expected:
        errors.append("expected: top-level value must be a non-empty object")
    if expected_text and (
        not expected_text.endswith("\n") or expected_text.endswith("\n\n")
    ):
        errors.append("expected: file must end with exactly one newline")

    run: subprocess.CompletedProcess[str] | None = None
    if not errors:
        try:
            run = run_command([sys.executable, "solution.py"], code_dir, timeout=10)
        except subprocess.TimeoutExpired:
            errors.append("run: solution.py timed out after 10 seconds")
        else:
            if run.returncode:
                errors.append(f"run: exit {run.returncode}: {run.stderr.strip()[:300]}")
            if run.stderr:
                errors.append(f"run: stderr must be empty: {run.stderr.strip()[:300]}")
            if run.stdout != expected_text:
                errors.append("expected: stdout must match expected_output.json byte-for-byte")
            try:
                actual = json.loads(run.stdout)
            except json.JSONDecodeError as exc:
                errors.append(f"run: stdout is not one JSON value: {exc}")
            else:
                if actual != expected:
                    errors.append(f"expected: actual output differs: {actual!r}")

    if not errors and run is not None:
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
            if replay.stderr:
                errors.append(
                    f"determinism: second run stderr must be empty: "
                    f"{replay.stderr.strip()[:300]}"
                )
            if replay.stdout != run.stdout:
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
            details = "\n".join(part for part in (tests.stderr, tests.stdout) if part)
            if tests.returncode:
                errors.append(f"tests: exit {tests.returncode}: {details.strip()[-500:]}")
            summary = TEST_SUMMARY.search(details)
            if summary is None:
                errors.append("tests: unittest summary missing; cannot prove tests executed")
            else:
                executed = int(summary.group(1))
                skipped_match = SKIP_SUMMARY.search(details)
                skipped = int(skipped_match.group(1)) if skipped_match else 0
                if executed < 3:
                    errors.append(f"tests: expected at least 3 executed tests, found {executed}")
                if executed and skipped >= executed:
                    errors.append("tests: all executed tests were skipped")
                if executed < test_method_count:
                    errors.append(
                        "tests: runtime executed fewer tests than statically discoverable "
                        f"({executed} < {test_method_count})"
                    )

    return {"lesson": lesson, "passed": not errors, "errors": errors}


def failure_report(errors: list[str]) -> int:
    report = {
        "lessons": 0,
        "passed": 0,
        "failed": 1,
        "failures": [{"lesson": None, "passed": False, "errors": errors}],
    }
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lesson", type=int, action="append", help="verify only selected lesson")
    args = parser.parse_args()

    manifest, manifest_errors = load_and_validate_manifest()
    if manifest_errors:
        return failure_report(manifest_errors)

    requested = set(args.lesson or [])
    available = {int(item["lesson"]) for item in manifest}
    if requested:
        missing = sorted(requested - available)
        if missing:
            return failure_report(f"selection: lessons not found in manifest: {missing}".splitlines())
        items = [item for item in manifest if int(item["lesson"]) in requested]
    else:
        items = manifest
    if not items:
        return failure_report(["selection: zero lessons selected"])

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
