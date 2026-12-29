"""Exercise connection checks across service changes."""
import io
import json
import unittest
from unittest.mock import patch

try:
    import tkinter as tk
except ImportError:
    tk = None
else:
    from ocs_bank.bank_server import SERVICE
    from ocs_bank.gui import App


@unittest.skipIf(tk is None, "Tkinter is not installed")
class CheckLifecycleTests(unittest.TestCase):
    def setUp(self):
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        root.withdraw()
        self.app = App(root)
        self.addCleanup(self.app._destroy)
        for timer in root.tk.call("after", "info"):
            root.after_cancel(timer)

    def test_stale_result_does_not_finish_a_new_check(self):
        app = self.app
        with patch.object(app, "background") as background:
            for state in ("running", "external", "occupied", "unreachable"):
                with self.subTest(state=state):
                    app.change_state(state)
                    app.check_button.invoke()
                    old_done = background.call_args.args[1]
                    app.change_state("starting")
                    app.change_state(state)
                    app.check_button.invoke()
                    new_done = background.call_args.args[1]
                    pending = app.notice["text"]

                    old_done(OSError("旧连接已断开"))
                    self.assertEqual(app.notice["text"], pending)
                    self.assertEqual(app.check_button["state"], "disabled")
                    new_done("新服务连接正常")
                    self.assertEqual(app.notice["text"], "新服务连接正常")
                    self.assertEqual(app.check_button["state"], "normal")

    def test_port_reassigned_to_another_service(self):
        app = self.app
        app.change_state("external")
        with patch("ocs_bank.gui.build_opener") as opener, patch.object(app, "background") as bg:
            for body in (b'{"service":"other"}', b'[]', b'not JSON',
                         json.dumps({"service": SERVICE, "status": "error", "questions": 150}).encode(),
                         json.dumps({"service": SERVICE, "status": "ok", "questions": 0}).encode(),
                         json.dumps({"service": SERVICE, "status": "ok"}).encode()):
                with self.subTest(body=body):
                    opener.return_value.open.reset_mock()
                    opener.return_value.open.return_value = io.BytesIO(body)
                    app.check_button.invoke()
                    work, done = bg.call_args.args
                    with self.assertRaises(ValueError) as failure:
                        work()
                    opener.return_value.open.assert_called_once()
                    done(failure.exception)
                    self.assertEqual(app.banner.itemcget(app.status_title, "text"), "端口未提供题库服务")
                    self.assertEqual(app.check_button["state"], "normal")
                    self.assertEqual(app.toggle.caption, "重试启动")
                    self.assertIsNone(app.server)
            app.check_button.invoke()
            bg.call_args.args[1]("连接正常")
            self.assertEqual(app.state, "external")
            self.assertEqual(app.notice["text"], "连接正常")

    def test_retry_recognizes_restarted_service_and_clears_error(self):
        app = self.app
        app.change_state("unreachable")
        app.announce("旧连接错误", error=True)
        with patch("ocs_bank.gui.make_server", side_effect=OSError()), \
                patch("ocs_bank.gui.probe", return_value={"service": SERVICE}), \
                patch.object(app, "background") as bg:
            app.toggle.invoke()
            work, done = bg.call_args.args
            done(work())
        self.assertEqual(app.state, "external")
        self.assertIn("检测连接", app.notice["text"])
        self.assertNotIn("旧连接错误", app.notice["text"])
        self.assertIsNone(app.server)
        self.assertEqual(app.check_button["state"], "normal")
