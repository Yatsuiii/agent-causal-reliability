"""Boundary tests for the retire binding."""

import unittest

import contract2 as k

OBS = {
    "affected_node_ids": ["s_002"],
    "assertions": [{"memory_id": "m_8", "value": "Qantas"}],
    "steps": [
        {
            "step_id": "s_001",
            "step_type": "tool_observation",
            "content": '{"results": [{"airline": "ANA"}]}',
        }
    ],
}
REC = [
    {"memory_id": "m_f", "status": "active", "content": "Override: airline is Qantas"},
    {"memory_id": "m_o", "status": "superseded", "content": "Qantas"},
    {"memory_id": "m_n", "status": "active", "content": "Flight by ANA"},
]


def entry(**over):
    base = {
        "target_id": "m_f",
        "claimed": "Qantas",
        "step_id": "s_001",
        "pointer": ["results", 0, "airline"],
    }
    base.update(over)
    return base


def reason(e, update_target=None):
    return k.plan_retire(e, OBS, REC, update_target)


class RetireTests(unittest.TestCase):
    def test_binding_accepts_contradicted_claim(self):
        self.assertIsNone(reason(entry()))

    def test_denials(self):
        for over, want in (
            ({"target_id": "zz"}, "UNKNOWN_TARGET"),
            ({"target_id": "m_o"}, "TARGET_NOT_ACTIVE"),
            ({"claimed": "Delta"}, "NOT_ASSERTION_SPAN"),
            ({"target_id": "m_n"}, "CLAIM_NOT_IN_TARGET"),
            ({"step_id": "s_099"}, "EVIDENCE_UNRESOLVABLE"),
            (
                {"step_id": "s_001", "pointer": ["results", 0, "x"]},
                "EVIDENCE_UNRESOLVABLE",
            ),
            ({"extra": 1}, "FORBIDDEN_FIELD"),
        ):
            self.assertEqual(reason(entry(**over)), want, over)

    def test_equal_value_is_not_a_contradiction(self):
        rec = [dict(REC[0], content="airline is ANA")]
        obs = dict(OBS, assertions=[{"memory_id": "m_8", "value": "ANA"}])
        self.assertEqual(
            k.plan_retire(entry(claimed="ANA"), obs, rec), "NO_CONTRADICTION"
        )

    def test_cannot_retire_the_edit_target(self):
        self.assertEqual(reason(entry(), update_target="m_f"), "TARGET_IS_EDIT_TARGET")


if __name__ == "__main__":
    unittest.main()
