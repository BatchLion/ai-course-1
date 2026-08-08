import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import MockMcpClient, MockMcpServer, ProtocolError


HERE = Path(__file__).resolve().parent


class McpLifecycleTests(unittest.TestCase):
    def test_successful_lifecycle_and_stdout(self) -> None:
        client = MockMcpClient(MockMcpServer())
        client.connect({"tools"})
        self.assertEqual(client.call("1", "remaining_refund", {"paid": 399, "refunded": 100})["structured"]["remaining"], 299.0)
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))

    def test_failure_call_before_initialize(self) -> None:
        server = MockMcpServer()
        with self.assertRaises(ProtocolError) as context:
            server.list_tools()
        self.assertEqual(context.exception.code, "NOT_INITIALIZED")

    def test_invariant_negotiated_capabilities_are_intersection(self) -> None:
        client = MockMcpClient(MockMcpServer())
        response = client.connect({"tools", "resources"})
        self.assertEqual(response["capabilities"], ["tools"])
        self.assertTrue(set(response["capabilities"]).issubset({"tools", "resources"}))

    def test_failure_duplicate_request_id(self) -> None:
        client = MockMcpClient(MockMcpServer())
        client.connect({"tools"})
        client.call("same", "lookup_policy", {"topic": "refund"})
        with self.assertRaises(ProtocolError) as context:
            client.call("same", "lookup_policy", {"topic": "refund"})
        self.assertEqual(context.exception.code, "DUPLICATE_REQUEST_ID")


if __name__ == "__main__":
    unittest.main()
