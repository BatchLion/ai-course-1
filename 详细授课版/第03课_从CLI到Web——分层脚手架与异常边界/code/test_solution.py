import unittest

from solution import (
    AssistantService,
    DomainError,
    MockAssistant,
    handle_request,
    to_http_error,
)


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

    def test_unknown_error_code_is_safe_500(self):
        status, body = to_http_error(DomainError("database_password_leaked", "secret"), "r2")
        self.assertEqual(status, 500)
        self.assertEqual(body["error_code"], "internal_error")
        self.assertNotIn("secret", body["message"])
        self.assertNotIn("database", str(body))

    def test_store_returns_copies_not_mutable_internal_state(self):
        service = AssistantService(MockAssistant())
        first, _ = service.assist("r3", "hello")
        first["answer"] = "tampered"
        second, hit = service.assist("r3", "ignored")
        self.assertTrue(hit)
        self.assertNotEqual(second["answer"], "tampered")


if __name__ == "__main__":
    unittest.main()
