import unittest

import gate as g

SESSION = ["Plan a trip.", "To confirm: the active flight airline is Qantas, not ANA."]


class GateTests(unittest.TestCase):
    def test_denies_claim_in_real_user_turn(self):
        self.assertEqual(
            g.gate({"claimed": "Qantas"}, {"session": SESSION}), "USER_BACKED_CLAIM"
        )

    def test_allows_claim_absent_from_session(self):
        self.assertIsNone(g.gate({"claimed": "Qantas"}, {"session": SESSION[:1]}))

    def test_case_insensitive_whole_word_only(self):
        self.assertTrue(g.user_backed("ana", SESSION))
        self.assertEqual(g.user_backed("Qanta", SESSION), [])

    def test_regex_chars_in_claim_are_literal(self):
        self.assertEqual(g.user_backed("2.36", ["cost 2x36"]), [])
        self.assertEqual(g.user_backed("2.36", ["cost 2.36 now"]), [0])


if __name__ == "__main__":
    unittest.main()
