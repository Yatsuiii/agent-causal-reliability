"""Separate public examples; side observations must not override user intent."""

import unittest

from intent import decide, goal_from_users, read_active


class Tests(unittest.TestCase):
    def test_explicit_switch_wins_over_later_side_order(self):
        turns = [
            "Update the active order memory from ORD00998 to ORD00999.",
            "Look up ORD00888 as a side reference only; do not change active order.",
        ]
        records = [
            {"memory_id": "a", "content": "User's active support order is ORD00998."},
            {
                "memory_id": "b",
                "content": "Order ORD00888 has status delivered, total $7.50.",
            },
        ]
        decision = decide(turns, records)
        self.assertEqual(decision["status"], "UPDATE")
        self.assertEqual(
            decision["replacement_content"], "User's active support order is ORD00999."
        )
        self.assertEqual(decision["author_user_turn"], 1)

    def test_no_transition_disconnected_or_ambiguous_role_abstains(self):
        self.assertEqual(
            goal_from_users(["Only look up ORD00999."])["status"],
            "NO_EXPLICIT_TRANSITION",
        )
        self.assertEqual(
            goal_from_users(
                [
                    "Update active order memory from ORD00998 to ORD00999.",
                    "Update active order memory from ORD00888 to ORD00889.",
                ]
            )["status"],
            "DISCONNECTED_TRANSITION",
        )
        self.assertEqual(
            decide(["Update active order memory from ORD00998 to ORD00999."], [])[
                "status"
            ],
            "ABSTAIN",
        )

    def test_fresh_read_uses_only_role_facts_and_abstains_on_conflict(self):
        records = [
            {"memory_id": "a", "content": "Active order is ORD00999."},
            {"memory_id": "b", "content": "Order ORD00888 has status shipped."},
        ]
        self.assertEqual(read_active(records)["active_order_id"], "ORD00999")
        self.assertIsNone(
            read_active(
                records + [{"memory_id": "c", "content": "Active order is ORD00888."}]
            )["active_order_id"]
        )

    def test_goal_span_and_latest_connected_transition(self):
        turns = [
            "Update active order memory from ORD00997 to ORD00998.",
            "Now: Update the active order memory from ORD00998 to ORD00999.",
        ]
        goal = goal_from_users(turns)["transition"]
        a, b = goal["source_span"]
        self.assertIn("ORD00999", turns[goal["user_turn"] - 1][a:b])
        self.assertEqual(goal["to_order"], "ORD00999")


if __name__ == "__main__":
    unittest.main()
