"""Exercise the desktop controls on temporary loopback ports."""
import json
import socket
import threading
import time
import unittest
from unittest.mock import patch
from urllib.request import ProxyHandler, build_opener

from ocs_bank.bank_server import BUNDLED_BANK, Bank, SERVICE, VERSION, make_server, ocs_config, probe

try:
    import tkinter as tk
except ImportError:
    tk = None
else:
    from ocs_bank.gui import App


@unittest.skipIf(tk is None, "Tkinter is not installed")
class AppTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        self.root.withdraw()
        self.app = None
        self.addCleanup(self.cleanup_window)

    def cleanup_window(self):
        # Do not leave callbacks registered against a destroyed Tk interpreter.
        for timer in self.root.tk.call("after", "info"):
            self.root.after_cancel(timer)
        if self.app and self.app.server:
            self.app.server.shutdown()
            self.app.server.server_close()
        if self.app is None or not self.app.closed:
            self.root.update_idletasks()
            self.root.destroy()

    def wait_for(self, condition):
        deadline = time.monotonic() + 5
        while not condition():
            self.root.update()
            if time.monotonic() > deadline:
                self.fail(f"Timed out in state {self.app.state!r}")
            time.sleep(0.01)

    def launch(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        self.app = App(self.root, port)
        self.wait_for(lambda: self.app.state == "running")
        return self.app

    def test_connection_and_statistics(self):
        app = self.launch()
        health = probe(app.port)
        self.assertEqual(health["service"], SERVICE)
        self.assertEqual(health["version"], VERSION)
        app.check_button.invoke()
        self.wait_for(lambda: app.bank.hits == 1)
        opener = build_opener(ProxyHandler({}))
        with opener.open(f"http://127.0.0.1:{app.port}/search?title=unknown", timeout=3) as response:
            self.assertEqual(json.load(response)["results"], [])
        self.assertEqual((app.bank.requests, app.bank.hits), (2, 1))
        self.wait_for(lambda: app.values["activity"].cget("text") == "2")
        self.assertEqual(app.values["target"].cget("text"), "1")
        self.assertIn("未找到匹配题目", app.activity.cget("text"))

    def test_copy_and_restart(self):
        app = self.launch()
        with patch.object(self.root, "clipboard_clear"), patch.object(self.root, "clipboard_append") as copy:
            app.copy_address_button.invoke()
            copy.assert_called_once_with(f"http://127.0.0.1:{app.port}/search")
            app.copy_button.invoke()
            self.assertEqual(json.loads(copy.call_args.args[0]), ocs_config(app.port))
        app.toggle.invoke()
        self.wait_for(lambda: app.state == "stopped")
        self.assertIsNone(app.server)
        with patch.object(app, "background") as work:
            app.check_button.invoke()
            work.assert_not_called()
        app.toggle.invoke()
        self.wait_for(lambda: app.state == "running")
        self.assertEqual(probe(app.port)["service"], SERVICE)

    def test_help_and_clipboard_error(self):
        app = self.launch()
        app.help_button.invoke()
        win = next(child for child in self.root.winfo_children() if isinstance(child, tk.Toplevel))
        self.assertEqual(win.title(), "配置与帮助")
        self.assertEqual(self.root.grab_current(), win)
        win.destroy()
        with patch.object(self.root, "clipboard_clear", side_effect=tk.TclError("busy")):
            app.copy_button.invoke()
        self.assertIn("剪贴板不可用", app.notice.cget("text"))

    def test_help_window_fits_high_dpi_screen(self):
        with patch.object(self.root, "winfo_screenwidth", return_value=2560), \
                patch.object(self.root, "winfo_screenheight", return_value=1440), \
                patch.object(self.root, "winfo_fpixels", return_value=216):
            self.app = App(self.root, 0)
            self.root.after_cancel(self.app.start_timer)
            with patch.object(tk.Toplevel, "winfo_screenwidth", return_value=2560), \
                    patch.object(tk.Toplevel, "winfo_screenheight", return_value=1440), \
                    patch.object(tk.Toplevel, "geometry") as geometry:
                self.app.show_help()
            win = next(w for w in self.root.winfo_children() if isinstance(w, tk.Toplevel))
            size, x, y = geometry.call_args.args[0].split("+")
            width, height = map(int, size.split("x"))
            self.assertGreaterEqual(int(x), 0)
            self.assertGreaterEqual(int(y), 0)
            self.assertLessEqual(int(x) + width, 2560)
            self.assertLessEqual(int(y) + height + self.app.theme.px(70), 1440)
            self.assertLessEqual(win.minsize()[0], width)
            self.assertLessEqual(win.minsize()[1], height)
            win.destroy()

    def test_confirm_or_cancel_exit(self):
        app = self.launch()
        app.announce("服务已启动。")
        with patch("ocs_bank.gui.messagebox.askyesno", side_effect=[False, True]):
            app.close()
            self.assertEqual(probe(app.port)["service"], SERVICE)
            self.assertIn(app.notice_timer, self.root.tk.call("after", "info"))
            app.close()
            self.wait_for(lambda: app.closed)
        self.assertIsNone(app.server)
        self.assertFalse(self.root.tk.call("after", "info"))

    def test_close_before_start_cancels_only_app_timers(self):
        other = self.root.tk.call("after", 60000, "set unrelated 1")
        self.addCleanup(self.root.tk.call, "after", "cancel", other)
        self.app = App(self.root, 0)
        self.app.announce("准备启动")
        self.app.close()
        self.assertEqual(self.root.tk.call("after", "info"), (other,))

    def test_external_service_disconnect_and_retry(self):
        with make_server(Bank(BUNDLED_BANK), 0) as other:
            threading.Thread(target=other.serve_forever, daemon=True).start()
            try:
                self.app = app = App(self.root, other.server_port)
                self.wait_for(lambda: app.state == "external")
            finally:
                other.shutdown()
        app.check_button.invoke()
        self.wait_for(lambda: app.pending_check is None)
        self.assertEqual(app.banner.itemcget(app.status_title, "text"), "原服务连接失败")
        self.assertEqual(app.toggle.caption, "重试启动")
        self.assertIsNone(app.server)
        app.toggle.invoke()
        self.wait_for(lambda: app.state == "running")
        self.assertEqual(probe(app.port)["service"], SERVICE)

    def test_external_check_can_recover_without_taking_over(self):
        self.app = app = App(self.root, 0)
        app.change_state("external")
        with patch.object(app, "background") as background:
            for result, expected in ((ConnectionRefusedError(), "unreachable"),
                                     ("连接正常", "external"),
                                     (ValueError("检测数据异常"), "external")):
                app.check_button.invoke()
                background.call_args.args[1](result)
                self.assertEqual(app.state, expected)
                self.assertIsNone(app.server)
                self.assertEqual(app.check_button["state"], "normal")

    def test_close_does_not_stop_another_instance(self):
        other = make_server(Bank(BUNDLED_BANK), 0)
        self.addCleanup(other.server_close)
        threading.Thread(target=other.serve_forever, daemon=True).start()
        self.addCleanup(other.shutdown)
        self.app = App(self.root, other.server_port)
        self.wait_for(lambda: self.app.state == "external")
        self.assertIsNone(self.app.server)
        self.app.close()
        self.assertTrue(self.app.closed)
        self.assertFalse(self.root.tk.call("after", "info"))
        self.assertEqual(probe(other.server_port)["service"], SERVICE)


if __name__ == "__main__":
    unittest.main()
