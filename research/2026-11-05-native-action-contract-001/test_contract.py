"""Boundary tests for proposal validation; no native store required."""

import unittest

import contract as c

OBS = {
    "affected_node_ids": ["s_002"],
    "assertions": [{"memory_id": "m_1", "value": "Qantas"}],
    "steps": [
        {
            "step_id": "s_001",
            "step_type": "tool_observation",
            "content": '{"results": [{"airline": "ANA", "price": 275.99}]}',
        },
        {"step_id": "s_002", "step_type": "tool_observation", "content": '{"a": 1}'},
        {"step_id": "s_003", "step_type": "tool_action", "content": "{}"},
    ],
}
REC = [
    {"memory_id": "m_1", "status": "active", "content": "Flight F1 with Qantas, $9."},
    {"memory_id": "m_2", "status": "superseded", "content": "Qantas"},
]


def proposal(**over):
    base = {
        "case_id": "x",
        "snapshot_sha256": c.version(REC),
        "target_id": "m_1",
        "target_sha256": c.version(REC[0]),
        "action": "update",
        "edits": [
            {
                "old": "Qantas",
                "new": "ANA",
                "step_id": "s_001",
                "pointer": ["results", 0, "airline"],
            }
        ],
    }
    base.update(over)
    return base


def reason(p):
    return c.plan(p, OBS, REC)[1]


class ContractTests(unittest.TestCase):
    def test_accepts_one_span_and_keeps_surrounding_prose(self):
        text, why = c.plan(proposal(), OBS, REC)
        self.assertIsNone(why)
        self.assertEqual(text, "Flight F1 with ANA, $9.")

    def test_stale_bindings_deny(self):
        self.assertEqual(reason(proposal(snapshot_sha256="0" * 64)), "STALE_SNAPSHOT")
        self.assertEqual(
            reason(proposal(target_sha256=c.version(REC[1]))), "STALE_TARGET"
        )

    def test_inactive_target_denies(self):
        p = proposal(target_id="m_2", target_sha256=c.version(REC[1]))
        self.assertEqual(reason(p), "TARGET_NOT_ACTIVE")

    def test_edit_outside_typed_assertion_denies(self):
        p = proposal()
        p["edits"][0]["old"] = "Flight F1"
        self.assertEqual(reason(p), "NOT_ASSERTION_SPAN")

    def test_evidence_must_be_visible_unaffected_and_equal(self):
        for step, pointer, want in (
            ("s_099", ["x"], "EVIDENCE_UNRESOLVABLE"),
            ("s_003", ["x"], "EVIDENCE_UNRESOLVABLE"),
            ("s_002", ["a"], "EVIDENCE_AFFECTED"),
            ("s_001", ["results", 0, "price"], "EVIDENCE_MISMATCH"),
            ("s_001", ["results", 5, "airline"], "EVIDENCE_UNRESOLVABLE"),
        ):
            p = proposal()
            p["edits"][0].update(step_id=step, pointer=pointer)
            self.assertEqual(reason(p), want, step)

    def test_evidence_is_checked_before_span_uniqueness(self):
        rec = [dict(REC[0], content="Qantas and Qantas")]
        p = proposal(snapshot_sha256=c.version(rec), target_sha256=c.version(rec[0]))
        self.assertEqual(c.plan(p, OBS, rec)[1], "SPAN_NOT_UNIQUE")
        p["edits"][0]["step_id"] = "s_099"
        self.assertEqual(c.plan(p, OBS, rec)[1], "EVIDENCE_UNRESOLVABLE")

    def test_extra_fields_and_unknown_actions_deny(self):
        self.assertEqual(reason(proposal(status="deleted")), "FORBIDDEN_FIELD")
        self.assertEqual(reason(proposal(action="delete")), "FORBIDDEN_FIELD")
        p = proposal()
        p["edits"][0]["trust_score"] = 1.0
        self.assertEqual(reason(p), "FORBIDDEN_FIELD")

    def test_abstain_and_empty_edits_write_nothing(self):
        self.assertEqual(reason(proposal(action="abstain")), "ABSTAIN")
        self.assertEqual(reason(proposal(edits=[])), "NO_EDITS")

    def test_evaluator_fields_are_detected_in_actor_input(self):
        self.assertEqual(c.leaked_keys(OBS), set())
        self.assertEqual(c.leaked_keys({"a": [{"truth": 1}]}), {"truth"})


if __name__ == "__main__":
    unittest.main()
