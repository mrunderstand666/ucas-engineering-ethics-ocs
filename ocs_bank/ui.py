"""DPI-aware Tk controls and artwork shared by the main window and help."""
from pathlib import Path
import tkinter as tk
from tkinter import font

from PIL import Image, ImageDraw, ImageTk


ASSETS = Path(__file__).resolve().parent / "assets"
WINDOW_WIDTH = 824
WINDOW_HEIGHT = 620
BG = "#F3F6FB"
WHITE = "#FFFFFF"
INK = "#0D1C3B"
MUTED = "#52617A"
LINE = "#D4DDEB"
BLUE = "#104EE1"
NAVY = "#062266"
FIELD = "#F3F6FB"
ERROR = "#A62E28"


def icon(name, size, color=BLUE):
    """Draw at a higher resolution so thin strokes survive fractional scaling."""
    side = size * 4
    image = Image.new("RGBA", (side, side))
    draw = ImageDraw.Draw(image)
    scale = side / 24

    def points(coords):
        return [round(n * scale) for n in coords]

    def stroke(*coords, width=1.9):
        draw.line(points(coords), color, round(width * scale), joint="curve")

    def circle(box, filled=False):
        draw.ellipse(points(box), color if filled else None, color, round(1.9 * scale))

    if name == "status":
        for radius, opacity in ((12, 20), (10, 42), (8.5, 98)):
            draw.ellipse(points([12 - radius, 12 - radius, 12 + radius, 12 + radius]),
                         fill=(50, 144, 255, opacity))
        circle([6, 6, 18, 18], True)
    elif name in ("layers", "brand"):
        if name == "brand":
            draw.polygon(points([1, 8, 12, 3, 23, 8, 12, 13]), color)
        else:
            stroke(1, 7, 12, 2, 23, 7, 12, 12, 1, 7)
        stroke(1.6, 12, 12, 17, 22.4, 12, width=2.1)
        stroke(1.6, 17, 12, 22, 22.4, 17, width=2.1)
    elif name == "book":
        stroke(12, 6, 9, 4, 5, 3.7, 1.7, 4.5, 1.7, 19, 5, 18.3, 9, 18.7,
               12, 21, 15, 18.7, 19, 18.3, 22.3, 19, 22.3, 4.5, 19, 3.7, 15, 4, 12, 6, 12, 21)
    elif name == "activity":
        stroke(0, 12, 6, 12, 10, 3, 15, 21, 18, 12, 24, 12, width=2)
    elif name == "target":
        circle([3, 3, 21, 21])
        circle([10, 10, 14, 14], True)
        for tick in [(12, 0, 12, 6), (12, 18, 12, 24), (0, 12, 6, 12), (18, 12, 24, 12)]:
            stroke(*tick)
    elif name == "help":
        circle([1.6, 1.6, 22.4, 22.4])
        draw.arc(points([8.6, 6, 15.5, 12.3]), 185, 450, color, round(2 * scale))
        stroke(12, 11.5, 12, 14.5)
        circle([10.9, 16.4, 13.1, 18.6], True)
    elif name == "clock":
        circle([2, 2, 22, 22])
        stroke(12, 5.5, 12, 12, 17, 14)
    elif name == "copy":
        stroke(5.8, 7.7, 4, 7.7, 2.5, 9.2, 2.5, 20, 4, 21.5, 14.8, 21.5, 16.3, 20, 16.3, 18.5)
        draw.rounded_rectangle(points([7.5, 2, 22, 16.6]), 2.8 * scale,
                               outline=color, width=round(2 * scale))
    elif name == "plug":
        stroke(8, 2, 8, 8)
        stroke(16, 2, 16, 8)
        stroke(4.5, 7.5, 19.5, 7.5, 19.5, 11)
        draw.arc(points([4.5, 3.5, 19.5, 18.5]), 0, 180, color, round(2 * scale))
        stroke(4.5, 7, 4.5, 11)
        stroke(12, 18, 12, 23)
    elif name == "stop":
        draw.rounded_rectangle(points([4, 4, 20, 20]), 2 * scale, color)
    elif name == "play":
        draw.polygon(points([5, 2, 21, 12, 5, 22]), color)
    else:
        raise ValueError(name)
    return image.resize((size, size), Image.Resampling.LANCZOS)


def surface(size, color, border=None, radius=10, square_top=False, artwork=None):
    """A crisp rounded surface with optional top edge shared with a banner."""
    w, h = size
    mask = Image.new("L", (4 * w, 4 * h))
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, -4 * radius if square_top else 0, 4 * w - 1,
                            4 * (h + radius) if artwork else 4 * h - 1),
                           4 * radius, fill=255)
    image = artwork.resize(size, Image.Resampling.LANCZOS) if artwork else Image.new("RGB", size, color)
    if border:
        draw.rounded_rectangle((4, -4 * radius if square_top else 4, 4 * w - 5, 4 * h - 5),
                               4 * (radius - 1), fill=0)
        image.paste(border, (0, 0, w, h), mask.resize(size, Image.Resampling.LANCZOS))
        # Keep the interior opaque, including its border.
        draw.rounded_rectangle((0, -4 * radius if square_top else 0, 4 * w - 1, 4 * h - 1),
                               4 * radius, fill=255)
    image.putalpha(mask.resize(size, Image.Resampling.LANCZOS))
    return image


class Theme:
    def __init__(self, root):
        scale = root.winfo_fpixels("1i") / 96
        self.scale = min(round(scale * 100) / 100, (root.winfo_screenheight() - 110) / WINDOW_HEIGHT,
                         (root.winfo_screenwidth() - 30) / WINDOW_WIDTH)

    def px(self, value):
        return round(self.scale * value)

    def font(self, size, bold=False, family="Microsoft YaHei UI"):
        return family, -self.px(size), "bold" if bold else "normal"

    def label(self, parent, text, size=14, color=INK, bold=False, *, family="Microsoft YaHei UI",
              symbol=None, **kwargs):
        label = tk.Label(parent, text=text, bg=parent["bg"], fg=color, bd=0, padx=0, pady=0,
                         font=self.font(size, bold, family), anchor="w", **kwargs)
        if symbol:
            label.image = ImageTk.PhotoImage(icon(*symbol), master=parent)
            label.configure(image=label.image, compound="left")
        return label


class Panel(tk.Frame):
    """Keep regular geometry-managed widgets above a resizable rounded background."""
    def __init__(self, parent, theme, *, color=WHITE, radius=12, square_top=False):
        super().__init__(parent, bg=parent["bg"])
        self.back = tk.Label(self, bg=parent["bg"], bd=0, padx=0, pady=0)
        self.back.place(x=0, y=0, relwidth=1, relheight=1)
        self.body = tk.Frame(self, bg=color)
        self.body.pack(fill="both", expand=True, padx=theme.px(radius), pady=(1, theme.px(radius)))

        def redraw(event):
            if event.width > 3 and event.height > 3:
                img = surface((event.width, event.height), color, LINE, theme.px(radius), square_top)
                self.back.image = ImageTk.PhotoImage(img, master=self)
                self.back.configure(image=self.back.image)

        self.bind("<Configure>", redraw)


# background, hover, pressed, text, border
STYLES = {
    "primary": (BLUE, "#083FC2", "#0A359E", WHITE, None),
    "secondary": (WHITE, "#EFF4FF", "#E2EBFF", INK, "#A8B6CF"),
    "banner": ("#102E70", "#21458A", "#345797", WHITE, "#C8DDFF"),
    "help": (WHITE, "#EFF4FF", "#E2EBFF", MUTED, None),
    "address": (FIELD, "#DFE8FC", "#D0DEFA", MUTED, None),
}


class Action(tk.Button):
    """Native command, focus, keyboard and disabled handling with a custom background."""
    def __init__(self, parent, theme, text, command, symbol, width, height=40, style="secondary"):
        self.theme, self.style = theme, style
        self.size = theme.px(width), theme.px(height)
        self.hover = self.pressed = self.focused = False
        bg = parent["bg"]
        super().__init__(parent, command=command, compound="center", relief="flat", overrelief="flat",
                         borderwidth=0, highlightthickness=0, takefocus=True, padx=0, pady=0,
                         bg=bg, activebackground=bg, font=theme.font(15, style == "primary"))
        # Windows Tk stipples disabled button images. Keep the disabled label legible.
        self.disabled_face = tk.Label(self, compound="center", bd=0, padx=0, pady=0,
                                      font=self["font"], cursor="arrow")
        self.set_action(text, symbol)
        for event, attr, value in (("<Enter>", "hover", True), ("<Leave>", "hover", False),
                                   ("<ButtonPress-1>", "pressed", True), ("<ButtonRelease-1>", "pressed", False),
                                   ("<FocusIn>", "focused", True), ("<FocusOut>", "focused", False)):
            self.bind(event, lambda e, k=attr, v=value: self._update(k, v))
        self.bind("<Return>", lambda e: self.invoke())

    def _update(self, attr, value):
        setattr(self, attr, value)
        self._render()

    def set_action(self, text, symbol, enabled=True):
        self.caption, self.symbol = text, symbol
        self.set_enabled(enabled)

    def set_enabled(self, enabled):
        self.configure(state="normal" if enabled else "disabled", cursor="hand2" if enabled else "arrow")
        self._render()

    def _render(self):
        bg, hover, pressed, fg, border = STYLES[self.style]
        disabled = self["state"] == "disabled"
        if disabled:
            if self.style == "banner":
                fg = border = "#B6C9F2"
            else:
                bg, fg, border = "#F7F8FB", "#8D9AB2", LINE
        elif self.hover:
            bg = pressed if self.pressed else hover
        if self.focused:
            border = "#77BDFF" if self.style in ("banner", "primary") else BLUE
        p = self.theme.px
        image = surface(self.size, bg, border, p(7))
        # Match the text offset to the icon without rasterizing the actual label.
        text = self.caption
        if self.symbol:
            label_font = font.Font(root=self, font=self["font"])
            size = p(19 if self.style != "help" else 21)
            prefix = "\u2003\u2002\u2009" if text else ""
            text = prefix + text
            x = (self.size[0] - label_font.measure(text)) // 2 if text else (self.size[0] - size) // 2
            glyph = icon(self.symbol, size, fg)
            image.alpha_composite(glyph, (x, (self.size[1] - size) // 2))
        self.image = ImageTk.PhotoImage(image, master=self)
        self.configure(image=self.image, text=text, fg=fg, activeforeground=fg, disabledforeground=fg)
        if disabled:
            self.disabled_face.configure(image=self.image, text=text, fg=fg, bg=self["bg"])
            self.disabled_face.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            self.disabled_face.place_forget()
