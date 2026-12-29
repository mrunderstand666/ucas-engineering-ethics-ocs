"""A busy port need not host an OCS service."""
from http.client import IncompleteRead
import io
import json
import unittest
from unittest.mock import patch

from ocs_bank import bank_server


class HealthProbeTests(unittest.TestCase):
    def probe_response(self, response):
        with patch.object(bank_server, "build_opener") as opener:
            opener.return_value.open.return_value.__enter__.return_value = response
            return bank_server.probe(12345)

    def test_rejects_unrelated_or_incomplete_health_data(self):
        healthy = {"service": bank_server.SERVICE, "status": "ok", "questions": 150}
        for data in (None, [], 12, "ok", {}, {"service": bank_server.SERVICE},
                     dict(healthy, service="other"), dict(healthy, status="error"),
                     dict(healthy, questions=True), dict(healthy, questions=-1)):
            with self.subTest(data=data):
                self.assertEqual(self.probe_response(io.BytesIO(json.dumps(data).encode())), {})
        self.assertEqual(self.probe_response(io.BytesIO(json.dumps(healthy).encode())), healthy)

    def test_handles_truncated_http_body(self):
        response = io.BytesIO()
        with patch.object(response, "read", side_effect=IncompleteRead(b"{")):
            self.assertEqual(self.probe_response(response), {})
