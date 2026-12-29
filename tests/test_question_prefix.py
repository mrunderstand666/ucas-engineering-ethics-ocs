"""Question numbering must not consume a numeric part of the stem."""
import unittest

from ocs_bank.bank_server import BUNDLED_BANK, Bank, normalize


class QuestionPrefixTests(unittest.TestCase):
    def test_both_orders_match_the_bundled_records(self):
        bank = Bank(BUNDLED_BANK)
        labels = {"single": "单选题", "multiple": "多选题",
                  "completion": "填空题", "judgement": "判断题"}
        for q in bank.questions:
            label = labels[q["type"]]
            for prefix in (f"１． 【{label}】", f"[{label}] 1、"):
                with self.subTest(id=q["id"], prefix=prefix):
                    result = bank.search(prefix + q["question"] + "（1 分）", q["type"])
                    self.assertIn(q["id"], [r["id"] for r in result["results"]])

    def test_leading_decimal_is_part_of_the_stem(self):
        stem = "3.14 是圆周率的近似值吗"
        self.assertNotEqual(normalize(stem), normalize("4.14 是圆周率的近似值吗"))
        self.assertEqual(normalize(stem), normalize("1. 【判断题】" + stem))
        self.assertEqual(normalize(stem), normalize("【判断题】1、" + stem))
        self.assertEqual(normalize("３．１４"), "314")

    def test_only_one_number_is_removed_and_score_must_be_trailing(self):
        self.assertEqual(normalize("1. 2. 示例（ 1.5 分 ）"), "2示例")
        self.assertEqual(normalize("1.示例（1 分）正文"), "示例1分正文")
