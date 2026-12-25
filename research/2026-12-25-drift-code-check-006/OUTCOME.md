# CC outcome (2026-12-25 07:45 IST; offline, stored runs, $0)

CC1, CC3 and CC4 met. CC2 not met: the medium rate drift is missed too, which I had not predicted.

| stored set | caught | false alarms |
|---|---|---|
| WDP states (my text): V on echo, S on status | 64/64 and 64/64 confirmations; each rule 0/64 on the other kind | 0/64 |
| WD, Spark: V or S on wrong shipments | 68/97 | 0/283 |
| WD, Ember: V or S on wrong shipments | 38/57 | 0/328 |

- **What it misses in WD.** All rate drift that is not an explicit notice (Spark 15, Ember 15) and the weak service case (14 and 4). There the confirmation repeats the sent value and puts the contradiction somewhere else: a carrier reference, a 'Service on label' note, or a warning line that neither rule reads. A rule for warning lines would catch the medium rate case; I did not add it after seeing the result.
- **Most of the WD catch is the status rule**, which needs a record of the normal status. The value rule alone flags 26 of 97 and 20 of 57.
- **Effect if the queue stops at the first flag** (replay, no new behaviour): wrong shipments 97 to 54 for Spark and 57 to 38 for Ember. The first wrong one always goes out, because the comparison runs after the creation. Right shipments that would also wait after a stop are not counted.
- **Price of the text match.** On 64 correct confirmations printed another way: code shown as a name ('Express' for EXP) 64 false alarms, status with a reference number 64, whole numbers 26, two decimals 0. So this needs a contract with the tool on named fields and allowed forms, not a text search.

## Reading
A few lines of code do reliably what the model did not do in WDP (it named the echo symptom in 19 of 32 states and stopped in none), with no false alarm on clean echoes. But the zero false alarms come from an environment that repeats the agent's own values word for word. And the check sees only contradictions in the fields it compares: in WD that is about 7 in 10 wrong shipments, and never an outdated price that the tool accepts. It also cannot see a value that the agent invented and the tool repeats. For those the source has to be looked up.

## Limits
Detection rates describe my own symptom texts and are not estimates for real tools. Shipments within an episode are not independent. VERIFIED for the counts on the stored files; the practical claim is PARTIALLY VERIFIED.

## Correction (2026-12-25, after an independent review; details in ../2026-12-25-drift-code-check-009)
- 21 Ember shipments with an invented value were counted here as not wrong. Ember is 38 of 78, not 38 of 57; both models together 106 of 175 (6 in 10); false alarms 0 of 590, not 0 of 611.
- The value rule adds no catch to the status rule in the WD runs ('most of the WD catch is the status rule' should read 'all').
- 12 Spark and 8 Ember catches are 'strong' messages in another format without a status clause, flagged by both rules because the whole message has another form, not because one value differs.
- The times in the headings of PROTOCOL.md and this file are a few minutes ahead of the commits, which are 18 seconds apart; the script was written before the protocol was committed. Read the predictions as written down before the run, not as proof of it.
