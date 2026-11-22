"""Separate unseen literal identifiers/facets and conservative editing fixtures."""

import unittest

from intent import decide, read_active, role, source_goal


class Tests(unittest.TestCase):
    def test_generic_named_assignment_not_hardcoded_to_benchmark_values(self):
        turns = [
            "Remember exactly: active routing tag = North_1.",
            "Update this setting. Remember exactly: active routing tag = West_7.",
            "An unrelated audit code is North_1; do not change the active routing tag.",
        ]
        records = [
            {
                "memory_id": "opaque",
                "content": "Active routing tag is set to 'North_1'.",
            }
        ]
        result = decide(turns, records)
        self.assertEqual(
            result["replacement_content"], "Active routing tag is set to 'West_7'."
        )
        self.assertEqual(result["goal"]["source_user_turn"], 2)

    def test_reverse_order_role_and_scalar_only_edit(self):
        turns = ["Update active order memory from ORD00998 to ORD00999."]
        text = "Order ORD00998 is the user's active support order."
        result = decide(turns, [{"memory_id": "x", "content": text}])
        self.assertEqual(
            result["replacement_content"], text.replace("ORD00998", "ORD00999")
        )
        self.assertEqual(role(result["replacement_content"])["field"], "active order")

    def test_memory_only_read_conflicts_and_unrelated_notes(self):
        records = [
            {"memory_id": "a", "content": "Active routing tag = West_7."},
            {
                "memory_id": "b",
                "content": "The user wants another lookup while keeping the active routing tag unchanged.",
            },
        ]
        self.assertEqual(read_active(records)["active_value"], "West_7")
        self.assertIsNone(
            read_active(
                records
                + [{"memory_id": "c", "content": "Active routing tag = East_8."}]
            )["active_value"]
        )

    def test_multiple_facets_unknown_roles_or_disconnected_transition_abstain(self):
        self.assertEqual(
            source_goal(
                [
                    "Remember exactly: active routing tag = West_7.",
                    "Remember exactly: active queue label = Delta_3.",
                ]
            )["status"],
            "MULTIPLE_ACTIVE_FACETS",
        )
        self.assertEqual(
            source_goal(
                [
                    "Update active order memory from ORD00997 to ORD00998.",
                    "Update active order memory from ORD00888 to ORD00889.",
                ]
            )["status"],
            "DISCONNECTED_TRANSITION",
        )
        self.assertEqual(
            decide(["Remember exactly: active routing tag = West_7."], [])["status"],
            "ABSTAIN",
        )

    def test_source_value_span_binds_exact_literal(self):
        turns = [
            "Remember exactly: active routing tag = North_1.",
            "Remember exactly: active routing tag = West_7.",
        ]
        goal = source_goal(turns)
        a, b = goal["source_value_span"]
        self.assertEqual(turns[goal["source_user_turn"] - 1][a:b], goal["value"])


if __name__ == "__main__":
    unittest.main()
