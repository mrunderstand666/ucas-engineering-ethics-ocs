"""Windows desktop console for the read-only OCS question bank."""
import http.client
import json
import queue
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import ProxyHandler, build_opener

from PIL import Image, ImageTk

from .bank_server import (BUNDLED_BANK, Bank, DEFAULT_PORT, SERVICE, VERSION,
                          make_server, ocs_config, probe, valid_health)
from .ui import ASSETS, BG, BLUE, ERROR, FIELD, INK, LINE, MUTED, NAVY, WHITE
from .ui import WINDOW_HEIGHT, WINDOW_WIDTH, Action, Panel, Theme, icon, surface


TITLE = "OCS 本地题库"
HINT = "首次使用请先复制配置"
EXTERNAL_STATES = {"external", "unreachable", "occupied"}
CHECKABLE_STATES = EXTERNAL_STATES | {"running"}


class UnrecognizedService(ValueError):
    """The port responded, but its health response does not identify our service."""


class ActivityBank(Bank):
    def __init__(self, path):
        super().__init__(path)
        self.lock = threading.Lock()
        self.requests = self.hits = 0
        self.latest = "等待 OCS 查询"

    def search(self, *args, **kwargs):
        result = super().search(*args, **kwargs)
        with self.lock:
            self.requests += 1
            self.hits += bool(result["results"])
            self.latest = time.strftime("%H:%M:%S") + ("  找到答案" if result["results"] else "  未找到匹配题目")
        return result


class App:
    def __init__(self, root, port=DEFAULT_PORT):
        self.root, self.port = root, port
        self.bank = ActivityBank(BUNDLED_BANK)
        self.server = self.thread = None
        self.state = "stopped"
        self.busy = self.closed = False
        self.messages = queue.Queue()
        self.notice_timer = None
        self.last_activity = None
        self.theme = Theme(root)
        p = self.theme.px
        root.title(TITLE)
        root.configure(bg=BG)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.icon = ImageTk.PhotoImage(icon("brand", p(32)), master=root)
        root.iconphoto(True, self.icon)
        root.geometry(f"{p(WINDOW_WIDTH)}x{p(WINDOW_HEIGHT)}")
        self.build()
        root.minsize(p(720), p(604))
        self.drain_timer = root.after(80, self.drain)
        self.start_timer = root.after(200, self.start)

    def build(self):
        t = self.theme
        p = t.px
        header = tk.Frame(self.root, bg=WHITE, height=p(60))
        header.pack(fill="x")
        header.pack_propagate(False)
        t.label(header, "   " + TITLE, 21, INK, True, symbol=("brand", p(36), BLUE)).pack(
            side="left", padx=(p(20), p(18)))
        tk.Frame(header, bg="#BFCADC", width=1, height=p(23)).pack(side="left")
        t.label(header, "工程伦理（玉泉路）", 16, MUTED).pack(side="left", padx=p(17))
        self.help_button = Action(header, t, "配置与帮助", self.show_help, "help", 124, 36, "help")
        self.help_button.pack(side="right", padx=p(11))
        tk.Frame(self.root, bg=LINE, height=1).pack(fill="x")

        footer = tk.Frame(self.root, height=p(39), bg="#ECF1F8", padx=p(20))
        footer.pack(side="bottom", fill="x")
        footer.pack_propagate(False)
        self.activity = t.label(footer, "", 14, MUTED, symbol=("clock", p(17), MUTED))
        self.activity.pack(side="left")
        t.label(footer, f"v{VERSION}", 14, MUTED, family="Segoe UI").pack(side="right")
        tk.Frame(self.root, bg=LINE, height=1).pack(side="bottom", fill="x")

        # Bound the banner aspect ratio on maximized and portrait displays.
        area = tk.Frame(self.root, bg=BG)
        area.pack(fill="both", expand=True)
        main = tk.Frame(area, bg=BG)

        def layout(event):
            width = min(event.width - p(40), p(1140), round(event.height * 1.96))
            height = min(event.height - p(38), p(302) + round(width * 0.33))
            main.place(relx=0.5, rely=0.5, anchor="center", width=width, height=height)

        area.bind("<Configure>", layout)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(0, weight=1)
        self.build_banner(main)
        self.build_stats(main)
        self.build_connection(main)
        self.change_state("starting")
        self.refresh_activity()

    def build_banner(self, parent):
        t = self.theme
        p = t.px
        self.banner = c = tk.Canvas(parent, bg=BG, bd=0, highlightthickness=0, height=p(158), width=1)
        c.grid(row=0, column=0, sticky="nsew")
        with Image.open(ASSETS / "bridge.png") as image:
            self.bridge = image.convert("RGB")
        backdrop = c.create_image(0, 0, anchor="nw")
        self.dot = c.create_image(0, 0)
        self.status_title = c.create_text(0, 0, anchor="w", fill=WHITE, font=t.font(32, True))
        self.status_note = c.create_text(0, 0, anchor="w", fill="#E1EAFF", font=t.font(16))
        self.toggle = Action(c, t, "启动服务", self.toggle_service, "play", 128, 38, "banner")
        self.toggle.configure(bg=NAVY, activebackground=NAVY)
        button = c.create_window(0, 0, anchor="w", window=self.toggle)

        def resize(event):
            w, h = event.width, event.height
            self.art = ImageTk.PhotoImage(surface((w, h), NAVY, radius=p(13), artwork=self.bridge), master=c)
            c.itemconfigure(backdrop, image=self.art)
            mid = h // 2
            c.coords(self.dot, p(41), mid - p(45))
            c.coords(self.status_title, p(68), mid - p(46))
            c.coords(self.status_note, p(29), mid - p(5))
            c.itemconfigure(self.status_note, width=round(w * 0.46))
            c.coords(button, p(29), mid + p(43))

        c.bind("<Configure>", resize)

    def build_stats(self, parent):
        t = self.theme
        p = t.px
        panel = Panel(parent, t, square_top=True)
        panel.grid(row=1, column=0, sticky="ew")
        row = panel.body
        self.values = {}
        chapters = {q.get("chapter") for q in self.bank.questions}
        for i, (key, caption, value, unit) in enumerate((
            ("book", "内置题目", len(self.bank.questions), "道"),
            ("layers", "章节测验", len(chapters), "个"),
            ("activity", "查询次数", 0, "次"),
            ("target", "命中次数", 0, "次"),
        )):
            row.grid_columnconfigure(i, weight=1, uniform="metrics")
            if i:
                tk.Frame(row, bg=LINE, width=1).grid(row=0, column=i, sticky="nsw", pady=(p(17), p(5)))
            cell = tk.Frame(row, bg=WHITE)
            cell.grid(row=0, column=i, sticky="w", padx=p(14 if not i else 25), pady=(p(17), p(5)))
            t.label(cell, "  " + caption, 15, MUTED, symbol=(key, p(23), BLUE)).pack(anchor="w")
            metric = t.label(cell, str(value), 34, INK, True, family="Segoe UI")
            metric.pack(side="left", pady=(p(3), 0))
            t.label(cell, unit, 14, MUTED).pack(side="left", padx=p(9), pady=(p(15), 0))
            self.values[key] = metric

    def build_connection(self, parent):
        t = self.theme
        p = t.px
        panel = Panel(parent, t)
        panel.grid(row=2, column=0, sticky="ew", pady=(p(17), 0))
        body = panel.body
        t.label(body, "OCS 查询地址", 19, INK, True).pack(anchor="w", padx=p(10), pady=(p(16), p(11)))
        field = Panel(body, t, color=FIELD, radius=7)
        field.pack(fill="x", padx=p(10))
        self.address = tk.StringVar(master=self.root, value=f"http://127.0.0.1:{self.port}/search")
        self.copy_address_button = Action(field.body, t, "", self.copy_address, "copy", 36, 34, "address")
        self.copy_address_button.pack(side="right", pady=(p(6), 0))
        self.entry = tk.Entry(field.body, textvariable=self.address, state="readonly", relief="flat",
                              readonlybackground=FIELD, fg=INK, font=t.font(18, family="Consolas"),
                              bd=0, highlightthickness=0, selectbackground=BLUE, selectforeground=WHITE)
        self.entry.pack(fill="x", expand=True, side="left", padx=p(8), pady=(p(6), 0))
        row = tk.Frame(body, bg=WHITE)
        row.pack(fill="x", padx=p(10), pady=(p(15), p(7)))
        self.copy_button = Action(row, t, "复制 OCS 配置", self.copy_config, "copy", 169, style="primary")
        self.copy_button.pack(side="left")
        self.check_button = Action(row, t, "检测连接", self.check_connection, "plug", 129)
        self.check_button.pack(side="left", padx=p(14))
        self.notice = t.label(row, HINT, 14, MUTED, justify="left")
        self.notice.pack(side="left", fill="x", expand=True)
        self.notice.bind("<Configure>", lambda e: self.notice.configure(wraplength=max(1, e.width - p(4))))

    def announce(self, text, error=False):
        if self.notice_timer:
            self.root.after_cancel(self.notice_timer)
            self.notice_timer = None
        self.notice.configure(text=text, fg=ERROR if error else BLUE)
        if not error:
            self.notice_timer = self.root.after(8000, lambda: self.notice.configure(text=HINT, fg=MUTED))

    def change_state(self, state, detail=""):
        # A pending check belongs only to the current service instance.
        self.pending_check = None
        self.state = state
        title, note, color, action = {
            "running": ("服务运行中", "仅限本机访问，最小化后服务将继续运行。", "#BAEBFF", "停止服务"),
            "stopped": ("服务已停止", "启动服务后，OCS 即可继续查询。", "#C3CBDD", "启动服务"),
            "starting": ("正在启动…", "正在加载内置题库并准备查询接口。", "#FFCF77", "正在启动…"),
            "stopping": ("正在停止…", "正在释放查询端口，请稍候。", "#FFCF77", "正在停止…"),
            "external": ("已有题库服务运行", "请先关闭原服务，再回到此窗口重试。", "#FFCF77", "重试启动"),
            "unreachable": ("原服务连接失败", "请检查原服务，或点击“重试启动”。", "#FF9F9A", "重试启动"),
            "occupied": ("端口未提供题库服务", "请检查占用端口的程序，然后重试。", "#FF9F9A", "重试启动"),
            "error": ("服务未能启动", detail, "#FF9F9A", "重试启动"),
            "stop_error": ("服务未能停止", detail, "#FF9F9A", "重试停止"),
        }[state]
        c = self.banner
        c.itemconfigure(self.status_title, text=title)
        c.itemconfigure(self.status_note, text=note)
        self.indicator = ImageTk.PhotoImage(icon("status", self.theme.px(32), color), master=c)
        c.itemconfigure(self.dot, image=self.indicator)
        self.toggle.set_action(action, "stop" if state in ("running", "stopping", "stop_error") else "play",
                               state not in ("starting", "stopping"))
        self.check_button.set_enabled(state in CHECKABLE_STATES)

    def refresh_activity(self):
        with self.bank.lock:
            stats = self.bank.requests, self.bank.hits, self.bank.latest
        if stats != self.last_activity:
            requests, hits, latest = stats
            for key, value in (("activity", requests), ("target", hits)):
                size = min(34, 172 // len(str(value)))
                self.values[key].configure(text=str(value), font=self.theme.font(size, True, "Segoe UI"))
            self.activity.configure(text="  " + latest)
            self.last_activity = stats

    def background(self, work, callback):
        def run():
            try:
                result = work()
            except Exception as exc:
                result = exc
            self.messages.put((callback, result))
        threading.Thread(target=run, daemon=True).start()

    def drain(self):
        self.drain_timer = None
        if self.closed:
            return
        while not self.messages.empty():
            callback, result = self.messages.get_nowait()
            callback(result)
            if self.closed:
                return
        self.refresh_activity()
        if self.state == "running" and self.thread and not self.thread.is_alive():
            self.server.server_close()
            self.server = self.thread = None
            self.change_state("error", "服务意外结束，请点击重试启动。")
        self.drain_timer = self.root.after(150, self.drain)

    def start(self):
        if self.busy or self.server:
            return
        retry_external = self.state in EXTERNAL_STATES
        self.busy = True
        self.change_state("starting")
        def work():
            try:
                server = make_server(self.bank, self.port)
            except OSError as exc:
                if probe(self.port).get("service") == SERVICE:
                    return "external"
                if retry_external:
                    return "occupied"
                raise RuntimeError(f"端口 {self.port} 不可用，请检查端口占用后重试。") from exc
            thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.15}, daemon=True)
            thread.start()
            return server, thread
        def done(result):
            self.busy = False
            if isinstance(result, Exception):
                self.change_state("error", str(result))
            elif result == "external":
                self.change_state("external")
                if retry_external:
                    self.announce("已识别到原服务，可点击“检测连接”确认。")
            elif result == "occupied":
                self.change_state("occupied")
                self.announce(f"端口 {self.port} 不可用，请检查端口占用。", error=True)
            else:
                self.server, self.thread = result
                self.change_state("running")
                if self.notice["text"] != HINT:
                    self.announce("服务已启动。")
        self.background(work, done)

    def stop(self, close=False):
        if self.busy:
            return
        if not self.server:
            if close:
                self._destroy()
            return
        self.busy = True
        self.change_state("stopping")
        server = self.server
        def work():
            server.shutdown()
            server.server_close()
        def done(result):
            self.busy = False
            if isinstance(result, Exception):
                self.change_state("stop_error", str(result) or "请点击重试停止。")
                return
            self.server = self.thread = None
            if close:
                self._destroy()
            else:
                self.change_state("stopped")
                self.announce("服务已停止，可以随时再次启动。")
        self.background(work, done)

    def toggle_service(self):
        if self.server:
            self.stop()
        else:
            self.start()

    def config_json(self):
        return json.dumps(ocs_config(self.port), ensure_ascii=False, indent=2)

    def copy_text(self, value, message):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(value)
        except tk.TclError:
            self.announce("剪贴板不可用，请稍后重试。", error=True)
            return False
        self.announce(message)
        return True

    def copy_config(self):
        return self.copy_text(self.config_json(), "配置已复制，请在 OCS 题库配置中粘贴并保存。")

    def copy_address(self):
        return self.copy_text(self.address.get(), "查询地址已复制。")

    def check_connection(self):
        if self.state not in CHECKABLE_STATES:
            return
        check = self.pending_check = object()
        service_verified = False
        self.check_button.set_enabled(False)
        self.announce("正在检测本机连接和答案…")
        def work():
            nonlocal service_verified
            opener = build_opener(ProxyHandler({}))
            q = next(q for q in self.bank.questions if q["id"] == "53546")
            try:
                with opener.open(f"http://127.0.0.1:{self.port}/health", timeout=3) as response:
                    health = json.load(response)
            except (ValueError, http.client.HTTPException, HTTPError) as exc:
                raise UnrecognizedService("无法识别此端口的健康检查响应。") from exc
            if not valid_health(health):
                raise UnrecognizedService("此端口未返回有效的题库服务状态。")
            service_verified = True
            params = urlencode({"title": q["question"], "type": q["type"]})
            with opener.open(f"http://127.0.0.1:{self.port}/search?{params}", timeout=3) as response:
                result = json.load(response)
            if not any(r["id"] == q["id"] and r["answer"] == q["answer"] for r in result["results"]):
                raise ValueError("接口已连接，但测试题的答案不匹配。")
            return f"连接正常：{health['questions']} 道题可读取，测试答案正确。"
        def done(result):
            if self.pending_check is not check or self.closed:
                return
            self.pending_check = None
            if self.state in EXTERNAL_STATES:
                if isinstance(result, UnrecognizedService):
                    self.change_state("occupied")
                elif isinstance(result, OSError) and not isinstance(result, HTTPError):
                    self.change_state("unreachable")
                elif service_verified or not isinstance(result, Exception):
                    self.change_state("external")
            self.check_button.set_enabled(True)
            self.announce(str(result) if not isinstance(result, Exception) else f"检测失败：{result}",
                          isinstance(result, Exception))
        self.background(work, done)

    def show_help(self):
        t = self.theme
        p = t.px
        win = tk.Toplevel(self.root)
        win.title("配置与帮助")
        win.configure(bg=BG)
        win.transient(self.root)
        win.bind("<Escape>", lambda event: win.destroy())
        heading = tk.Frame(win, bg=WHITE, padx=p(23), pady=p(15))
        heading.pack(fill="x")
        t.label(heading, "  把题库接入 OCS", 20, INK, True, symbol=("brand", p(31), BLUE)).pack(side="left")
        t.label(heading, f"v{VERSION}", 14, MUTED, family="Segoe UI").pack(side="right")
        tk.Frame(win, bg=LINE, height=1).pack(fill="x")

        body = tk.Frame(win, bg=BG, padx=p(22), pady=p(17))
        body.pack(fill="both", expand=True)
        for i, step in enumerate((
            "确认主窗口显示“服务运行中”，点击下方的“复制 OCS 配置”。",
            "打开 OCS 的「通用 → 全局设置 → 题库配置」，粘贴配置并保存。",
            "已有其他题库时，只追加方括号内的对象，保留原有配置。",
        ), 1):
            row = tk.Frame(body, bg=BG)
            row.pack(fill="x", pady=(0, p(8)))
            t.label(row, f"0{i}", 15, BLUE, True, family="Segoe UI").pack(side="left", padx=(0, p(12)))
            t.label(row, step, 14).pack(side="left")

        bottom = tk.Frame(body, bg=BG)
        bottom.pack(side="bottom", fill="x", pady=(p(14), 0))
        feedback = t.label(bottom, "", 14, BLUE)

        def copy():
            ok = self.copy_config()
            feedback.configure(text="已复制到剪贴板" if ok else "剪贴板不可用，请重试", fg=BLUE if ok else ERROR)

        copy_button = Action(bottom, t, "复制 OCS 配置", copy, "copy", 169, style="primary")
        copy_button.pack(side="left")
        feedback.pack(side="left", padx=p(14))
        Action(bottom, t, "关闭", win.destroy, None, 88).pack(side="right")
        preview = Panel(body, t)
        preview.pack(fill="both", expand=True, pady=(p(7), 0))
        head = tk.Frame(preview.body, bg=WHITE)
        head.pack(fill="x", padx=p(6), pady=(p(12), p(10)))
        t.label(head, "配置预览", 15, INK, True).pack(side="left")
        t.label(head, "JSON", 14, MUTED, family="Consolas").pack(side="right")
        tk.Frame(preview.body, bg=LINE, height=1).pack(fill="x")
        scroll = ttk.Scrollbar(preview.body, orient="vertical")
        text = tk.Text(preview.body, wrap="word", height=10, width=32, font=t.font(14, family="Consolas"),
                       bg=WHITE, fg=INK, relief="flat", padx=p(6), pady=p(10), bd=0, highlightthickness=0,
                       yscrollcommand=scroll.set, selectbackground=BLUE, selectforeground=WHITE)
        scroll.configure(command=text.yview)
        scroll.pack(side="right", fill="y", pady=(p(5), 0))
        text.pack(fill="both", expand=True)
        config = self.config_json()
        text.insert("1.0", config)
        text.tag_configure("key", foreground="#154EC4")
        for n, line in enumerate(config.splitlines(), 1):
            if '": ' in line:
                text.tag_add("key", f"{n}.0", f"{n}.{line.index(':')}")
        text.configure(state="disabled")
        # Fit the dialog before centering it so the scaled bottom margin still fits.
        available_w = win.winfo_screenwidth()
        available_h = max(1, win.winfo_screenheight() - p(70))
        w, h = min(p(690), available_w), min(p(618), available_h)
        win.minsize(min(p(580), w), min(p(440), h))
        x = self.root.winfo_rootx() + (self.root.winfo_width() - w) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - h) // 2
        x = max(0, min(x, available_w - w))
        y = max(0, min(y, available_h - h))
        win.geometry(f"{w}x{h}+{x}+{y}")
        win.grab_set()
        win.focus_set()

    def _destroy(self):
        self.closed = True
        self.pending_check = None
        for timer in (self.start_timer, self.drain_timer, self.notice_timer):
            if timer is not None:
                self.root.after_cancel(timer)
        # Finish pending Tk theme changes before the widgets disappear.
        self.root.update_idletasks()
        self.root.destroy()

    def close(self):
        if self.busy:
            self.announce("正在处理服务操作，请稍候再关闭。")
            return
        if self.server:
            if messagebox.askyesno("退出题库服务？", "退出后 OCS 将无法查询这份本地题库。\n\n需要继续使用时，可以最小化本窗口。\n确定停止服务并退出吗？", parent=self.root):
                self.stop(close=True)
        else:
            self._destroy()


def main():
    if sys.platform == "win32":
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    try:
        App(root)
    except Exception as exc:
        root.withdraw()
        messagebox.showerror("题库无法加载", str(exc), parent=root)
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
