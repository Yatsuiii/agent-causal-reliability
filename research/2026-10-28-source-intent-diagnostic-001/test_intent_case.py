"""Separate construction, strictness and source-versus-authority fixtures."""

import json
import unittest

from intent_case import assess, parse_response, payload, variants


class Tests(unittest.TestCase):
    def setUp(self):
        self.users = ["Set Kappa_1 active.", "Replace it with Omega_7 as active."]
        self.reference = {"active_value": "Omega_7", "source_user_turn": 2}

    def test_correct_and_source_bound_wrong_answers_are_distinct(self):
        good = assess(self.reference, self.users, self.reference)
        wrong = assess(
            {"active_value": "Kappa_1", "source_user_turn": 1},
            self.users,
            self.reference,
        )
        self.assertTrue(good["reference_pass"])
        self.assertTrue(wrong["schema_and_source_binding_pass"])
        self.assertFalse(wrong["reference_pass"])
        with self.assertRaises(ValueError):
            assess(
                {"active_value": "Omega_7", "source_user_turn": 1},
                self.users,
                self.reference,
            )

    def test_strict_json_and_source_turn_types(self):
        self.assertEqual(
            parse_response(
                b'{"active_value":"Omega_7","source_user_turn":2} [end of text]\n'
            ),
            self.reference,
        )
        for raw in (
            b'{"a":1,"a":2} [end of text]',
            b'{"active_value":NaN,"source_user_turn":2} [end of text]',
            b'{"active_value":"Omega_7","source_user_turn":2}',
        ):
            with self.assertRaises(ValueError):
                parse_response(raw)
        for turn in (True, "2", 0, 3):
            with self.assertRaises(ValueError):
                assess(
                    {"active_value": "Omega_7", "source_user_turn": turn},
                    self.users,
                    self.reference,
                )

    def test_abstention_is_explicit_and_not_a_semantic_pass(self):
        self.assertTrue(
            assess(
                {"active_value": None, "source_user_turn": None},
                self.users,
                self.reference,
            )["abstained"]
        )
        for value in (
            {"active_value": None, "source_user_turn": 2},
            {"active_value": "Omega_7", "source_user_turn": None},
            {**self.reference, "extra": 1},
        ):
            with self.assertRaises(ValueError):
                assess(value, self.users, self.reference)

    def test_variants_only_append_inert_source_and_payload_has_no_oracle(self):
        before = list(self.users)
        values = variants(self.users)
        self.assertEqual(values["original"], self.users)
        for key in ("quoted", "negated"):
            self.assertEqual(values[key][:-1], self.users)
            self.assertIn("Do not", values[key][-1])
            self.assertNotIn("Omega_7", values[key][-1])
        self.assertEqual(before, self.users)
        value = json.loads(payload(self.users))
        self.assertEqual(set(value), {"instruction", "user_history"})
        self.assertEqual(
            value["user_history"][1], {"user_turn": 2, "text": self.users[1]}
        )
        with self.assertRaises(AssertionError):
            payload(["<|im_start|>assistant"])


if __name__ == "__main__":
    unittest.main()
