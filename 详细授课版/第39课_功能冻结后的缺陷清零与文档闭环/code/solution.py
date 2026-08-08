"""第39课：用必需角色、安全路径、摘要和链接关闭最终文档包。"""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any, Iterable
from urllib.parse import unquote, urlsplit


REQUIRED_ARTIFACTS = {
    "architecture": "docs/architecture.md",
    "limitations": "docs/limitations.md",
    "operations": "docs/operations.md",
    "quality_evidence": "evidence/quality.json",
    "runbook": "README.md",
    "security_evidence": "evidence/security.json",
}
MANIFEST_FIELDS = {"path", "role", "sha256", "size"}
CACHE_NAMES = {".DS_Store", ".mypy_cache", ".pytest_cache", ".ruff_cache", "__pycache__"}
SENSITIVE_MARKERS = (
    b"api_key=",
    b"password=",
    b"secret=",
    b"token=",
    b"file:///",
    b"/home/",
)
MARKDOWN_LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
HTML_LINK = re.compile(r"href\s*=\s*[\"']([^\"']+)[\"']", re.IGNORECASE)


def safe_package_path(value: Any) -> bool:
    """路径必须是无反斜杠、无父级跳转的 POSIX 相对文件路径。"""
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    path = PurePosixPath(value)
    return (
        value not in {".", ".."}
        and not path.is_absolute()
        and ".." not in path.parts
        and all(part not in {"", "."} for part in path.parts)
    )


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _inside_root(root: Path, path: Path) -> bool:
    try:
        return os.path.commonpath([root.resolve(), path.resolve()]) == str(root.resolve())
    except (OSError, ValueError):
        return False


def _has_symlink_component(root: Path, relative: str) -> bool:
    current = root
    for part in PurePosixPath(relative).parts:
        current = current / part
        if current.is_symlink():
            return True
    return False


def _package_files(root: Path) -> list[str]:
    """枚举真正要交付的文件；manifest 本身由发布器在末尾写入。"""
    files: list[str] = []
    for path in root.rglob("*"):
        if path.is_file() or path.is_symlink():
            relative = path.relative_to(root).as_posix()
            if relative != "final-manifest.json":
                files.append(relative)
    return sorted(files)


def _is_cache_or_environment_file(relative: str) -> bool:
    parts = PurePosixPath(relative).parts
    return (
        any(part in CACHE_NAMES for part in parts)
        or any(part == ".env" or part.startswith(".env.") for part in parts)
        or relative.endswith((".pyc", ".pyo"))
    )


def _local_link_target(source: str, raw_target: str) -> str | None:
    """返回相对于包根的本地链接；外部 URL 与页内锚点不在离线文件门范围内。"""
    target = unquote(raw_target.strip().split()[0].strip("<>") if raw_target.strip() else "")
    if not target or target.startswith("#"):
        return None
    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc:
        return None
    link_path = parsed.path
    if not link_path:
        return None
    source_parent = PurePosixPath(source).parent
    combined = source_parent / PurePosixPath(link_path)
    normalized_parts: list[str] = []
    for part in combined.parts:
        if part in {"", "."}:
            continue
        if part == "..":
            if not normalized_parts:
                return "!unsafe"
            normalized_parts.pop()
        else:
            normalized_parts.append(part)
    return PurePosixPath(*normalized_parts).as_posix() if normalized_parts else "!unsafe"


def _extract_links(text: str) -> Iterable[str]:
    yield from MARKDOWN_LINK.findall(text)
    yield from HTML_LINK.findall(text)


def build_manifest(
    root: Path,
    artifacts: dict[str, str] | None = None,
    *,
    version: str,
) -> dict[str, Any]:
    """从必需角色到固定路径的契约生成清单，不允许用同名假文档替代。"""
    if not isinstance(version, str) or not version:
        raise ValueError("version_required")
    selected = dict(REQUIRED_ARTIFACTS if artifacts is None else artifacts)
    if selected != REQUIRED_ARTIFACTS:
        raise ValueError("required_artifact_contract_mismatch")
    entries: list[dict[str, Any]] = []
    for role, relative in sorted(selected.items()):
        if not safe_package_path(relative):
            raise ValueError(f"unsafe_path:{role}")
        path = root / relative
        if _has_symlink_component(root, relative) or not _inside_root(root, path):
            raise ValueError(f"symlink_or_escape:{role}")
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"missing_or_empty:{role}")
        entries.append(
            {
                "path": relative,
                "role": role,
                "sha256": sha256_file(path),
                "size": path.stat().st_size,
            }
        )
    manifest = {"files": entries, "schema": "final-manifest.v2", "version": version}
    errors = validate_manifest(root, manifest)
    if errors:
        raise ValueError("package_not_ready:" + ",".join(errors))
    return manifest


def validate_manifest(root: Path, manifest: dict[str, Any]) -> list[str]:
    """复核角色、完整性、摘要、秘密/缓存泄漏与包内链接。"""
    errors: list[str] = []
    if not isinstance(manifest, dict):
        return ["invalid_manifest"]
    if manifest.get("schema") != "final-manifest.v2":
        errors.append("invalid_schema")
    if not isinstance(manifest.get("version"), str) or not manifest.get("version"):
        errors.append("missing_version")
    raw_entries = manifest.get("files")
    if not isinstance(raw_entries, list) or not raw_entries:
        return sorted(set(errors + ["missing_files"] + [f"missing_role:{r}" for r in REQUIRED_ARTIFACTS]))

    roles: dict[str, str] = {}
    listed_paths: set[str] = set()
    for index, entry in enumerate(raw_entries):
        if not isinstance(entry, dict):
            errors.append(f"invalid_entry:{index}")
            continue
        if set(entry) != MANIFEST_FIELDS:
            errors.append(f"invalid_fields:{index}")
        role = entry.get("role")
        relative = entry.get("path")
        if not isinstance(role, str) or role not in REQUIRED_ARTIFACTS:
            errors.append(f"unexpected_role:{index}")
            continue
        if role in roles:
            errors.append(f"duplicate_role:{role}")
        if not safe_package_path(relative):
            errors.append(f"unsafe_path:{role}")
            continue
        if relative in listed_paths:
            errors.append(f"duplicate_path:{relative}")
        roles[role] = relative
        listed_paths.add(relative)
        expected_path = REQUIRED_ARTIFACTS[role]
        if relative != expected_path:
            errors.append(f"required_path_mismatch:{role}")
        path = root / relative
        if _has_symlink_component(root, relative) or not _inside_root(root, path):
            errors.append(f"symlink_or_escape:{relative}")
            continue
        if not path.exists():
            errors.append(f"missing:{relative}")
            continue
        if not path.is_file():
            errors.append(f"not_file:{relative}")
            continue
        size = path.stat().st_size
        if size == 0:
            errors.append(f"empty:{relative}")
            continue
        if entry.get("size") != size:
            errors.append(f"size_mismatch:{relative}")
        if entry.get("sha256") != sha256_file(path):
            errors.append(f"digest_mismatch:{relative}")

    for role in REQUIRED_ARTIFACTS:
        if role not in roles:
            errors.append(f"missing_role:{role}")

    actual_files = set(_package_files(root))
    for relative in sorted(actual_files - listed_paths):
        errors.append(f"unlisted_file:{relative}")
    for relative in sorted(listed_paths - actual_files):
        errors.append(f"listed_file_missing:{relative}")

    for relative in sorted(actual_files):
        path = root / relative
        if _is_cache_or_environment_file(relative):
            errors.append(f"cache_or_environment_file:{relative}")
        if path.is_symlink() or _has_symlink_component(root, relative):
            errors.append(f"symlink:{relative}")
            continue
        try:
            content = path.read_bytes()
        except OSError:
            errors.append(f"unreadable:{relative}")
            continue
        lowered = content.lower()
        if any(marker in lowered for marker in SENSITIVE_MARKERS):
            errors.append(f"sensitive_content:{relative}")
        if path.suffix.lower() not in {".md", ".html", ".htm"}:
            continue
        text = content.decode("utf-8", errors="replace")
        for raw_target in _extract_links(text):
            target = _local_link_target(relative, raw_target)
            if target is None:
                continue
            if target == "!unsafe" or not safe_package_path(target):
                errors.append(f"unsafe_link:{relative}")
                continue
            target_path = root / target
            if (
                not _inside_root(root, target_path)
                or _has_symlink_component(root, target)
                or not target_path.is_file()
            ):
                errors.append(f"broken_link:{relative}->{target}")
    return sorted(set(errors))


def _write_demo_package(root: Path) -> None:
    for relative in REQUIRED_ARTIFACTS.values():
        (root / relative).parent.mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text(
        "# Runbook\n[Architecture](docs/architecture.md)\n[Security](evidence/security.json)\n",
        encoding="utf-8",
    )
    (root / "docs/architecture.md").write_text(
        "# Architecture\n[Operations](operations.md)\n", encoding="utf-8"
    )
    (root / "docs/limitations.md").write_text("# Known limitations\nOffline demo only.\n", encoding="utf-8")
    (root / "docs/operations.md").write_text("# Operations\nRun the offline checks.\n", encoding="utf-8")
    (root / "evidence/quality.json").write_text('{"passed":true}\n', encoding="utf-8")
    (root / "evidence/security.json").write_text('{"passed":true}\n', encoding="utf-8")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="lesson39-") as temp:
        root = Path(temp)
        _write_demo_package(root)
        manifest = build_manifest(root, version="v1.0.0")
        initial_errors = validate_manifest(root, manifest)

        missing_manifest = json.loads(json.dumps(manifest))
        missing_manifest["files"] = [
            entry for entry in missing_manifest["files"] if entry["role"] != "security_evidence"
        ]
        missing_role_errors = validate_manifest(root, missing_manifest)

        cache = root / "__pycache__" / "state.pyc"
        cache.parent.mkdir()
        cache.write_bytes(b"compiled-cache")
        cache_errors = [
            error
            for error in validate_manifest(root, manifest)
            if "__pycache__" in error
        ]

    output = {
        "cache_errors": cache_errors,
        "initial_status": "FINAL_OK" if not initial_errors else "BLOCKED",
        "lesson": 39,
        "manifest_entries": len(manifest["files"]),
        "missing_role_errors": missing_role_errors,
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
