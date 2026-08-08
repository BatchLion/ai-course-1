import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import MockMcpClient, MockMcpServer


HERE = Path(__file__).resolve().parent


def initialized_client() -> MockMcpClient:
    client = MockMcpClient(MockMcpServer())
    client.request(
        "init",
        "initialize",
        {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}},
    )
    return client


class McpProtocolTests(unittest.TestCase):
    def test_success_envelope_schema_and_stdout(self) -> None:
        client = initialized_client()
        listed = client.request("list", "tools/list")
        tool = listed["result"]["tools"][0]
        self.assertEqual(listed["id"], "list")
        self.assertIn("inputSchema", tool)
        self.assertFalse(tool["inputSchema"]["additionalProperties"])
        completed = subprocess.run(
            [sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True
        )
        self.assertEqual(
            json.loads(completed.stdout),
            json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")),
        )

    def test_failure_invalid_arguments_preserves_request_id(self) -> None:
        response = initialized_client().request(
            "bad-args",
            "tools/call",
            {"name": "lookup_policy", "arguments": {"topic": "refund", "extra": 1}},
        )
        self.assertEqual(response["id"], "bad-args")
        self.assertEqual(response["error"]["code"], -32602)

    def test_invariant_business_rejection_is_call_tool_result(self) -> None:
        response = initialized_client().request(
            "business",
            "tools/call",
            {"name": "remaining_refund", "arguments": {"paid": 10, "refunded": 20}},
        )
        result = response["result"]
        self.assertTrue(result["isError"])
        self.assertEqual(result["structuredContent"]["code"], "REFUNDED_EXCEEDS_PAID")
        self.assertEqual(result["content"][0]["type"], "text")

    def test_failure_unknown_method_is_safe_protocol_error(self) -> None:
        response = initialized_client().request("unknown", "secrets/dump")
        self.assertEqual(response["error"], {"code": -32601, "message": "Method not found"})
        self.assertNotIn("Traceback", json.dumps(response))

    def test_failure_cancelled_request_does_not_call_tool(self) -> None:
        client = initialized_client()
        client.notify_cancel("cancel-me")
        response = client.request(
            "cancel-me",
            "tools/call",
            {"name": "lookup_policy", "arguments": {"topic": "refund"}},
        )
        self.assertEqual(response["error"]["code"], -32800)

    def test_failure_duplicate_request_id_is_rejected(self) -> None:
        client = initialized_client()
        client.request("same", "tools/list")
        response = client.request("same", "tools/list")
        self.assertEqual(response["error"]["message"], "Duplicate request id")


if __name__ == "__main__":
    unittest.main()
