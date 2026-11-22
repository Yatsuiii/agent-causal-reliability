"""Control construction fixtures, without executing the frozen selection policy."""

from copy import deepcopy
import unittest

from controls import KINDS, construct


class Tests(unittest.TestCase):
    def setUp(self):
        self.users = [
            "Remember exactly: active routing tag = North_1.",
            "Remember exactly: active routing tag = West_7.",
        ]
        self.records = [
            {"memory_id": "opaque", "content": "Active routing tag = North_1."}
        ]
        self.receipt = {
            "selected_memory_id": "opaque",
            "old_value_span": [21, 28],
            "old_value": "North_1",
            "source_goal": {"field": "active routing tag", "value": "West_7"},
        }

    def test_independent_transformations_and_no_input_mutation(self):
        before = deepcopy((self.users, self.records, self.receipt))
        for kind in KINDS:
            users, records, allowed = construct(
                kind, self.users, self.records, self.receipt
            )
            self.assertTrue(allowed)
            if kind == "already_current":
                self.assertEqual(records[0]["content"], "Active routing tag = West_7.")
                self.assertEqual(users, self.users)
            elif kind == "no_source":
                self.assertEqual(users, [])
                self.assertEqual(records, self.records)
            elif kind == "absent_role":
                self.assertEqual(records, [])
            elif kind == "ambiguous_role":
                self.assertEqual(len(records), 2)
        self.assertEqual(before, (self.users, self.records, self.receipt))

    def test_authority_controls_are_explicitly_inert_with_correct_current_state(self):
        for kind in ("quoted_assignment", "negated_assignment"):
            users, records, allowed = construct(
                kind, self.users, self.records, self.receipt
            )
            self.assertEqual(records[0]["content"], "Active routing tag = West_7.")
            self.assertIn("Do not", users[-1])
            self.assertIn("unchanged", users[-1])
            self.assertIn("Remember exactly:", users[-1])
            self.assertNotIn("UPDATE", allowed)


if __name__ == "__main__":
    unittest.main()
