"""Verify sample selection against temporary local and external banks."""
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock

from ocs_bank.bank_server import make_server

try:
    import tkinter as tk
except ImportError:
    tk = None
else:
    from ocs_bank.gui import ActivityBank, App


def question(qid, title="测试题", answer="甲"):
    return dict(id=qid, question=title, type="completion", answer=answer, options=[])


@unittest.skipIf(tk is None, "Tkinter is not installed")
class ConnectionSampleTests(unittest.TestCase):
    def bank(self, *questions):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bank.json"
            path.write_text(json.dumps({"questions": questions}), encoding="utf-8")
            return ActivityBank(path)

    def check(self, local, external=None):
        server = make_server(external or local, 0)
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()
        self.addCleanup(server.shutdown)
        app = Mock(bank=local, port=server.server_port, state="external" if external else "running")
        App.check_connection(app)
        work, _ = app.background.call_args.args
        return work()

    def test_selects_an_unambiguous_question_and_counts_only_http_search(self):
        bank = self.bank(question("1"), question("2", answer="乙"), question("3", "另一题"))
        self.assertIn("测试答案正确", self.check(bank))
        self.assertEqual((bank.requests, bank.hits), (1, 1))

    def test_no_usable_sample(self):
        bank = self.bank(question("1"), question("2", answer="乙"))
        self.assertIn("答案未验证", self.check(bank))
        self.assertEqual(bank.requests, 0)

    def test_external_bank_without_sample(self):
        local = self.bank(question("1"))
        external = self.bank(question("2", "另一题"))
        message = self.check(local, external)
        self.assertIn("已连接", message)
        self.assertIn("答案未验证", message)
        self.assertEqual((local.requests, external.requests), (0, 1))

    def test_external_answer_mismatch_is_still_an_error(self):
        with self.assertRaisesRegex(ValueError, "答案不匹配"):
            self.check(self.bank(question("1")), self.bank(question("1", answer="乙")))

    def test_external_bank_can_use_a_different_id(self):
        self.assertIn("测试答案正确", self.check(self.bank(question("1")), self.bank(question("2"))))

    def test_unrelated_result_with_same_answer_does_not_pass(self):
        external = self.bank(question("2", "另一题"))
        external.search = Mock(return_value=external.search("另一题"))
        with self.assertRaisesRegex(ValueError, "答案不匹配"):
            self.check(self.bank(question("1")), external)
