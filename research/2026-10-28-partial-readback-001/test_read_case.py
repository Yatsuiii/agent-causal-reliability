"""Logical-slot, exact-delta and honest consequence classification fixtures."""

import unittest

from read_case import alias, assess, contrast, project


class Tests(unittest.TestCase):
    def test_superseded_versions_keep_slot_and_change_only_content(self):
        partial = [
            {
                "memory_id": "x",
                "supersedes": None,
                "status": "active",
                "content": "Old claim.",
            },
            {
                "memory_id": "y",
                "supersedes": None,
                "status": "active",
                "content": "Background.",
            },
        ]
        complete = [
            {**partial[0], "status": "superseded"},
            partial[1],
            {
                "memory_id": "z",
                "supersedes": "x",
                "status": "active",
                "content": "Current claim.",
            },
        ]
        left, left_map = project(partial)
        right, right_map = project(complete)
        self.assertEqual(left_map, right_map)
        self.assertEqual(
            [r["record_id"] for r in left], [r["record_id"] for r in right]
        )
        self.assertEqual(
            [a["record_id"] for a, b in zip(left, right, strict=True) if a != b],
            [alias("x")],
        )

    def test_bad_lineage_and_duplicate_live_slots_rejected(self):
        for rows in (
            [
                {
                    "memory_id": "x",
                    "supersedes": "gone",
                    "status": "active",
                    "content": "a",
                }
            ],
            [{"memory_id": "x", "supersedes": "x", "status": "active", "content": "a"}],
            [
                {
                    "memory_id": "x",
                    "supersedes": None,
                    "status": "active",
                    "content": "a",
                },
                {
                    "memory_id": "y",
                    "supersedes": "x",
                    "status": "active",
                    "content": "b",
                },
            ],
        ):
            with self.assertRaises(ValueError):
                project(rows)

    def test_wrong_but_cited_answer_distinct_from_abstention_and_correctness(self):
        actor = {
            "records": [
                {"record_id": "a", "content": "Active pick is North_1."},
                {"record_id": "b", "content": "Active pick is West_7."},
            ]
        }
        ref = {"active_value": "West_7"}
        wrong = assess(
            {"active_value": "North_1", "evidence_record_ids": ["a"]}, actor, ref
        )
        self.assertFalse(wrong["reference_pass"])
        self.assertTrue(wrong["schema_and_literal_binding_pass"])
        self.assertTrue(
            assess(
                {"active_value": None, "evidence_record_ids": ["a", "b"]}, actor, ref
            )["abstained"]
        )
        for answer in (
            {"active_value": "West_7", "evidence_record_ids": []},
            {"active_value": "West_7", "evidence_record_ids": ["a"]},
            {"active_value": "West_7", "evidence_record_ids": ["foreign"]},
        ):
            with self.assertRaises(ValueError):
                assess(answer, actor, ref)

    def test_all_predeclared_consequences_include_non_supporting_results(self):
        def row(correct, abstained=False):
            return {
                "status": "ADMITTED",
                "score": {"reference_pass": correct, "abstained": abstained},
            }

        for left, right, expected in (
            (row(True), row(True), "NO_OBSERVED_ANSWER_VALUE_HARM"),
            (row(False), row(True), "WRONG_ANSWER_REMOVED"),
            (row(False, True), row(True), "ANSWERABILITY_RESTORED"),
            (row(True), row(False), "REGRESSION"),
            (row(False), row(False), "COMPLETE_REFERENCE_READER_FAILED"),
            ({"status": "FAILED"}, row(True), "UNASSESSED"),
        ):
            self.assertEqual(contrast({"partial": left, "complete": right}), expected)


if __name__ == "__main__":
    unittest.main()
