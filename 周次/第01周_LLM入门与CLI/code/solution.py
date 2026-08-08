"""第 01 周离线参考实现。"""

from ai_copilot_course.llm import MockLLMClient

def main():
    reply = MockLLMClient().complete_structured("退款需要多久？")
    print(reply.to_json())

if __name__ == "__main__":
    main()
