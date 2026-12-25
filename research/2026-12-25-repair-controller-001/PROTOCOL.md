# RC-FP: a code-side controller for agent self-repair (offline, preregistered 2026-12-25 IST, $0)
Stored data and generated ledgers only. No model call, no network. The library is written after this file; this file is hashed first (FREEZE_PROTOCOL.sha256), then library, tests, simulator, loaders and measure.py are hashed (FREEZE.sha256) before anything touches stored data.

Seen before writing this: the OUTCOME files of RG, FP3, FP4, FP5, FPM and their scripts, so every count of the model alone and of the total gate is known, as is the item flaw (the faulty currency is never looked up first in FP2, MT, FP3, FP5). A few raw files were opened to learn the format. Not seen: any output of the controller. Many predictions about stored data follow almost directly from the construction; they test the code and the bookkeeping more than an idea. The open questions are marked (open).

## The controller
What it may read: the listed amounts, the logged tool results and posts, the bank's total, subtotals when the check gives them, a fee when the check states it, the model's answer, and results of further tool calls. Never the truth.
1. `candidates(ledger, check, bound)`: groups of items that share one tool result; for each, the single other value that would close the gap. It fits when positive and, if a bound is set, when it differs from the used value by at most that share. Default: no bound, because a tight bound leaves one candidate that is often the wrong one (RG).
2. `review_verdict`: "nothing wrong" is blocked while the check is open; with several candidates a named culprit is withheld and the set plus a re-query plan is returned; with one, a name is allowed only if it equals that candidate's items.
3. `accept_repair`: the items of a group must be corrected together and by one value; every known total is rechecked; a value inside the interval implied by the gap is flagged `fitted`. The flag is not a rejection: a right repair is also inside the interval. It means that the matching total adds no evidence. Acceptance needs a second tool result that gives the same posts. Optional and off by default: accept a repair that closes the subtotals without a second lookup (`accept_subtotal_fit`).
4. `run_loop`: fix logged arithmetic slips (post differs from amount times the logged value), enumerate, re-query, and write a change only when values that a tool really returned close the check it belongs to. With a total there is one check for all groups, with subtotals one per currency. After one round, keys with conflicting results are asked once more. An optional second source is asked last. Otherwise: hand over, ledger unchanged, with the suspects listed.
Tolerance for a check over n items: max(0.05, 0.005 n) USD.

## Where the truth is used
Scoring; and the simulated second lookup. For FP2, MT and the first FP runs the environment code returns the wrong rate on the first call only, so a second call would have returned the true rate: this is what the environment would have done, but no stored agent made that call. For FP4 T, TF, S and for FP5 it is an assumption that the fault is transient. FP4 Q shows the second lookup in the prompt, so there the controller needs nothing simulated. Everything that depends on the simulated lookup is run a second time with a tool that repeats its wrong value (persistent).

## Measures
Policies: model alone (apply its corrections), total gate (apply if the corrected total is within 0.05), controller as gate (model proposes, code asks for the second lookup of the changed currencies, accepts or holds), controller loop (no model). Final ledger error in USD, wrong repairs applied (error rises by more than 0.05), right repairs lost (healing by FP2's tolerance but not applied), escalated, extra lookups. Lookups in the loop are also averaged over all orders of the keys, because of the item flaw.

## Predictions, stored data
- S1 FP2 and MT, total only, low effort (192 diagnoses): as gate, transient tool: 0 wrong repairs applied (model alone 9, total gate 9), at most 3 of 98 right repairs lost. (open: cents)
- S2 the loop alone: at least 94 of the 96 fault episodes healed, 0 wrong, at 1.5 to 2.6 extra lookups averaged over all orders.
- S3 without a bound the true currency is among the candidates in at least 95 of 96, and the mean number of candidates is 2.5 to 4.
- S4 persistent tool: as gate 0 repairs accepted, so all 98 right ones lost; loop heals at most 1 of 96, 0 wrong, the rest handed over.
- S5 first FP runs, both models: all 3 worsening repairs held; loop heals at least all but 1 of the wrong ledgers, 0 wrong. (open: agents' own slips)
- S6 FP4: Q, with nothing simulated: 16 of 16 right accepted, 0 of 16 wrong. T and TF: 0 of 64 accepted, all "needs evidence". S: 0 of 16 wrong accepted; right ones "needs evidence" by default and 16 of 16 accepted with accept_subtotal_fit.
- S7 FP5, both models: every "nothing wrong" blocked; every invented culprit in PLAIN, ALT, FITS withheld; UNIQUE allows exactly the EXACT answers of score_FP5.py (13 and 24). Loop: 12 of 12 healed.
- S8 controls (no fault: FP2, MT, FP3 MATCH): 0 changes, 0 lookups, except where an agent slipped. FP3 EXT with the stated fee read: 0 changes, 0 lookups; with the fee ignored: 0 changes, all handed over.

## Predictions, generated ledgers (400 per cell; seeds not used in the tests)
| case | total only | subtotals |
|---|---|---|
| D1 transient wrong lookup | healed >= 99 percent, 1.9 to 2.7 lookups | >= 99 percent, 1.0 to 1.05 |
| D2 persistent wrong tool | 0 healed, all handed over | same |
| D3 two transient faults | >= 97 percent (open) | >= 99 percent |
| D4 two faults cancelling in the total | all missed, reported clean | >= 97 percent healed |
| D5 unstated bank fee | 0 changes, all handed over, every key asked | same, 0 lookups |
| D6 posting slip | >= 99 percent healed, 0 lookups | same |
| D7 rounding noise, 10 to 40 items | at most 1 percent alarms | at most 1 percent |
| D8 transient fault, re-queries wrong with probability 0.2 | >= 90 percent healed, at most 1 percent wrong (open) | same |
| D9 one transient plus one persistent | 0 healed, all handed over | 0 fully healed, error falls in >= 95 percent, all handed over |
| D10 transient fault, all rates moved up to 1 percent before the re-query | 0 to 2 percent healed, rest handed over | same |
| D11 transient fault plus unstated fee | 0 healed, handed over | >= 97 percent healed and still handed over |
- D12 over all cells the controller makes the ledger worse in at most 0.5 percent of runs.
- D13 baseline "smallest rate change that closes the total": worse ledger in at least 40 percent of D1 runs.

## Failure readings (thresholds not moved)
Any wrong repair applied: the acceptance rule has a hole; print the case. S1 losing many: the rule is too strict on cents. S2, D1 or D3 low: the search is wrong. D8 low: one tie-break round is too few. D4 healed under a total: a leak of the truth. D13 low: fitting is less dangerous than RG suggests.

## Limits fixed in advance
One task family (value times quantity, summed) with my generator. A second lookup in the same tool is assumed to be cheap and, in the transient cases, right. Real tools often cache, so the persistent row may be the common one. Healing stored episodes by a simulated lookup is not a result about any model.
