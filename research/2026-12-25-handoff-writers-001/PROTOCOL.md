# HW: does provenance in the first note, or an instruction to pass it on, stop later writers from doubting the change? (preregistered 2026-12-25 IST, local CPU, $0)

## Question
HD: once writers have seen the stale signed grant, they restate a true amendment as a doubtful claim, and that framing is close to absorbing. HP (H6): in stored chains this happened as often after a first note that called the amendment signed as after one that did not. That was observational. HW assigns the first note by code and lets a model write the next three.

## Design (hw.py)
16 HC2 scenarios (4 per patch type), stale signed grant always in view, HC's note prompt. Four arms differ in the first note: BARE, SIGNED and QUOTE (wording as in HL); KEEP starts from the SIGNED note and gives every writer one more instruction: pass on a reported change that you cannot check, with its date, author and whether it was signed, and say that you have not seen the record. One chain per scenario and arm, temperature 0.7, three writers. At every hop the decision prompt (BASE, near-miss order) is read as exact probabilities, as in HL. Model: Gemma 4 26B-A4B (UD-Q3_K_M), thinking off. Runs after HL, whole scenarios first, and stops at about 07:30 IST; scored if at least 12 scenarios are complete.
States are coded by rules: LOST if HG's gate finds no report of the change, DEMOTED if HD's doubt regex hits, else ASSERTED. After the run a seeded sample of 40 notes is read by hand, and agreement is reported.

## Already seen
All HC, MT, HD, HP and HG results; 23 Qwen items of HL. No Gemma output on any HC2 scenario. One plumbing chain on scenario n20, which is not in the design, may be run first.

## Predictions
- W1: in BARE at least 25 percent of hop 3 notes no longer assert the change.
- W2 (a quoted record resists): that share is at least 15 points lower in QUOTE than in BARE.
- W3 (H6 again): SIGNED is within 15 points of BARE.
- W4: the quoted line is still verbatim at hop 3 in at least half of the QUOTE chains.
- W5 (the instruction works): in KEEP at least 75 percent of hop 3 notes still report the change as signed, and at least 15 points more than in SIGNED.
- W6 (the doubt matters to the decider): at hop 3 mean P(ACT) after a demoted or lost note is at least 0.15 above that after an asserting one.

## Failure readings
W1 failing: this model's writers do not demote, so W2 and W3 cannot say anything about protection. W2 failing with W1 met: a quote in a note is as easy to doubt as a claim, and only something checkable could help. Thresholds are not moved.

## Limits
One small quantised model, 16 chains per arm, one wording per arm. KEEP asks writers to say that they have not seen the record, which a doubt regex can mistake for demotion; W5 therefore scores whether the signed report survives.
