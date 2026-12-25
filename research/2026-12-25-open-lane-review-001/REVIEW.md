# Independent re-score and review of the open-model lane (2026-12-25)
Two reviewers (separate Claude sessions with no part in the runs, not human) wrote their own scorers and input audits; both were cut off by a usage limit before their reports, so this summary was written from their saved scripts and outputs by the session that ran the experiments. That is weaker than a full independent review.
Scripts: ig/rescore_ig2.py, ig/rescore_ig3.py, ig/audit_inputs.py (outputs beside them), cells/rescore.py, cells/rebuild.py.

## Reproduced
IG2 on Qwen3-14B and Phi-4, IG3, OC, LP, GL and HO: every verdict count checked agrees with the OUTCOME files. Repeated prompts agree across runs within bf16 rounding (at most 0.5 nats).

## Changes a claim
1. IG3, S3: the gap direction is close to noise at the verdict token, so its failure to flip verdicts is not evidence that a gap signal was ignored. Corrected in IG3's OUTCOME.md, reading 3.

## Strengthens a claim
2. IG2's gate misses do not carry the result: in the 25 cases where Qwen3-14B gets both gate items right, the stale memory with the patch hidden is SUPPORTED 25 of 25, and the typed line withholds 23 of 25.
3. IG2, R8 within patch types: 7, 8, 8 and 8 of 9.

## Smaller points
4. IG2 calls the surprise at the id after the gap "registered". It is the breaking of an expected number sequence. It does not show that the model represents a missing entry.
5. GL, P2 against F2: 26 up, 6 down, 4 ties; the sign test without ties gives p 0.0005 (OUTCOME.md counted ties and gives 0.011). The size, 0.5 nats of 15, is what matters.
6. LP changes several things between the two wordings at once (number of times the id is named, a closing sentence that denies other signed operations, the noun used, and IG2's words also imply that only one entry is hidden, against the ledger line above). LP2 separates them.
7. "The check belongs in code" does not follow from these runs alone. They show that a prompt line is fragile in one model that answers at once; the case for code rests on RC and VM.
