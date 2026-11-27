import io
import json
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from uuid import UUID
from ping_core import make_ping


class PingTests(unittest.TestCase):
    def test_result_and_log_match(self):
        output = io.StringIO()
        with redirect_stdout(output):
            result = make_ping()
        self.assertEqual(json.loads(output.getvalue()), result)
        self.assertEqual(set(result), {"status", "proof_id", "timestamp_utc"})
        self.assertEqual(result["status"], "PONG")
        self.assertEqual(UUID(result["proof_id"]).version, 4)
        self.assertIsNotNone(datetime.fromisoformat(result["timestamp_utc"]).tzinfo)

    def test_new_proof_per_call(self):
        with redirect_stdout(io.StringIO()):
            results = [make_ping()["proof_id"] for _ in range(100)]
        self.assertEqual(len(set(results)), 100)


if __name__ == "__main__":
    unittest.main()
