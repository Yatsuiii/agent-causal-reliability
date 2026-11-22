"""Boundary fixtures for missing evidence and literal exposure membership."""

import unittest

import exposure as e


def step(sid="s_001", used=(), kind="memory_read", generated=(), invalidated=()):
    return {
        "step_id": sid,
        "task_id": "fixture",
        "step_type": kind,
        "user_input_id": "user_input_2",
        "used_ids": list(used),
        "generated_memory_ids": list(generated),
        "invalidated_memory_ids": list(invalidated),
    }


def record(mid="root"):
    return {
        "memory_id": mid,
        "task_id": "fixture",
        "content": "fixture",
        "status": "active",
    }


def analyze(steps, memories=None, roots=None):
    return e.analyze(
        "fixture/stale/task/root",
        "fixture",
        roots or ["root"],
        steps,
        [record()] if memories is None else memories,
        "user_input_2",
    )


class ExposureTests(unittest.TestCase):
    def test_missing_and_empty_read_are_distinct(self):
        missing, _ = analyze([])
        empty, events = analyze([step()])
        self.assertEqual(missing["final_read_status"], "MISSING")
        self.assertIsNone(missing["unique_final_read"])
        self.assertEqual(empty["final_read_status"], "UNIQUE")
        self.assertEqual(events[0]["used_registry_roots"], [])

    def test_multiple_final_reads_are_not_silently_selected(self):
        row, events = analyze([step(used=["root"]), step("s_002")])
        self.assertEqual(row["final_read_status"], "MULTIPLE")
        self.assertIsNone(row["unique_final_read"])
        self.assertEqual(len(events), 2)

    def test_absent_root_is_retained_as_missing(self):
        row, events = analyze([step(used=["root"])], memories=[])
        self.assertEqual(row["missing_root_records"], ["root"])
        self.assertEqual(row["roots_ever_read"], ["root"])
        self.assertEqual(
            events[0]["views"]["PROVIDED_SNAPSHOT"]["requested_dispositions"],
            {"root": "MISSING_RECORD"},
        )

    def test_membership_requires_exact_ids(self):
        row, _ = analyze([step(used=["root_extra", "derived_from_root"])])
        self.assertEqual(row["roots_never_read"], ["root"])
        self.assertEqual(row["root_read_edges"], 0)
        with self.assertRaises(ValueError):
            analyze([step(used=["root", "root"])])

    def test_retired_root_can_disagree_with_snapshot(self):
        row, events = analyze(
            [
                step("s_001", kind="memory_write", generated=["root"]),
                step("s_002", kind="memory_delete", invalidated=["root"]),
                step("s_003", used=["root"]),
            ]
        )
        self.assertEqual(row["roots_ever_read"], ["root"])
        self.assertEqual(
            events[0]["views"]["TRACE_PREFIX"]["status"], "READ_IDS_NOT_VISIBLE"
        )
        self.assertEqual(
            events[0]["views"]["PROVIDED_SNAPSHOT"]["status"], "READ_IDS_VISIBLE"
        )
        self.assertEqual(row["historical_replay"], "UNADMITTED")


if __name__ == "__main__":
    unittest.main()
