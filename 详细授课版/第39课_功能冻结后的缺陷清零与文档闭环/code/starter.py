"""第39课起步代码：构建并复核最终制品 manifest。"""

from pathlib import Path
from typing import Any


def safe_manifest_path(value: Any) -> bool:
    """TODO：拒绝绝对路径、反斜杠、空值和 ..。"""
    raise NotImplementedError


def build_manifest(root: Path, relative_paths: list[str], *, version: str) -> dict[str, Any]:
    """TODO：记录安全普通文件的 size 与 SHA-256；拒绝空文件和符号链接。"""
    raise NotImplementedError


def validate_manifest(root: Path, manifest: dict[str, Any]) -> list[str]:
    """TODO：复核存在性、非空、非符号链接、根内路径、大小和摘要。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成最终 manifest 检查器后运行 test_solution.py。")
