"""第 09 周离线参考实现。"""

from ai_copilot_course.tools import PermissionContext, commerce_registry

def main():
    registry = commerce_registry()
    permission = PermissionContext(frozenset({"catalog:read"}), actor="learner")
    print(registry.call("get_product", {"sku": "SKU-001"}, permission=permission))
    try:
        registry.call("quote_shipping", {"city": "上海", "subtotal": 50.0}, permission=permission)
    except PermissionError as error:
        print("blocked:", error)

if __name__ == "__main__":
    main()
