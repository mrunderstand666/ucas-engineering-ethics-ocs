"""Only records with a usable answer should participate in a search."""
import json
from pathlib import Path
import tempfile
import unittest

from ocs_bank.bank_server import Bank


class UsableAnswerTests(unittest.TestCase):
    def make_bank(self, *answers):
        questions = [
            {"id": str(i), "type": "completion", "question": "示例填空",
             "answer": answer, "options": []}
            for i, answer in enumerate(answers, 1)
        ]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bank.json"
            path.write_text(json.dumps({"questions": questions}), encoding="utf-8")
            return Bank(path)

    def test_blank_answers_are_counted_only_in_total(self):
        bank = self.make_bank("", " \t\n", "　")
        self.assertEqual(len(bank.questions), 3)
        self.assertEqual(bank.queryable, 0)
        result = bank.search("示例填空")
        self.assertEqual(result["code"], 0)
        self.assertEqual(result["results"], [])

    def test_missing_answers_do_not_hide_a_valid_record(self):
        bank = self.make_bank("", "答案甲#答案乙", "  ")
        self.assertEqual(bank.queryable, 1)
        result = bank.search("示例填空")
        self.assertEqual(result["code"], 1)
        self.assertEqual([q["id"] for q in result["results"]], ["2"])
        self.assertEqual(result["results"][0]["answer"], "答案甲#答案乙")

    def test_conflicting_nonblank_answers_remain_ambiguous(self):
        bank = self.make_bank("甲", "  ", "乙")
        result = bank.search("示例填空")
        self.assertEqual(result["code"], 0)
        self.assertIn("歧义", result["msg"])
        self.assertEqual(result["results"], [])
