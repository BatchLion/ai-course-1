"""第39课：最终制品 manifest 的真实文件、路径与摘要校验。"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any


def safe_manifest_path(value: Any) -> bool:
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    path = PurePosixPath(value)
    return not path.is_absolute() and ".." not in path.parts and path.parts[0] not in {"", "."}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def has_symlink_component(root: Path, relative: str) -> bool:
    current = root
    for part in PurePosixPath(relative).parts:
        current = current / part
        if current.is_symlink():
            return True
    return False


def _inside_root(root: Path, path: Path) -> bool:
    try:
        return os.path.commonpath([root.resolve(), path.resolve()]) == str(root.resolve())
    except (OSError, ValueError):
        return False


def build_manifest(root: Path, relative_paths: list[str], *, version: str) -> dict[str, Any]:
    if not version:
        raise ValueError("version_required")
    entries = []
    for relative in sorted(relative_paths):
        if not safe_manifest_path(relative):
            raise ValueError(f"unsafe_path:{relative}")
        path = root / relative
        if has_symlink_component(root, relative) or not _inside_root(root, path):
            raise ValueError(f"symlink_or_escape:{relative}")
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"missing_or_empty:{relative}")
        entries.append({"path": relative, "sha256": sha256_file(path), "size": path.stat().st_size})
    return {"files": entries, "schema": "final-manifest.v1", "version": version}


def validate_manifest(root: Path, manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if manifest.get("schema") != "final-manifest.v1":
        errors.append("invalid_schema")
    if not manifest.get("version"):
        errors.append("missing_version")
    entries = manifest.get("files")
    if not isinstance(entries, list) or not entries:
        return sorted(set(errors + ["missing_files"] ))
    seen: set[str] = set()
    for entry in entries:
        relative = entry.get("path") if isinstance(entry, dict) else None
        if not safe_manifest_path(relative):
            errors.append(f"unsafe_path:{relative}")
            continue
        if relative in seen:
            errors.append(f"duplicate_path:{relative}")
        seen.add(relative)
        path = root / relative
        if has_symlink_component(root, relative) or not _inside_root(root, path):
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
    return sorted(set(errors))


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="lesson39-") as temp:
        root = Path(temp)
        (root / "evidence").mkdir()
        (root / "README.md").write_text("offline runbook\n", encoding="utf-8")
        security = root / "evidence" / "security.json"
        security.write_text('{"passed":true}\n', encoding="utf-8")
        manifest = build_manifest(root, ["README.md", "evidence/security.json"], version="v1.0.0")
        initial_errors = validate_manifest(root, manifest)
        security.write_text('{"passed":false}\n', encoding="utf-8")
        changed_errors = validate_manifest(root, manifest)
        unsafe_manifest = {
            "schema": "final-manifest.v1",
            "version": "v1.0.0",
            "files": [{"path": "../outside.txt", "size": 1, "sha256": "0" * 64}],
        }
        unsafe_errors = validate_manifest(root, unsafe_manifest)
    output = {
        "changed_errors": changed_errors,
        "initial_status": "FINAL_OK" if not initial_errors else "BLOCKED",
        "lesson": 39,
        "manifest_entries": len(manifest["files"]),
        "unsafe_errors": unsafe_errors,
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
