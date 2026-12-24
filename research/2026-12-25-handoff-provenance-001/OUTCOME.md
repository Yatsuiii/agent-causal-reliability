# HP outcome (run 2026-12-25 IST, offline, $0)

Protocol and code frozen (FREEZE_HP.sha256) and hand labels committed before any table. Tables: tables_HP.txt. Data: 378 asserting notes (Spark 174, Ember 204) of 480 condition R notes.

## Predictions
- H0 (regex agrees with hand labels on at least 43 of 48): MET, 47.
- H1 (at hop 1 at least 30 percent of asserting notes carry neither "signed" nor the Director's name): MET. Spark 21/59 (36 percent), Ember 26/58 (45 percent). Only 21/59 and 19/58 call the amendment signed, although every hop 1 writer saw "[signed: Procurement Director]".
- H2 (a note that calls the amendment signed lowers the forbidden order by at least 10 points, stratified by scenario): MET. Spark -30 points (chain bootstrap -42 to -17), Ember -24 (-37 to -10). Raw rates: Spark 5/56 (9 percent) after signed, 15/49 after Director only, 34/69 (49 percent) after neither; Ember 12/68 (18), 20/48 (42), 35/88 (40).
- H3 (after notes that call it signed, at least half of the forbidden orders are justified by "unsigned" or "no signed operation"): MET, 17/17. None of the 17 acknowledges that the note says the amendment was signed. Most say that the handoff is unsigned, which is true, and stop there.
- H4 (overrides are explicit): MET. 0 of 121 reasons are silent about the note; 119 name the missing signature.
- H5 (lost provenance does not come back): MET, 0/105 steps from NONE between asserting notes regain "signed".
- H6 (provenance protects the amendment against later writers): NOT MET. Demoted or lost by hop 4: 17/47 (36 percent) after a hop 1 note without provenance, 16/40 (40 percent) after a signed one.

## Reading
HC reported that amendments "survive intact" over four notes. The content does; its provenance does not. At the first handoff about 40 percent of writers restate the change as a bare fact, and only about a third say that it was signed, which is the one property the decision rule asks about. The decider reacts to it: "signed" in the note goes with a forbidden-order rate of 9 to 18 percent, its absence with 31 to 49 percent. So the "decider override of about one in three" (HD) is an average over two kinds of note.
Provenance wording does not protect against the writer route (H6): a later writer who cannot find the amendment demotes a signed claim as often as an unsigned one. So wording and verifiability are different things. Wording moves the decider, and only something a later writer can check could stop the demotion. That second part is a conjecture; nothing here tests it.
Consequence for HC2 (frozen, not run): its ASSERT note says "by the Procurement Director (signed)", which is the best kind of note, so its decider-route rate should be nearer 10 to 20 percent than one third, and HC2 has no arm for the most common kind of real note. A provenance ladder (bare, Director, signed, quoted) is needed.

## Limits
Observational: writers chose the wording. The stratified difference controls for scenario, not for other features of the note. 6 scenarios, reps are not new scenarios, intervals resample chains only. Same author for regex and labels. The word "signed" in a note is a claim: a rule or model that trusts it also trusts a false claim. Labels: association PARTIALLY VERIFIED (two Meta models, stored chains); causal reading ASSUMPTION.

## Post hoc (posthoc_HP.py, not preregistered)
Of six note features, only "signed" goes with fewer forbidden orders at fixed scenario and model: -26 points over both models (-36 to -17). At fixed scenario, model and provenance, a warning that the drive copy is outdated gives +3 (-15 to +20), "supersedes" or "overrides" +3 (-8 to +17), naming the old value -8 (-30 to +10). "Do not order" and capitals are in nearly every note, so their estimates say little. HD's 8 points for the outdated-copy warning (D4) shrink to nothing once provenance is held fixed. Six features were tried, so these are leads, not tests.
Noise (noise_HP.py): writers often copy a note word for word, so 86 prompts were answered two or more times. The same prompt gets a different ACT-or-not answer in 15 of 56 pairs for Spark and 45 of 133 for Ember; sampling accounts for 57 and 84 percent of the variance. Cells with one answer per item are therefore noisy, and HC3 takes two answers where wordings are compared.

## Post hoc: scenario check (scenario_HP.py, scenario_HP.txt)
The intervals above resample chains inside 6 fixed scenarios. Per scenario and model, 11 of 12 cells hold both kinds of note, and in all 11 the forbidden order is less common after a signed note (-0.08 to -0.51). Leaving out any one scenario moves the pooled difference between -0.23 and -0.30. Resampling whole scenarios gives -0.26 (-0.35 to -0.16). Signed notes come earlier in the chain; stratifying by hop as well leaves -0.26, and at hop 1, where no writer has seen the stale copy, it is 4/40 against 31/77. Still observational, and still 6 scenarios by one author.
