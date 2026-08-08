"""第03课练习起点：实现领域错误映射和 request_id 幂等。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class DomainError(Exception):
    code: str
    public_message: str


def to_http_error(error: DomainError, request_id: str) -> tuple[int, dict]:
    # TODO: 已知领域错误映射到400/502，未知错误只公开安全500。
    raise NotImplementedError


class AssistantService:
    def __init__(self, client) -> None:
        self.client = client
        self._runs = {}

    def assist(self, request_id: str, text: str) -> tuple[dict, bool]:
        # TODO: 先查 run store；未命中才调用 client 并保存。
        raise NotImplementedError


def handle_request(service: AssistantService, request_id: str, text: str) -> tuple[int, dict]:
    # TODO: route 只负责协议适配，不泄露内部异常。
    raise NotImplementedError
