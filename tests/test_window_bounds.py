"""Check logical window dimensions without changing the desktop DPI."""
import unittest
from unittest.mock import Mock

try:
    import tkinter
except ImportError:
    tkinter = None
else:
    from ocs_bank.ui import WINDOW_HEIGHT, WINDOW_WIDTH, Theme


@unittest.skipIf(tkinter is None, "Tkinter is not installed")
class WindowBoundsTests(unittest.TestCase):
    def test_portrait_and_landscape_sizing(self):
        for width, height, dpi in ((1080, 1920, 144), (768, 1366, 120),
                                   (1920, 1080, 96), (3840, 2160, 192)):
            with self.subTest(screen=(width, height), dpi=dpi):
                root = Mock()
                root.winfo_screenwidth.return_value = width
                root.winfo_screenheight.return_value = height
                root.winfo_fpixels.return_value = dpi
                theme = Theme(root)
                self.assertLessEqual(theme.px(WINDOW_WIDTH), width - 30)
                self.assertLessEqual(theme.px(WINDOW_HEIGHT), height - 110)
                if width > height:
                    self.assertEqual(theme.scale, dpi / 96)
