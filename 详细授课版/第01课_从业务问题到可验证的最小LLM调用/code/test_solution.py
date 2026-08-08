import unittest

from solution import MockLLMClient, build_prompt, run_assistant


class Lesson01Tests(unittest.TestCase):
    def test_success_returns_contract_fields(self):
        result = run_assistant("缩短退款时间", "平均需要48小时", MockLLMClient())
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["result"]["goal"], "缩短退款时间")
        self.assertEqual(len(result["result"]["questions"]), 1)

    def test_empty_goal_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "goal"):
            build_prompt("  ", "有上下文")

    def test_missing_required_context_is_rejected_before_call(self):
        client = MockLLMClient()
        with self.assertRaisesRegex(ValueError, "context"):
            run_assistant("目标", " ", client)
        self.assertEqual(client.call_count, 0)

    def test_same_input_is_byte_stable(self):
        first = run_assistant("目标", "上下文", MockLLMClient())
        second = run_assistant("目标", "上下文", MockLLMClient())
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
