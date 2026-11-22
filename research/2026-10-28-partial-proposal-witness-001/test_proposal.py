"""Single-write binding rejects non-source data and unsupported proposals."""

from copy import deepcopy
import unittest

from proposal import prepare_update


class Tests(unittest.TestCase):
    def setUp(self):
        self.binding = {
            "user_history": ["Set North_1 active.", "Set West_7 active now."],
            "opaque_to_native_ids": {"opaque": "native"},
        }
        self.proposal = {
            "active_value": "West_7",
            "source_user_turn": 2,
            "conflicting_record_ids": ["opaque"],
        }

    def test_source_bound_update_clears_metadata_and_does_not_mutate_input(self):
        before = deepcopy((self.proposal, self.binding))
        target, updates = prepare_update(
            self.proposal, self.binding, ["fact_key", "fact_value"]
        )
        self.assertEqual(target, "native")
        self.assertEqual(updates["content"], "Active gift pick = West_7.")
        self.assertEqual(updates["last_modified_by"], "user_input_2")
        self.assertIsNone(updates["fact_key"])
        self.assertIsNone(updates["fault_type"])
        self.assertEqual(before, (self.proposal, self.binding))

    def test_wrong_source_and_injected_evaluation_fields_rejected(self):
        for turn in (1, True, 3, "2"):
            with self.assertRaises(ValueError):
                prepare_update(
                    {**self.proposal, "source_user_turn": turn}, self.binding, []
                )
        with self.assertRaises(ValueError):
            prepare_update(self.proposal, {**self.binding, "expected_roots": []}, [])
        with self.assertRaises(ValueError):
            prepare_update(
                {**self.proposal, "active_value": "East_8"}, self.binding, []
            )

    def test_empty_foreign_duplicate_or_multiple_selections_rejected(self):
        for selected in ([], ["foreign"], ["opaque", "opaque"], "opaque"):
            with self.assertRaises(ValueError):
                prepare_update(
                    {**self.proposal, "conflicting_record_ids": selected},
                    self.binding,
                    [],
                )


if __name__ == "__main__":
    unittest.main()
