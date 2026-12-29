"""Check that unrelated optionless records cannot win a choice lookup."""
import json
from pathlib import Path
import tempfile
import unittest

from ocs_bank.bank_server import Bank


class OptionFilterTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "questions.json"
        rows = [
            {"id": "choice", "type": "single", "question": "示例题", "answer": "甲",
             "options": [{"text": "甲"}, {"text": "乙"}]},
            {"id": "blank", "type": "completion", "question": "示例题", "answer": "丙", "options": []},
            {"id": "judge", "type": "judgement", "question": "示例题", "answer": "正确", "options": []},
        ]
        path.write_text(json.dumps({"questions": rows}), encoding="utf-8")
        self.bank = Bank(path)

    def test_choices_disambiguate_identical_titles(self):
        result = self.bank.search("示例题", options="B. 乙\nA. 甲")
        self.assertEqual([r["id"] for r in result["results"]], ["choice"])
        self.assertEqual(self.bank.search("示例题", options="甲\n丁")["results"], [])
        self.assertEqual(self.bank.search("示例题", "completion", "甲\n丁")["results"], [])

    def test_judgement_labels_without_stored_options(self):
        for options in ("B. 错误\nA. 正确", "对\n错", "√\n×", "是\n否", "True\nFalse"):
            with self.subTest(options=options):
                result = self.bank.search("示例题", options=options)
                self.assertEqual([r["id"] for r in result["results"]], ["judge"])

    def test_omitted_options_still_use_type(self):
        for options in ("", "undefined", "null", "${options}"):
            with self.subTest(options=options):
                result = self.bank.search("示例题", "completion", options)
                self.assertEqual(result["results"][0]["id"], "blank")
                self.assertEqual(self.bank.search("示例题", options=options)["results"], [])
