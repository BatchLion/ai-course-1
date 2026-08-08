"""第03课练习起点：实现领域错误、安全未知500与 request_id 幂等。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class DomainError(Exception):
    code: str
    public_message: str


def to_http_error(error: Exception, request_id: str) -> tuple[int, dict]:
    # TODO: 已知领域错误映射400/502；未知异常不公开类型、消息或secret。
    raise NotImplementedError


class AssistantService:
    def __init__(self, client) -> None:
        self.client = client
        self._runs = {}

    def assist(self, request_id: str, text: str) -> tuple[dict, bool]:
        # TODO: 先查run store，未命中才调用client并保存。
        raise NotImplementedError


def handle_request(service: AssistantService, request_id: str, text: str) -> tuple[int, dict]:
    # TODO: route是最终异常边界，任何未分类异常都返回安全500。
    raise NotImplementedError
