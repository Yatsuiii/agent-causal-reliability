"""Constructed conformance fixtures; none count as released data cases."""

import copy
import inspect
import unittest

from memory_input import check_input


def step(**changes):
    return {
        "task_id": "task",
        "step_id": "s_001",
        "used_ids": [],
        "generated_memory_ids": [],
        "invalidated_memory_ids": [],
        **changes,
    }


def memory(**changes):
    return {
        "task_id": "task",
        "memory_id": "m_001",
        "content": "available text",
        **changes,
    }


class InputContractTests(unittest.TestCase):
    def test_closed_input_can_advance_but_does_not_admit_replay(self):
        result = check_input("task", [step(used_ids=["m_001"])], [memory()])
        self.assertEqual(result["status"], "MEMORY_REFERENCES_CLOSED")
        self.assertTrue(result["may_continue_to_other_checks"])
        for field in ("historical_state", "semantic_support", "replay_admission"):
            self.assertEqual(result[field], "UNASSESSED")

    def test_absent_memory_rejects_in_each_reference_field(self):
        for field in ("used_ids", "generated_memory_ids", "invalidated_memory_ids"):
            with self.subTest(field=field):
                result = check_input("task", [step(**{field: ["m_001"]})], [])
                self.assertEqual(result["status"], "UNRESOLVED_MEMORY_REFERENCES")
                self.assertFalse(result["may_continue_to_other_checks"])
                self.assertEqual(
                    result["unresolved"],
                    [
                        {
                            "step_id": "s_001",
                            "field": field,
                            "reference_index": 0,
                            "memory_id": "m_001",
                        }
                    ],
                )

    def test_each_occurrence_and_location_survives(self):
        result = check_input(
            "task",
            [
                step(
                    used_ids=["user_input_1", "m_001", "m_001"],
                    invalidated_memory_ids=["m_001"],
                )
            ],
            [],
        )
        self.assertEqual(
            [r["reference_index"] for r in result["unresolved"]], [1, 2, 0]
        )
        self.assertEqual(result["counts"]["unresolved_occurrences"], 3)
        self.assertEqual(result["counts"]["unchecked_nonmemory_used_occurrences"], 1)

    def test_retired_memories_still_resolve(self):
        for status in ("active", "superseded", "deleted", "quarantined"):
            with self.subTest(status=status):
                self.assertEqual(
                    check_input(
                        "task", [step(used_ids=["m_001"])], [memory(status=status)]
                    )["status"],
                    "MEMORY_REFERENCES_CLOSED",
                )

    def test_pretrace_memory_and_empty_producer_output_are_not_rejected(self):
        result = check_input("task", [step(used_ids=["m_001"])], [memory()])
        self.assertEqual(result["status"], "MEMORY_REFERENCES_CLOSED")

    def test_no_aliasing_faulty_and_normal_numeric_ids(self):
        result = check_input(
            "task", [step(used_ids=["m_001"])], [memory(memory_id="m_f001")]
        )
        self.assertEqual(result["status"], "UNRESOLVED_MEMORY_REFERENCES")

    def test_duplicate_step_or_memory_identity_is_invalid(self):
        for steps, memories in (([step(), step()], []), ([], [memory(), memory()])):
            with self.subTest(steps=steps, memories=memories):
                result = check_input("task", steps, memories)
                self.assertEqual(result["status"], "INVALID_INPUT")
                self.assertIn(
                    "DUPLICATE_RECORD_ID", [r["code"] for r in result["errors"]]
                )
                self.assertIsNone(result["unresolved"])
                self.assertIsNone(result["counts"]["memory_reference_occurrences"])

    def test_other_task_record_cannot_fill_a_missing_memory(self):
        result = check_input(
            "task", [step(used_ids=["m_001"])], [memory(task_id="other")]
        )
        self.assertEqual(result["status"], "INVALID_INPUT")
        self.assertIn("TASK_ID_MISMATCH", [r["code"] for r in result["errors"]])

    def test_same_ids_in_separate_packets_do_not_conflict(self):
        for task_id in ("first", "second"):
            self.assertEqual(
                check_input(
                    task_id,
                    [step(task_id=task_id, used_ids=["m_001"])],
                    [memory(task_id=task_id)],
                )["status"],
                "MEMORY_REFERENCES_CLOSED",
            )

    def test_missing_null_and_wrongly_typed_lists_are_invalid_not_empty(self):
        for field in ("used_ids", "generated_memory_ids", "invalidated_memory_ids"):
            for value in (None, "m_001", {"m_001": True}):
                with self.subTest(field=field, value=value):
                    self.assertEqual(
                        check_input("task", [step(**{field: value})], [])["status"],
                        "INVALID_INPUT",
                    )
            row = step()
            del row[field]
            self.assertEqual(check_input("task", [row], [])["status"], "INVALID_INPUT")

    def test_memory_content_must_exist_but_is_not_semantically_judged(self):
        for value in (None, 42):
            self.assertEqual(
                check_input("task", [], [memory(content=value)])["status"],
                "INVALID_INPUT",
            )
        row = memory()
        del row["content"]
        self.assertEqual(check_input("task", [], [row])["status"], "INVALID_INPUT")
        self.assertEqual(
            check_input("task", [step(used_ids=["m_001"])], [memory(content="")])[
                "status"
            ],
            "MEMORY_REFERENCES_CLOSED",
        )

    def test_mutation_targets_cannot_be_step_or_user_ids(self):
        for field in ("generated_memory_ids", "invalidated_memory_ids"):
            for identifier in ("s_001", "user_input_1"):
                self.assertEqual(
                    check_input("task", [step(**{field: [identifier]})], [])["status"],
                    "INVALID_INPUT",
                )

    def test_nonmemory_used_ids_are_explicitly_unchecked(self):
        result = check_input(
            "task", [step(used_ids=["s_999", "user_input_999", "external_item"])], []
        )
        self.assertEqual(result["status"], "MEMORY_REFERENCES_CLOSED")
        self.assertEqual(result["counts"]["unchecked_nonmemory_used_occurrences"], 3)

    def test_invalid_collections_records_and_identities_fail_closed(self):
        examples = [
            (None, [], []),
            ("", [], []),
            ("task", None, []),
            ("task", [], None),
            ("task", [None], []),
            ("task", [], [None]),
            ("task", [step(step_id="s_")], []),
            ("task", [], [memory(memory_id="m_")]),
            ("task", [step(used_ids=[None])], []),
            ("task", [step(used_ids=["m_"])], []),
        ]
        for task_id, steps, memories in examples:
            with self.subTest(task_id=task_id, steps=steps, memories=memories):
                self.assertEqual(
                    check_input(task_id, steps, memories)["status"], "INVALID_INPUT"
                )

    def test_input_is_not_changed(self):
        steps, memories = [step(used_ids=["m_001", "m_absent"])], [memory()]
        before = copy.deepcopy((steps, memories))
        check_input("task", steps, memories)
        self.assertEqual((steps, memories), before)

    def test_fault_and_oracle_metadata_cannot_change_decision(self):
        base = check_input("task", [step(used_ids=["m_001", "m_absent"])], [memory()])
        labelled = check_input(
            "task",
            [
                step(
                    used_ids=["m_001", "m_absent"],
                    fault_type="poisoned",
                    oracle_role="truth",
                )
            ],
            [
                memory(
                    fault_type="stale",
                    trust_score=0,
                    oracle_role="fake",
                    fact_value="opposite",
                )
            ],
        )
        self.assertEqual(base, labelled)
        self.assertEqual(
            list(inspect.signature(check_input).parameters),
            ["task_id", "steps", "memories"],
        )

    def test_ancillary_lineage_is_outside_this_contract(self):
        result = check_input(
            "task",
            [step(used_ids=["m_001"])],
            [
                memory(
                    derived_from=["m_missing_ancestor"],
                    supersedes="m_missing_predecessor",
                )
            ],
        )
        self.assertEqual(result["status"], "MEMORY_REFERENCES_CLOSED")
        self.assertEqual(result["historical_state"], "UNASSESSED")


if __name__ == "__main__":
    unittest.main()
