"""Validate external question IDs before inserting them into the index."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ocs_bank.bank_server import Bank


class QuestionIdTests(unittest.TestCase):
    def load_bank(self, *ids):
        questions = [{"id": value, "question": f"测试题{i}", "type": "completion",
                      "answer": "甲", "options": []} for i, value in enumerate(ids)]
        with TemporaryDirectory() as folder:
            path = Path(folder) / "bank.json"
            path.write_text(json.dumps({"questions": questions}), encoding="utf-8")
            return Bank(path)

    def test_invalid_or_duplicate_id_reports_position(self):
        for value in (None, "", " \t　", [], [1], {"id": 2}, True, False, 0, 1.5, "first"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "第 2 题.*ID"):
                self.load_bank("first", value)

    def test_valid_ids_keep_their_original_type_and_value(self):
        ids = ["007", "A-1", 7, -3]
        self.assertEqual([q["id"] for q in self.load_bank(*ids).questions], ids)
