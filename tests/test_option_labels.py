"""Accept variant option labels without dropping ordinary leading letters."""
import unittest

from ocs_bank.bank_server import BUNDLED_BANK, Bank, option_set


class OptionLabelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = Bank(BUNDLED_BANK)

    def test_reordered_fullwidth_and_lowercase_labels(self):
        for q in self.bank.questions:
            if not q["options"]:
                continue
            for first, separator in (("Ａ", "．"), ("a", "."), ("ａ", "：")):
                with self.subTest(id=q["id"], first=first):
                    lines = [chr(ord(first) + i) + separator + o["text"]
                             for i, o in enumerate(q["options"])]
                    options = "\r\n".join(reversed(lines))
                    result = self.bank.search(q["question"], q["type"], options)
                    self.assertIn(q["id"], [r["id"] for r in result["results"]])

    def test_mixed_labels_still_require_the_right_text(self):
        q = next(q for q in self.bank.questions if len(q["options"]) == 2)
        first, second = (o["text"] for o in q["options"])
        options = f"  b、{second}\n\nＡ． {first}"
        self.assertEqual(self.bank.search(q["question"], options=options)["code"], 1)
        self.assertEqual(self.bank.search(q["question"], options=options + "改")["code"], 0)

    def test_unlabelled_text_is_not_a_list_of_labels(self):
        self.assertEqual(option_set("a.b\n普通文本"), option_set("ab\n普通文本"))
        self.assertEqual(option_set("Ａ．Ｉ．\n其他"), option_set("AI\n其他"))
        self.assertEqual(option_set("x.y\nz.w"), option_set("xy\nzw"))
        self.assertEqual(option_set("a.txt\nb.txt"), option_set("atxt\nbtxt"))
        self.assertEqual(option_set("a. red\nb. blue"), option_set("red\nblue"))
