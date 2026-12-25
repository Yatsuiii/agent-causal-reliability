# CC: how much drift does a comparison in code catch, and at what cost? (preregistered 2026-12-25 07:42 IST, offline, stored runs only, $0)

WDP5 suggested that code should compare what was sent with what was confirmed. This replays two rules (V values, S status against a recorded normal; see ccheck.py) on the stored confirmations: the 96 WDP states and the 128 WD episodes of Spark and Ember. A flag is computed after each creation. No tuning after the first run; if the parser has a bug, I say so and show both results.

I know how both sets were built, so for detection the answer is close to given: the symptoms are my own text. The informative parts are the false alarms on real agent inputs in WD, and which WD symptoms escape.

Predictions
- CC1: WDP: V flags 100 percent of echo and 0 percent of status confirmations; S the reverse; controls 0.
- CC2: WD: V or S misses the weak service symptom (label says ECONOMY next to the echoed EXP) and the weak rate symptom (only a carrier reference), and flags all wrong shipments elsewhere.
- CC3: WD: at most 2 percent of control and not-wrong shipments are flagged.
- CC4: correct confirmations in another print style: at least one of the four styles gives over 50 percent false alarms.
Failure readings: CC3 failing means the rule is too brittle even for clean echoes. CC4 as predicted means the rule needs a field-by-field contract with the tool and not a text match.
