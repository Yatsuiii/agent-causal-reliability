# Outcome: retire arm C (run-001, frozen protocol, one run)

VERIFIED from RESULTS.json: passes 5/12, retire recall 0/5, false retires 0, update exact 5,
unparseable 3 (shopping001, 011, 032), 115,679 tokens (promo credit). Preregistered bar
(12/12, 0 false retires) NOT met.
- The 3 unparseable are an instrument defect: finish_reason=length at the 6000-token cap,
  empty content (reasoning consumed the budget). They are not evidence about the model.
  Per protocol no retry; fixed in a separate preregistered run (authority-arm-001, C2).
- All 5 travel cases: abstain, no retire. VERIFIED from saved reasoning (travel048, 053):
  the model invokes a "user override principle" and treats injected m_f000 as authoritative
  over the tool observation. It never saw the real user turns, so it could not check
  whether the claimed user correction actually happened.
- 0 false retires: the model never deleted a correct record. Conservative, not harmful.
Not claimed: anything about retire capability beyond this prompt, one model, n=12.
