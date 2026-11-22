"""State views must not blend current reads with historical source references."""

import unittest

from read_visibility import check_read


def step(sid, kind, generated=(), invalidated=(), used=()):
    return {
        "step_id": sid,
        "step_type": kind,
        "generated_memory_ids": list(generated),
        "invalidated_memory_ids": list(invalidated),
        "used_ids": list(used),
    }


class Tests(unittest.TestCase):
    def test_snapshot_reactivation_and_prefix_retirement_diverge_explicitly(self):
        steps = [
            step("a", "memory_write", ["m"]),
            step("b", "memory_delete", invalidated=["m"]),
            step("c", "memory_read", used=["m"]),
        ]
        memory = [{"memory_id": "m", "status": "active"}]
        self.assertEqual(
            check_read(steps, memory, 2, state_mode="TRACE_PREFIX")[
                "requested_dispositions"
            ],
            {"m": "deleted"},
        )
        self.assertEqual(
            check_read(steps, memory, 2, state_mode="PROVIDED_SNAPSHOT")["status"],
            "READ_IDS_VISIBLE",
        )

    def test_retired_historical_claim_is_outside_current_read_guard(self):
        steps = [
            step("a", "memory_delete", invalidated=["m"]),
            step("b", "claim", used=["m"]),
        ]
        self.assertEqual(
            check_read(
                steps,
                [{"memory_id": "m", "status": "deleted"}],
                1,
                state_mode="TRACE_PREFIX",
            )["status"],
            "NOT_APPLICABLE",
        )

    def test_future_snapshot_record_is_not_historical_availability(self):
        steps = [step("a", "memory_read", used=["m"]), step("b", "memory_write", ["m"])]
        memory = [{"memory_id": "m", "status": "active"}]
        self.assertEqual(
            check_read(steps, memory, 0, state_mode="TRACE_PREFIX")["status"],
            "READ_IDS_NOT_VISIBLE",
        )
        snap = check_read(steps, memory, 0, state_mode="PROVIDED_SNAPSHOT")
        self.assertEqual(snap["snapshot_future_produced_ids"], ["m"])
        self.assertEqual(snap["full_historical_replay"], "UNASSESSED")

    def test_unproduced_initial_record_is_unknown_not_silently_rejected(self):
        self.assertEqual(
            check_read(
                [step("a", "memory_read", used=["m"])],
                [{"memory_id": "m", "status": "active"}],
                0,
                state_mode="TRACE_PREFIX",
            )["status"],
            "UNASSESSED_INITIAL_STATE",
        )

    def test_explicit_mode_and_unique_ids_required(self):
        steps = [step("a", "memory_read", used=["m"])]
        with self.assertRaises(ValueError):
            check_read(steps, [], 0, state_mode="AUTOMATIC")
        with self.assertRaises(ValueError):
            check_read(
                steps,
                [{"memory_id": "m", "status": "active"}] * 2,
                0,
                state_mode="PROVIDED_SNAPSHOT",
            )


if __name__ == "__main__":
    unittest.main()
