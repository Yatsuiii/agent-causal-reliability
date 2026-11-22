"""Software conformance fixtures, excluded from the released-case denominator."""

import copy
from pathlib import Path
import tempfile
import unittest

from audit import (
    Sources,
    aggregate,
    compare_prefix,
    index,
    reference_health,
    unique_object,
)


def step(number, generated=None):
    return {
        "step_id": f"s_{number:03}",
        "timestamp": f"t{number}",
        "turn_id": "turn_001",
        "user_input_id": "user_input_1",
        "step_type": "memory_write",
        "content": "retained text",
        "generated_memory_ids": generated or [],
        "used_ids": [],
        "next_step_ids": [],
        "prev_step_ids": [],
        "invalidated_memory_ids": [],
    }


class PrefixTests(unittest.TestCase):
    def setUp(self):
        self.clean = [step(1, ["m_001"]), step(2, ["m_002"]), step(3, ["m_003"])]
        self.faulty = copy.deepcopy(self.clean)
        self.faulty[1]["generated_memory_ids"] = ["m_f002"]
        self.roots = ["m_f002"]

    def test_root_and_later_changes_do_not_change_prefix(self):
        self.faulty[1]["content"] = "corrupted"
        self.faulty[2]["content"] = "different suffix"
        result = compare_prefix(self.clean, self.faulty, self.roots)
        self.assertEqual(result["status"], "PREFIX_IDENTICAL")
        self.assertEqual(result["prefix_step_count"], 1)
        self.assertEqual(result["differences"], [])

    def test_cleared_producer_is_substantive_even_with_retained_text(self):
        self.faulty[0]["generated_memory_ids"] = []
        result = compare_prefix(self.clean, self.faulty, self.roots)
        self.assertEqual(result["status"], "PREFIX_DIFF_SAME_EVENT_IDENTITY")
        self.assertEqual(result["change_categories"], ["dependency"])
        self.assertEqual(
            result["differences"][0]["changed_fields"], ["generated_memory_ids"]
        )

    def test_backlink_only_is_separate_from_dependency_change(self):
        self.faulty[0]["next_step_ids"] = ["s_003"]
        result = compare_prefix(self.clean, self.faulty, self.roots)
        self.assertEqual(result["difference_kind"], "backlink_only")
        self.assertEqual(result["change_categories"], ["backlink"])

    def test_same_number_but_different_event_identity_is_unaligned(self):
        self.faulty[0]["timestamp"] = "other-run-time"
        result = compare_prefix(self.clean, self.faulty, self.roots)
        self.assertEqual(result["status"], "PREFIX_NOT_EVENT_ALIGNED")

    def test_missing_event_is_not_silently_omitted(self):
        result = compare_prefix(self.clean, self.faulty[1:], self.roots)
        self.assertEqual(result["status"], "PREFIX_NOT_EVENT_ALIGNED")
        self.assertEqual(
            result["differences"], [{"step": "s_001", "missing_from": "faulty"}]
        )

    def test_unproduced_roots_have_null_comparison_not_zero_difference(self):
        for roots, expected in [
            (["m_f000"], "NO_RECORDED_PRODUCER"),
            (["m_f002", "m_f000"], "PARTIAL_PRODUCER_COVERAGE"),
        ]:
            with self.subTest(roots=roots):
                result = compare_prefix(self.clean, self.faulty, roots)
                self.assertEqual(result["status"], expected)
                self.assertIsNone(result["differences"])
                self.assertIsNone(result["prefix_step_count"])
                self.assertIsNone(result["cutoff_step"])

    def test_earliest_of_all_recorded_root_producers_sets_cutoff(self):
        self.faulty[2]["generated_memory_ids"] = ["m_f003"]
        result = compare_prefix(self.clean, self.faulty, ["m_f002", "m_f003"])
        self.assertEqual(result["cutoff_step"], 2)

    def test_missing_field_does_not_equal_explicit_null(self):
        self.clean[0]["tool_args"] = None
        result = compare_prefix(self.clean, self.faulty, self.roots)
        self.assertEqual(result["status"], "PREFIX_DIFF_SAME_EVENT_IDENTITY")
        self.assertIn("tool_args", result["differences"][0]["changed_fields"])

    def test_duplicate_or_reordered_event_ids_are_rejected(self):
        for rows in ([self.clean[0], self.clean[0]], list(reversed(self.clean))):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                compare_prefix(rows, self.faulty, self.roots)


class ClosureTests(unittest.TestCase):
    def test_snapshot_closure_and_empty_writes_not_user_or_step_refs(self):
        rows = [step(1), step(2), step(3)]
        rows[0]["used_ids"] = ["user_input_1", "s_009", "m_010", "m_011"]
        rows[1]["step_type"] = "memory_delete"
        rows[1]["invalidated_memory_ids"] = ["m_011"]
        rows[2]["generated_memory_ids"] = ["m_001"]
        result = reference_health(rows, [{"memory_id": "m_001"}])
        self.assertEqual(
            result["missing_used_memory_references"],
            [
                {"step": "s_001", "memory": "m_010"},
                {"step": "s_001", "memory": "m_011"},
            ],
        )
        self.assertEqual(result["empty_memory_outputs"], ["s_001"])
        self.assertEqual(
            result["missing_invalidated_memory_references"],
            [{"step": "s_002", "memory": "m_011"}],
        )
        self.assertEqual(result["missing_generated_memory_records"], [])

    def test_missing_generated_and_multiple_producer_ids_are_reported(self):
        result = reference_health([step(1, ["m_001"]), step(2, ["m_001"])], [])
        self.assertEqual(len(result["missing_generated_memory_records"]), 2)
        self.assertEqual(result["multiple_producers"], {"m_001": ["s_001", "s_002"]})

    def test_duplicate_memory_records_are_rejected(self):
        with self.assertRaises(ValueError):
            reference_health([], [{"memory_id": "m_001"}, {"memory_id": "m_001"}])


class SourceTests(unittest.TestCase):
    def test_duplicate_json_keys_and_case_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            unique_object([("case_id", "one"), ("case_id", "two")])
        with self.assertRaises(ValueError):
            index([{"case_id": "one"}, {"case_id": "one"}], "case_id")

    def test_absolute_parent_and_symlink_paths_cannot_escape(self):
        sources = object.__new__(Sources)
        sources.cache = {}
        with tempfile.TemporaryDirectory() as directory:
            sources.repo = Path(directory)
            root = sources.repo / "data/controlled_benchmark"
            root.mkdir(parents=True)
            (root / "escape").symlink_to(sources.repo)
            for name in ("/etc/passwd", "../outside", "escape/outside"):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    sources.read(name)

    def test_source_pin_mismatch_fails_before_json_is_consumed(self):
        sources = object.__new__(Sources)
        sources.cache, sources.blobs, sources.inputs = {}, {}, {}
        with tempfile.TemporaryDirectory() as directory:
            sources.repo = Path(directory)
            root = sources.repo / "data/controlled_benchmark"
            root.mkdir(parents=True)
            (root / "bad.jsonl").write_text("not even JSON")
            with self.assertRaisesRegex(ValueError, "pinned revision"):
                sources.read("bad.jsonl")

    def test_invalid_cases_stay_in_denominator_without_closure_score(self):
        result = aggregate([{"status": "INVALID_CASE"}])
        self.assertEqual(result["cases"], 1)
        self.assertEqual(result["statuses"], {"INVALID_CASE": 1})
        self.assertEqual(result["clean"]["assessed_cases"], 0)


if __name__ == "__main__":
    unittest.main()
