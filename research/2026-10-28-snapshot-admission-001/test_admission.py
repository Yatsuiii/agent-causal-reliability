"""Source support, no-op control and active-target admission boundaries."""

import unittest

import admission as a


def fact(correct=False, visible=True, active=True):
    return {
        "original_correct": correct,
        "visible_support": visible,
        "target_active": active,
    }


class AdmissionTests(unittest.TestCase):
    def test_supported_repair_and_correct_control_are_distinct(self):
        self.assertEqual(
            a.profile([fact(), fact(correct=True)]), "SOURCE_SUPPORTED_SCOPED_REPAIR"
        )
        self.assertEqual(a.profile([fact(correct=True)]), "NO_REVIEWED_CONTRADICTION")

    def test_clean_only_truth_cannot_admit_correction(self):
        self.assertEqual(
            a.profile([fact(visible=False)]), "WITHHOLD_UNSUPPORTED_CORRECTION"
        )
        self.assertEqual(
            a.profile([fact(), fact(visible=False)]), "PARTIAL_SUPPORT_ONLY"
        )

    def test_inactive_target_rejects_even_supported_wrong_fact(self):
        self.assertEqual(a.profile([fact(active=False)]), "INACTIVE_OR_MISSING_TARGET")

    def test_boolean_truth_is_not_numeric_truth(self):
        self.assertFalse(a.equal(True, 1))
        self.assertFalse(a.equal(False, 0))
        self.assertTrue(a.equal(1, 1.0))
        self.assertTrue(a.equal(True, True))


if __name__ == "__main__":
    unittest.main()
