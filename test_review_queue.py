import math
import unittest
from fractions import Fraction
from unittest.mock import patch

from rapidfuzz import fuzz
from review_queue import Candidate, QueueError, Record, review_queue


class QueueTests(unittest.TestCase):
    def test_example_normalization_and_ties(self):
        left = [Record("L2", "beta"), Record("L1", " ALPHA ")]
        right = [Record("R2", "gamma"), Record("R1", "alpha")]
        self.assertEqual(review_queue(left, right), [Candidate("L1", "R1", 100)])
        right.insert(0, Record("R3", "alpha"))
        self.assertEqual(review_queue(left, right), [
            Candidate("L1", "R1", 100), Candidate("L1", "R3", 100)])
        self.assertEqual(left[1].name, " ALPHA ")

    def test_empty(self):
        self.assertEqual(review_queue([], []), [])
        self.assertEqual(review_queue([Record("A", "a")], []), [])
        self.assertEqual(review_queue([], [Record("A", "a")]), [])

    def test_real_score_threshold_and_sort(self):
        left = [Record("Z", "abcdefghijkl"), Record("A", "abcdefghijkl")]
        right = [Record("R0", "abcdefghijk"), Record("R1", "abcdefghijkl")]
        raw = fuzz.ratio("abcdefghijkl", "abcdefghijk")
        self.assertNotEqual(raw, round(raw, 2))
        rows = review_queue(left, right, raw)
        self.assertEqual([(r.left_id, r.right_id) for r in rows],
                         [("A", "R1"), ("Z", "R1"), ("A", "R0"), ("Z", "R0")])
        self.assertEqual(rows[-1].score, raw)
        self.assertEqual(len(review_queue(left, right, math.nextafter(raw, 100))), 2)
        # A score displayed as 100 must still sort/filter below a true 100.
        with patch("review_queue.fuzz.ratio", side_effect=[99.9999, 100.0]):
            rows = review_queue([Record("A", "a")], [Record("A", "a"), Record("Z", "z")], 0)
        self.assertEqual([r.right_id for r in rows], ["Z", "A"])

    def test_threshold_bounds(self):
        for value in [True, False, float("nan"), float("inf"), -float("inf"), -1, 101,
                      "90", None, complex(90, 0), 10**1000]:
            with self.subTest(value=value), self.assertRaises(QueueError):
                review_queue([], [], value)
        for value in [0, 100, Fraction(90, 1)]:
            self.assertEqual(review_queue([Record("A", "a")], [Record("A", "a")], value),
                             [Candidate("A", "A", 100)])
        self.assertEqual(review_queue([Record("A", "a")], [Record("B", "b")], 0)[0].score, 0)

    def test_validation_bounds(self):
        valid = [Record("a" * 32, " " + "x" * 80 + " ")]
        self.assertEqual(len(review_queue(valid, valid)), 1)
        hundred = [Record(str(i), "a") for i in range(100)]
        self.assertEqual(len(review_queue(hundred, [Record("R", "a")])), 100)
        invalid = [
            [Record("", "a")], [Record("a" * 33, "a")], [Record("a!", "a")],
            [Record("é", "a")], [Record("a\n", "a")], [Record(1, "a")],
            [Record("a", "")], [Record("a", "   ")], [Record("a", "x" * 81)],
            [Record("a", "é")], [Record("a", "a\x7f")], [Record("a", "\ta")],
            [Record("a", "a\n")], [Record("a", None)], [None],
            [Record("A", "a"), Record("A", "b")], hundred + [Record("extra", "a")],
            None, "bad", {"id": "A", "name": "a"},
        ]
        invalid += [[Record("a", "a" + chr(i))] for i in range(32)]
        for records in invalid:
            for left, right in [(records, []), ([], records)]:
                with self.subTest(records=records), patch("review_queue.fuzz.ratio") as ratio:
                    with self.assertRaises(QueueError):
                        review_queue(left, right)
                    ratio.assert_not_called()
        with patch("review_queue.fuzz.ratio") as ratio:
            with self.assertRaises(QueueError):
                review_queue([Record("L", "a")], [Record("R", "a"), Record("R", "b")])
            ratio.assert_not_called()


if __name__ == "__main__":
    unittest.main()
