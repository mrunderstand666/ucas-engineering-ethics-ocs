"""Check question bank resolution without using a developer's external files."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ocs_bank import bank_server


class BankPathTests(unittest.TestCase):
    def test_bundled_bank_is_relative_to_the_package(self):
        with TemporaryDirectory() as folder:
            package = Path(folder) / "repo" / "ocs_bank"
            with patch.object(bank_server, "PACKAGE_DIR", package):
                selected = bank_server.resolve_bank()
        self.assertEqual(selected, Path(bank_server.__file__).resolve().parent / "data" / "seed.json")
        self.assertTrue(selected.is_file())

    def test_cli_keeps_explicit_and_legacy_bank_priority(self):
        with TemporaryDirectory() as folder:
            package = Path(folder) / "repo" / "ocs_bank"
            package.mkdir(parents=True)
            external = Path(folder) / "题库.json"
            external.touch()
            explicit = package.parent / "custom.json"
            explicit.touch()
            with patch.object(bank_server, "PACKAGE_DIR", package):
                self.assertEqual(bank_server.resolve_bank(), external)
                self.assertEqual(bank_server.resolve_bank(explicit), explicit.resolve())
