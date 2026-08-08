"""第 11 周离线参考实现。"""

from ai_copilot_course.tools import PermissionContext, commerce_registry
from ai_copilot_course.workflow import QuoteAgent, QuoteContext

def main():
    permission = PermissionContext(frozenset({"catalog:read", "shipping:quote"}))
    result = QuoteAgent(commerce_registry(), permission).run(QuoteContext(sku="SKU-001", quantity=2, city="上海"))
    print({"state": result.state.value, "quote": result.quote, "history": result.history})

if __name__ == "__main__":
    main()
