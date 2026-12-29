"""The validation command must never signal a running service."""
import io
import unittest
from unittest.mock import patch

from ocs_bank import bank_server


class CliActionTests(unittest.TestCase):
    def test_check_and_stop_are_mutually_exclusive(self):
        for flags in (["--check", "--stop"], ["--stop", "--check"]):
            with (
                self.subTest(flags=flags),
                patch("sys.argv", ["bank_server", *flags]),
                patch("sys.stderr", new_callable=io.StringIO) as errors,
                patch.object(bank_server, "windows_stop_event", return_value=(None, None)) as event,
            ):
                with self.assertRaises(SystemExit) as exit_code:
                    bank_server.main()
                self.assertEqual(exit_code.exception.code, 2)
                self.assertIn("--check", errors.getvalue())
                self.assertIn("--stop", errors.getvalue())
                event.assert_not_called()
