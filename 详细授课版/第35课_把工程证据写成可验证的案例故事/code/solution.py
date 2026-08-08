"""第35课：校验案例状态、证据版本、贡献边界与安全相对引用。"""

from __future__ import annotations

import json
import re
from pathlib import PurePosixPath
from typing import Any


ALLOWED_STATUS = {"prototype", "demo", "released"}
VERSION_PATTERN = re.compile(r"^v\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")
NUMERIC_CLAIM_PATTERN = re.compile(r"(?:\d+(?:\.\d+)?%|提升|降低|减少|增加)")


def safe_relative_ref(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip() or "\\" in value:
        return False
    path = PurePosixPath(value)
    return not path.is_absolute() and ".." not in path.parts and path.parts[0] not in {".", ""}


def validate_projects(
    projects: list[dict[str, Any]],
    evidence_files: dict[str, dict[str, str]],
) -> list[str]:
    errors: list[str] = []
    seen_slugs: set[str] = set()
    for index, project in enumerate(projects):
        slug = project.get("slug") or f"index-{index}"
        prefix = f"{slug}:"
        if slug in seen_slugs:
            errors.append(prefix + "duplicate_slug")
        seen_slugs.add(slug)
        for field in ("title", "status", "upstream", "contribution", "evidence_version", "evidence", "claims"):
            if field not in project or project[field] in (None, "", []):
                errors.append(prefix + f"missing:{field}")
        if project.get("status") not in ALLOWED_STATUS:
            errors.append(prefix + "invalid:status")
        version = project.get("evidence_version")
        if not isinstance(version, str) or not VERSION_PATTERN.fullmatch(version):
            errors.append(prefix + "invalid:evidence_version")
        for ref in project.get("evidence", []):
            if not safe_relative_ref(ref):
                errors.append(prefix + f"unsafe_ref:{ref}")
                continue
            artifact = evidence_files.get(ref)
            if artifact is None:
                errors.append(prefix + f"broken_ref:{ref}")
                continue
            if not artifact.get("content"):
                errors.append(prefix + f"empty_ref:{ref}")
            if artifact.get("version") != version:
                errors.append(prefix + f"version_mismatch:{ref}")
        for claim_index, claim in enumerate(project.get("claims", [])):
            text = claim.get("text") if isinstance(claim, dict) else None
            evidence_ref = claim.get("evidence_ref") if isinstance(claim, dict) else None
            if not isinstance(text, str) or not text.strip():
                errors.append(prefix + f"claim-{claim_index}:missing_text")
                continue
            if NUMERIC_CLAIM_PATTERN.search(text):
                if not safe_relative_ref(evidence_ref):
                    errors.append(prefix + f"claim-{claim_index}:missing_safe_evidence")
                elif evidence_ref not in evidence_files:
                    errors.append(prefix + f"claim-{claim_index}:broken_evidence")
    return sorted(set(errors))


def valid_fixture() -> tuple[list[dict[str, Any]], dict[str, dict[str, str]]]:
    files = {
        "evidence/rag-v1/report.json": {"content": "{\"citation_rate\": 0.93}", "version": "v1.0.0"},
        "evidence/rag-v1/trace.jsonl": {"content": "{\"trace_id\": \"t1\"}", "version": "v1.0.0"},
    }
    projects = [
        {
            "slug": "rag-copilot",
            "title": "带引用的知识问答",
            "status": "released",
            "upstream": "Python 标准库与课程 Mock 数据",
            "contribution": "本人负责合同、Trace 与验证；AI Coding 仅辅助生成初稿。",
            "evidence_version": "v1.0.0",
            "evidence": ["evidence/rag-v1/report.json", "evidence/rag-v1/trace.jsonl"],
            "claims": [
                {"text": "在冻结样本上引用通过率为93%", "evidence_ref": "evidence/rag-v1/report.json"},
                {"text": "失败可通过 trace_id 定位", "evidence_ref": "evidence/rag-v1/trace.jsonl"},
            ],
        }
    ]
    return projects, files


def main() -> None:
    projects, files = valid_fixture()
    good_errors = validate_projects(projects, files)
    broken = [dict(projects[0])]
    broken[0].update(
        {
            "status": "production-ready-ish",
            "upstream": "",
            "evidence_version": "latest",
            "evidence": ["/workspace/private/report.json", "evidence/missing.json"],
            "claims": [{"text": "准确率提升50%", "evidence_ref": ""}],
        }
    )
    bad_errors = validate_projects(broken, files)
    output = {
        "broken_error_count": len(bad_errors),
        "broken_errors": bad_errors,
        "lesson": 35,
        "valid_project": not good_errors,
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
