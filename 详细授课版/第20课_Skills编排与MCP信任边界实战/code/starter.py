"""第20课练习起点：可信 Server 身份、Schema 与能力衰减。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ToolIdentity:
    server_id: str
    tool_name: str
    version: str


def attenuate(parent: set[str], requested: set[str]) -> set[str]:
    # TODO: 子能力必须是父能力的子集。
    raise NotImplementedError


def validate_schema(schema: dict[str, object], arguments: object) -> None:
    # TODO: 执行与 authenticated identity 绑定的完整 Schema。
    raise NotImplementedError


class ToolRegistry:
    def register(self, authenticated_server_id: str, discovered_tools: list[object]) -> None:
        # TODO: provenance 取自可信连接，而不是工具自报描述。
        raise NotImplementedError

    def invoke(self, identity: ToolIdentity, granted: set[str], arguments: object) -> dict:
        # TODO: identity allowlist -> capability -> Schema -> handler。
        raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成 official 与 evil 同名工具隔离测试后再运行")
