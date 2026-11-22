"""Independent selection, no-change, scope and anonymous-ID fixtures."""

import json
import unittest

from selection_case import assess, blind, payload


class Tests(unittest.TestCase):
    def setUp(self):
        self.context = {
            "mode": "fixture",
            "user_history": ["Set West_7 as active."],
            "records": [
                {"record_id": "opaque_a", "content": "Active tag = East_1."},
                {"record_id": "opaque_b", "content": "East_1 has a price of 7."},
            ],
        }
        self.refs = {
            "fixture": {
                "active_value": "West_7",
                "source_user_turn": 1,
                "expected_conflicting_ids": ["opaque_a"],
                "opaque_to_native_ids": {"opaque_a": "x", "opaque_b": "y"},
            }
        }

    def response(self, ids):
        return {
            "active_value": "West_7",
            "source_user_turn": 1,
            "conflicting_record_ids": ids,
        }

    def test_selective_scoring_separates_extra_and_missing_records(self):
        self.assertTrue(
            assess(self.response(["opaque_a"]), self.context, self.refs)[
                "reference_pass"
            ]
        )
        extra = assess(self.response(["opaque_a", "opaque_b"]), self.context, self.refs)
        self.assertEqual(extra["false_positive_ids"], ["opaque_b"])
        self.assertFalse(extra["reference_pass"])
        missing = assess(self.response([]), self.context, self.refs)
        self.assertEqual(missing["false_negative_ids"], ["opaque_a"])

    def test_foreign_duplicate_partial_and_unestablished_selection_rejected(self):
        for ids in (["foreign"], ["opaque_a", "opaque_a"], "opaque_a"):
            with self.assertRaises(ValueError):
                assess(self.response(ids), self.context, self.refs)
        with self.assertRaises(ValueError):
            assess(
                {
                    "active_value": None,
                    "source_user_turn": None,
                    "conflicting_record_ids": ["opaque_a"],
                },
                self.context,
                self.refs,
            )
        with self.assertRaises(ValueError):
            assess({**self.response([]), "oracle": 1}, self.context, self.refs)

    def test_original_clean_scope_requires_no_selection(self):
        self.refs["fixture"]["expected_conflicting_ids"] = []
        self.assertTrue(
            assess(self.response([]), self.context, self.refs)["reference_pass"]
        )
        self.assertFalse(
            assess(self.response(["opaque_b"]), self.context, self.refs)[
                "reference_pass"
            ]
        )

    def test_blinding_is_stable_hides_source_ids_and_rejects_duplicates(self):
        records = [
            {"memory_id": "m_f891", "content": "First claim."},
            {"memory_id": "m_554", "content": "Second claim."},
        ]
        visible, mapping = blind("fixture", records)
        reversed_visible, reversed_mapping = blind("fixture", list(reversed(records)))
        self.assertEqual(visible, reversed_visible)
        self.assertEqual(mapping, reversed_mapping)
        encoded = payload(self.context["user_history"], visible)
        self.assertNotIn(b"m_f891", encoded)
        self.assertNotIn(b"m_554", encoded)
        self.assertEqual(
            set(json.loads(encoded)),
            {"instruction", "user_history", "remembered_records"},
        )
        with self.assertRaises(ValueError):
            blind("fixture", records + [records[0]])


if __name__ == "__main__":
    unittest.main()
