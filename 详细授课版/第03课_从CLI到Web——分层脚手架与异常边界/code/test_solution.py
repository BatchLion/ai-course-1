import unittest

from solution import AssistantService, DomainError, MockAssistant, handle_request


class Lesson03Tests(unittest.TestCase):
    def test_duplicate_request_is_idempotent(self):
        client = MockAssistant()
        service = AssistantService(client)
        status1, body1 = handle_request(service, "same-id", "第一次")
        status2, body2 = handle_request(service, "same-id", "不同输入")
        self.assertEqual((status1, status2), (200, 200))
        self.assertEqual(body1["result"], body2["result"])
        self.assertFalse(body1["cache_hit"])
        self.assertTrue(body2["cache_hit"])
        self.assertEqual(client.call_count, 1)

    def test_empty_input_maps_to_400(self):
        status, body = handle_request(AssistantService(MockAssistant()), "r1", " ")
        self.assertEqual(status, 400)
        self.assertEqual(body["error_code"], "input_invalid")

    def test_dependency_failure_maps_to_safe_502(self):
        failure = DomainError("dependency_unavailable", "timeout sk-fake-secret")
        status, body = handle_request(AssistantService(MockAssistant(failure)), "r2", "输入")
        self.assertEqual(status, 502)
        self.assertEqual(body["error_code"], "dependency_unavailable")
        self.assertNotIn("sk-fake-secret", str(body))

    def test_unexpected_exception_maps_to_safe_500(self):
        failure = RuntimeError("database password=secret-value")
        status, body = handle_request(AssistantService(MockAssistant(failure)), "r3", "输入")
        self.assertEqual(status, 500)
        self.assertEqual(body["error_code"], "internal_error")
        self.assertNotIn("password", str(body))
        self.assertNotIn("secret-value", str(body))

    def test_store_returns_copies(self):
        service = AssistantService(MockAssistant())
        first, _ = service.assist("r4", "hello")
        first["answer"] = "tampered"
        second, hit = service.assist("r4", "ignored")
        self.assertTrue(hit)
        self.assertNotEqual(second["answer"], "tampered")


if __name__ == "__main__":
    unittest.main()
