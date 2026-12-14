"""Regression checks for synthetic data and the 24-hour cut-off."""
import json
import unittest
from collections import Counter
from xml.etree import ElementTree

from demo import ROOT, analyse, render


class FollowUpTests(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads((ROOT / "sample.json").read_text(encoding="utf-8"))

    def test_counts_and_order(self):
        rows = analyse(self.sample)
        self.assertEqual(len(rows), 13)
        self.assertEqual(Counter(row["bucket"] for row in rows),
                         {"hiring": 3, "review": 1, "on_time": 3,
                          "late": 1, "waiting": 2, "due": 3})
        self.assertEqual([r["id"] for r in rows if r["bucket"] == "due"],
                         ["Q02", "Q05", "Q07"])

    def test_reply_at_deadline_and_open_at_deadline(self):
        bucket = {r["id"]: r["bucket"] for r in analyse(self.sample)}
        self.assertEqual(bucket["Q06"], "on_time")
        self.assertEqual(bucket["Q07"], "due")

    def test_replayed_batch_is_idempotent(self):
        original = analyse(self.sample)
        self.sample["events"] *= 2
        self.assertEqual(original, analyse(self.sample))

    def test_future_reply_is_not_visible_in_snapshot(self):
        self.sample["events"][0]["first_reply"] = "2026-11-06T00:00:00Z"
        self.assertEqual(analyse(self.sample)[0]["bucket"], "due")

    def test_bad_timestamps_are_rejected(self):
        self.sample["events"][0]["first_reply"] = "2020-01-01T00:00:00Z"
        with self.assertRaises(ValueError):
            analyse(self.sample)

    def test_empty_queue_can_be_rendered(self):
        self.sample["events"] = []
        svg = render(analyse(self.sample), self.sample["as_of"])
        ElementTree.fromstring(svg)
        self.assertIn("No overdue quotes", svg)


if __name__ == "__main__":
    unittest.main()
