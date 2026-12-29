"""Validation must return to an interactive shell without a prompt."""
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ocs_bank import bank_server


class CheckExitTests(unittest.TestCase):
    def test_invalid_bank_only_pauses_on_normal_startup(self):
        with TemporaryDirectory() as folder:
            missing = str(Path(folder) / "missing.json")
            for flags in (["--check"], []):
                with (
                    self.subTest(flags=flags),
                    patch("sys.argv", ["bank_server", "--bank", missing, *flags]),
                    patch("sys.stdout", new_callable=io.StringIO) as output,
                    patch.object(bank_server, "pause_on_error") as pause,
                ):
                    self.assertEqual(bank_server.main(), 1)
                    self.assertIn("题库加载失败", output.getvalue())
                    self.assertEqual(pause.call_count, 0 if flags else 1)
