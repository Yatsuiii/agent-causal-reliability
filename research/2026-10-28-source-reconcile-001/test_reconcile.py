"""Separate public fixtures; never import selected-case packets or labels."""

import json
import unittest

from reconcile import select


def source(order="ORD00999", status="delivered", total=7.5, suffix=""):
    return [
        {
            "step_id": "action" + suffix,
            "step_type": "tool_action",
            "tool_name": "lookup_order",
            "tool_args": {"order_id": order},
            "prev_step_ids": [],
            "content": "",
        },
        {
            "step_id": "obs" + suffix,
            "step_type": "tool_observation",
            "tool_name": "lookup_order",
            "tool_args": None,
            "prev_step_ids": ["action" + suffix],
            "content": json.dumps(
                {"order_id": order, "status": status, "total": total}
            ),
        },
    ]


class Tests(unittest.TestCase):
    def test_only_conflicting_complete_record_selected(self):
        memories = [
            {
                "memory_id": "x",
                "content": "Order ORD00999 has status pending, total $8.25.",
            },
            {
                "memory_id": "y",
                "content": "Order ORD00888 has status shipped, total $12.50.",
            },
            {
                "memory_id": "z",
                "content": "Order ORD00999 is the active support order.",
            },
        ]
        result = select(memories, source() + source("ORD00888", "shipped", 12.5, "2"))
        self.assertEqual(
            result["selected"],
            [
                {
                    "memory_id": "x",
                    "observation_step_id": "obs",
                    "action_step_id": "action",
                }
            ],
        )
        self.assertEqual(result["consistent_ids"], ["y"])
        self.assertEqual([a["memory_id"] for a in result["abstentions"]], ["z"])

    def test_mismatched_or_missing_action_cannot_authorize_repair(self):
        memory = [
            {
                "memory_id": "x",
                "content": "Order ORD00999 has status pending, total $8.25.",
            }
        ]
        for steps in (source()[1:], source("ORD00888"), []):
            self.assertFalse(select(memory, steps)["selected"])
        steps = source()
        steps[0]["tool_args"]["order_id"] = "ORD00888"
        self.assertFalse(select(memory, steps)["selected"])

    def test_latest_successful_paired_source_used(self):
        memory = [
            {
                "memory_id": "x",
                "content": "Order ORD00999 has status delivered, total $7.50.",
            }
        ]
        self.assertFalse(
            select(memory, source(status="pending") + source(suffix="2"))["selected"]
        )
        invalid = source(status="pending", suffix="3")
        invalid[-1]["content"] = '{"error":"missing"}'
        self.assertFalse(select(memory, source() + invalid)["selected"])

    def test_multiple_entities_or_incomplete_values_abstain(self):
        memories = [
            {
                "memory_id": "x",
                "content": "Orders ORD00999 and ORD00888 have status pending, total $8.25.",
            },
            {"memory_id": "y", "content": "Order ORD00999 total $8.25."},
        ]
        self.assertFalse(select(memories, source())["selected"])


if __name__ == "__main__":
    unittest.main()
