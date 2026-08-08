"""第 10 周离线参考实现。"""

from ai_copilot_course.mcp_lite import MCPClientLite, MCPServerLite, TrustPolicy
from ai_copilot_course.tools import PermissionContext, commerce_registry

def main():
    permission = PermissionContext(frozenset({"catalog:read"}))
    server = MCPServerLite(commerce_registry(), TrustPolicy(frozenset({"get_product"})))
    client = MCPClientLite(server, permission)
    print(client.request("tools/list"))
    print(client.request("tools/call", {"name": "get_product", "arguments": {"sku": "SKU-001"}}))

if __name__ == "__main__":
    main()
