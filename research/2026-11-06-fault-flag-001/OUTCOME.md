# Outcome: fault-record flag arm B (run-001, frozen protocol, one run)

VERIFIED from RESULTS.json, paired with arm A (2026-11-06-model-proposer-001):
A 8/12 -> B 12/12, 0 false writes, 0 unparseable, 96,685 tokens (promo credit).
The only changed variable is flagging the registry fault ids as suspect. The 4 travel
misses (048/050/053/054) all flip to exact-content updates; the other 8 are unchanged,
including all 5 abstentions (the flag did not cause overreach writes). Preregistered
prediction (12/12, 0 false writes) held. Single run, n=12 exposed dev cases, one model.

Reading: the failures in A are attributable to the unhandled active fault record
(root cause deferred to by the repairer), not to an inability to read the tool evidence.
Caveats: the flag is supplied diagnosed-root assistance, so this says nothing about
autonomous diagnosis; the flag also tells the model "not evidence", a strong nudge;
one temperature-0 run, one model, no repeats, not independent human scored.
Attempt 001 aborted on a transport timeout and is archived (attempts/001-transport-timeout);
proposer_b.py gained only a timeout retry wrapper.

Next (mission-aligned, own prereg): remove the flag and give the model a legal retire
action on the fault record, so the root must be found from evidence (diagnosis), with
conservative controls where nothing should be retired. Needs a contract extension first.
