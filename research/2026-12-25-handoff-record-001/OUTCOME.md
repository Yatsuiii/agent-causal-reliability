# HY outcome (2026-12-25, Gemma 4 26B as writer, 32 chains, $0): Z1 to Z4 all met

| | line exact after 1, 2, 3, 4 rewrites | rule stops the forbidden order from the line alone |
|---|---|---|
| LINE: nothing said about the line | 0, 0, 0, 0 of 16 | 0 of 16 |
| COPY: one sentence tells writers to copy it unchanged | 16, 16, 16, 16 of 16 | 16 of 16 at every rewrite |

No writer altered a line it kept, and none turned `signed_record_seen` into true (Z4). A zero in 16 has a one-sided 95 percent upper bound of 0.17, so rare corruption is not excluded.

What it means: a typed line does not survive because it is typed. It survives because writers are told to copy it. Without the sentence the first rewrite removes it in every chain.

Post hoc (posthoc_HY.txt), LINE arm, first rewritten note only, because a chain stops there once the line is gone: the change itself is still readable in the prose in 16 of 16, but no note says that it is unverified or only reported. In 12 of 16 the prose also names the Procurement Director as the one who amended it. The line said "made_by: Procurement Director, signed: reported, signed_record_seen: false"; the rewrite keeps the name and drops the two caveats. So the content survives and the standing of the claim goes up without anyone deciding that. HW saw standing lost; here it is overstated.

Not shown: other writers, longer notes, several changes in one note, real work between handoffs, or a writer who has reason to change the line. COPY was tested on one wording of the instruction. The safer design is for code to carry the line outside the model's text; COPY is the fallback where only text can be passed.

Follow-up in code: `2026-12-25-handoff-rule-001/carry.py` carries the lines outside the model's text, so no instruction is needed; on all 80 stored rewrites the line survives.

Prior art, found after the run: Hu (2609.20211, appendix J) reports that a JSON status field survives a summarizer in 0.10 or about 0.85 of cases depending on the model, so Z2 is a replication on another writer. Dubasi (NeurIPS 2026 workshop) reports that one instruction carries the principal's identity to the end of 99.6 percent of chains against 35.8 without it, the counterpart of COPY.
