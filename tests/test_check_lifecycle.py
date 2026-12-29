"""Deliver a previous connection check after a service state change."""
import unittest
from unittest.mock import patch

try:
    import tkinter as tk
except ImportError:
    tk = None
else:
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
            for state in ("running", "external"):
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
