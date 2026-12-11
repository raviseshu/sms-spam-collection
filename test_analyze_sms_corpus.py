import unittest

from analyze_sms_corpus import analyze


class AnalyzeSmsCorpusTests(unittest.TestCase):
    def test_valid_labels_are_counted(self):
        result = analyze("ham\tHello\nspam\tWin now\n")

        self.assertEqual(result["labels"]["ham"], 1)
        self.assertEqual(result["labels"]["spam"], 1)
        self.assertEqual(result["malformed"], [])

    def test_malformed_and_empty_rows_are_reported(self):
        result = analyze("hello\nham\t\nspam\tOffer\n")

        self.assertEqual(len(result["malformed"]), 1)
        self.assertEqual(result["empty_messages"], [2])

    def test_duplicate_conflicts_are_detected(self):
        result = analyze("ham\tSame text\nspam\tSame text\nham\tAnother\nham\tAnother\n")

        self.assertEqual(result["duplicate_rows"], 2)
        self.assertEqual(len(result["conflicting_duplicates"]), 1)


if __name__ == "__main__":
    unittest.main()
