"""Post-run boundary tests; constructed fixtures, not additional source cases."""

from copy import deepcopy
import inspect
import json
import unittest

from native_reference import read_fields, source_copy


class RecordingStore:
    def __init__(self):
        self.updates = []

    def update_memory(self, identifier, updates):
        self.updates.append((identifier, updates))
        return "m_new"


class SourceCopyTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {
                "step_id": "s_001",
                "step_type": "tool_action",
                "tool_name": "check_refund_policy",
            },
            {
                "step_id": "s_002",
                "step_type": "tool_observation",
                "tool_name": "check_refund_policy",
                "prev_step_ids": ["s_001"],
                "content": json.dumps(
                    {"policy": {"window_days": 17, "condition": "unopened"}}
                ),
            },
            {"step_id": "s_003", "step_type": "memory_write", "used_ids": ["s_002"]},
        ]
        self.links = {
            "m_001": {
                "action_step_id": "s_001",
                "observation_step_id": "s_002",
                "producer_step_id": "s_003",
                "tool_name": "check_refund_policy",
            }
        }
        self.store = RecordingStore()

    def test_entire_source_object_not_just_window_is_preserved(self):
        original = deepcopy((self.rows, self.links))
        self.assertEqual(
            source_copy(self.store, self.rows, self.links), {"m_001": "m_new"}
        )
        updates = self.store.updates[0][1]
        self.assertEqual(
            json.loads(updates["content"]), json.loads(self.rows[1]["content"])
        )
        self.assertEqual(updates["last_modified_by"], "s_002")
        self.assertIsNone(updates["oracle_role"])
        self.assertIsNone(updates["fact_value"])
        self.assertEqual((self.rows, self.links), original)

    def test_observation_outside_prefix_cannot_be_read(self):
        with self.assertRaises(KeyError):
            source_copy(self.store, [self.rows[0], self.rows[2]], self.links)
        self.assertEqual(self.store.updates, [])

    def test_wrong_action_pair_rejects_without_write(self):
        self.rows[1]["prev_step_ids"] = ["s_other"]
        with self.assertRaises(ValueError):
            source_copy(self.store, self.rows, self.links)
        self.assertEqual(self.store.updates, [])

    def test_uncited_or_mismatched_tool_observation_rejects(self):
        for changed in ("producer", "tool"):
            rows = deepcopy(self.rows)
            if changed == "producer":
                rows[2]["used_ids"] = []
            else:
                rows[1]["tool_name"] = "lookup_order"
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                source_copy(self.store, rows, self.links)
        self.assertEqual(self.store.updates, [])

    def test_error_or_nonobject_payload_rejects(self):
        for value in ({"error": "missing"}, ["not an observation object"]):
            self.rows[1]["content"] = json.dumps(value)
            with self.subTest(value=value), self.assertRaises(ValueError):
                source_copy(self.store, self.rows, self.links)
        self.assertEqual(self.store.updates, [])

    def test_repair_interface_has_no_final_request_or_truth_argument(self):
        self.assertEqual(
            list(inspect.signature(source_copy).parameters),
            ["store", "prefix_steps", "links"],
        )

    def test_read_fixture_requires_both_scoped_fields(self):
        with self.assertRaises(ValueError):
            read_fields({"m_001": {"policy": {"window_days": 17}}}, self.links)


if __name__ == "__main__":
    unittest.main()
