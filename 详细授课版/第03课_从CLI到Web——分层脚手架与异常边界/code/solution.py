"""第03课：领域错误、未知异常安全500与 request_id 幂等。"""

from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass(frozen=True)
class DomainError(Exception):
    code: str
    public_message: str


STATUS = {
    "input_invalid": 400,
    "dependency_unavailable": 502,
    "response_invalid": 502,
}
SAFE_MESSAGES = {
    "dependency_unavailable": "上游服务暂不可用",
    "response_invalid": "上游响应无效",
}


def to_http_error(error: Exception, request_id: str) -> tuple[int, dict]:
    if isinstance(error, DomainError) and error.code in STATUS:
        status = STATUS[error.code]
        message = error.public_message if status == 400 else SAFE_MESSAGES[error.code]
        return status, {
            "error_code": error.code,
            "message": message,
            "request_id": request_id,
        }
    return 500, {
        "error_code": "internal_error",
        "message": "服务暂不可用",
        "request_id": request_id,
    }


class MockAssistant:
    def __init__(self, failure: Exception | None = None) -> None:
        self.call_count = 0
        self.failure = failure

    def generate(self, text: str) -> dict:
        self.call_count += 1
        if self.failure is not None:
            raise self.failure
        return {"answer": f"已受理：{text}", "status": "accepted"}


class AssistantService:
    def __init__(self, client: MockAssistant) -> None:
        self.client = client
        self._runs: dict[str, dict] = {}

    def assist(self, request_id: str, text: str) -> tuple[dict, bool]:
        if not request_id.strip():
            raise DomainError("input_invalid", "request_id不能为空")
        if request_id in self._runs:
            return dict(self._runs[request_id]), True
        if not text.strip():
            raise DomainError("input_invalid", "输入不能为空")
        result = self.client.generate(text.strip())
        self._runs[request_id] = dict(result)
        return dict(result), False


def handle_request(service: AssistantService, request_id: str, text: str) -> tuple[int, dict]:
    try:
        result, cache_hit = service.assist(request_id, text)
        return 200, {
            "cache_hit": cache_hit,
            "request_id": request_id,
            "result": result,
        }
    except Exception as exc:
        return to_http_error(exc, request_id)


def main() -> None:
    client = MockAssistant()
    service = AssistantService(client)
    first_status, first = handle_request(service, "req-001", "查询退款进度")
    second_status, second = handle_request(service, "req-001", "这段文本不会再次执行")
    output = {
        "client_calls": client.call_count,
        "first": {"body": first, "status": first_status},
        "second": {"body": second, "status": second_status},
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
