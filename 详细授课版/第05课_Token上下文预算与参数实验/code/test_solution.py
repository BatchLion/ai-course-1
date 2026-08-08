import unittest

from solution import compare_budget_strategies, parameter_matrix, run_case, token_estimate


class Lesson05Tests(unittest.TestCase):
    def test_matrix_has_every_parameter_combination(self):
        rows = parameter_matrix("退款需求与约束")
        pairs = {(row["temperature"], row["max_output"]) for row in rows}
        self.assertEqual(len(rows), 9)
        self.assertEqual(len(pairs), 9)

    def test_invalid_temperature_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "temperature"):
            run_case("输入", 1.5, 10)

    def test_empty_estimate_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            token_estimate("")

    def test_field_extraction_preserves_required_fields(self):
        text = "背景：很长的背景说明文字；目标：缩短退款时间；约束：仅依据订单记录"
        comparison = compare_budget_strategies(text, 24)
        self.assertTrue(comparison["over_budget"])
        self.assertEqual(comparison["extract_preserved"], ["目标", "约束"])
        self.assertNotEqual(comparison["direct_preserved"], comparison["extract_preserved"])

    def test_same_input_uses_same_estimate_in_every_row(self):
        rows = parameter_matrix("同一个输入")
        self.assertEqual(len({row["token_estimate_in"] for row in rows}), 1)


if __name__ == "__main__":
    unittest.main()
