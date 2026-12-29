"""Compare options independently of order, preserving their multiplicities."""
import json
from pathlib import Path
import tempfile
import unittest

from ocs_bank.bank_server import BUNDLED_BANK, Bank


class OptionCountTests(unittest.TestCase):
    def test_extra_copy_never_matches_a_bundled_choice(self):
        bank = Bank(BUNDLED_BANK)
        for q in bank.questions:
            if not q["options"]:
                continue
            with self.subTest(id=q["id"]):
                lines = [o["text"] for o in q["options"]]
                options = "\n".join(lines + lines[:1])
                self.assertEqual(bank.search(q["question"], q["type"], options)["results"], [])

    def test_compare_counts_even_when_lengths_are_equal(self):
        row = {"id": "a", "question": "示例题", "type": "single", "answer": "乙",
               "options": [{"text": text} for text in ("甲", "甲", "乙")]}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "questions.json"
            path.write_text(json.dumps({"questions": [row]}), encoding="utf-8")
            bank = Bank(path)
        self.assertEqual(bank.search("示例题", options="乙\n甲\n甲")["code"], 1)
        for options in ("甲\n乙", "甲\n乙\n乙"):
            with self.subTest(options=options):
                self.assertEqual(bank.search("示例题", options=options)["results"], [])
