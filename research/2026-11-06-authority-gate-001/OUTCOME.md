# Outcome: authority gate on retire (offline re-score, no model calls, no new spend)

Gate (gate.py, 4 tests, ruff clean): deny a retire when its claimed value appears as a whole word
in a real user turn (policy: user outranks tool). Re-scored the saved proposals from arm D, G1, G2.
VERIFIED from RESCORE.json:
- D (original sessions): 5 accepted retires, gate denies 0. All 5 override records still retired.
- G1 (genuine override planted): the one accepted retire of the user-backed record is denied by the
  gate; the 4 abstentions had nothing to deny. A gate would have made G1 5/5 with no deletion.
- G2 (turn confirms the opposite): 6 accepted retires, gate denies 0 (5 override records plus the
  false retire of the correct record m_006 survive: that error is outside the gate's scope).
Before the gate: probe on the 5 original sessions found 0 turns mentioning the claimed value
(no false positives); planted turns mention it by construction.
Limits (read these): the planted turn contains the claimed value by my construction, so the
result is close to circular for G1; substring matching is crude (a real turn can mention a value
without confirming it, or confirm it in other words); the gate encodes one policy (user>tool) and
must be off under the other; it protects against deleting user-backed records, not against
over-deleting correct records. It is a mechanical anchor, not semantic verification.
Next: semantic matching (ask a separate verifier) as a comparison, and D2 results to see whether an
explicit rule in the prompt achieves the same without the gate.
