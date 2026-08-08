"""第39课起步代码：用文档角色、固定路径与内容门关闭最终包。"""

from pathlib import Path
from typing import Any


REQUIRED_ARTIFACTS = {
    "architecture": "docs/architecture.md",
    "limitations": "docs/limitations.md",
    "operations": "docs/operations.md",
    "quality_evidence": "evidence/quality.json",
    "runbook": "README.md",
    "security_evidence": "evidence/security.json",
}


def safe_package_path(value: Any) -> bool:
    """TODO：拒绝绝对路径、反斜杠、空值和父级跳转。"""
    raise NotImplementedError


def build_manifest(
    root: Path,
    artifacts: dict[str, str] | None = None,
    *,
    version: str,
) -> dict[str, Any]:
    """TODO：仅按必需角色/路径契约记录 size 与 SHA-256。"""
    raise NotImplementedError


def validate_manifest(root: Path, manifest: dict[str, Any]) -> list[str]:
    """TODO：检查缺项、摘要、秘密、缓存、符号链接与包内断链。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成最终文档包检查器后运行 test_solution.py。")
