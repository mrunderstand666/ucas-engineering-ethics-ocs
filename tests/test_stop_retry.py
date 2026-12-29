"""Retry shutdown or socket cleanup after a transient failure."""
import unittest
from unittest.mock import Mock

try:
    import tkinter as tk
except ImportError:
    tk = None
else:
    from ocs_bank.gui import App


@unittest.skipIf(tk is None, "Tkinter is not installed")
class StopRetryTests(unittest.TestCase):
    def test_retry_finishes_stopping_the_same_server(self):
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        root.withdraw()
        app = App(root)
        self.addCleanup(app._destroy)
        for timer in root.tk.call("after", "info"):
            root.after_cancel(timer)

        def run(work, done):
            try:
                result = work()
            except OSError as exc:
                result = exc
            done(result)

        app.background = run
        for step in ("shutdown", "server_close"):
            with self.subTest(step=step):
                server = app.server = Mock()
                app.thread = Mock()
                app.change_state("running")
                getattr(server, step).side_effect = [OSError("暂时失败"), None]
                app.stop(close=True)
                self.assertFalse(app.closed)
                self.assertFalse(app.busy)
                self.assertIs(app.server, server)
                self.assertEqual(app.banner.itemcget(app.status_title, "text"), "服务未能停止")
                self.assertEqual(app.toggle.caption, "重试停止")
                self.assertEqual(app.toggle.symbol, "stop")
                self.assertEqual(app.check_button["state"], "disabled")
                app.toggle.invoke()
                self.assertEqual(app.state, "stopped")
                self.assertIsNone(app.server)
                self.assertIsNone(app.thread)
                self.assertEqual(getattr(server, step).call_count, 2)
