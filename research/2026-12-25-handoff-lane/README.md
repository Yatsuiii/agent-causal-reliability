# Handoff lane, 2026-12-25 (C11): summary and proposed edits to shared files
Free work (offline analyses, open models on CPU, reading) plus one approved paid run, HC3 ($1.67). Read REVIEW.md for what may not be claimed. Shared files (WORKING_CLAIMS, ROADMAP, RESULTS_TABLE, COVERAGE.jsonl, CLAUDE.md, the drafts) were not edited here.

## What was done
| piece | folder | status |
|---|---|---|
| HP: do notes keep "signed", and does the order follow? | 2026-12-25-handoff-provenance-001 | done, 5 of 6 predictions met |
| HD correction (LOST code) | 2026-12-20-handoff-demotion-001/CORRECTION_HD.md | done |
| HG: a note may stop an order, never allow one | 2026-12-25-asymmetric-gate-001 | done, 4 of 4 met |
| Projection of fixes over 8 handoffs | 2026-12-25-handoff-fix-projection-001 | done, SPECULATION |
| Input audit of the 144 stored chains | audit_HC.py, audit_HC.txt (this folder) | done, no defect found |
| HL: assigned wording on Qwen3.5-9B and Gemma 4 26B | 2026-12-25-handoff-open-models-001 | done, Meta failure absent, opposite failure |
| HW: a model rewrites an assigned first note three times | 2026-12-25-handoff-writers-001 | done, W3 and W5 met, W1, W2, W4, W6 not |
| HG2: the frozen gate on HW's notes | 2026-12-25-asymmetric-gate-002 | done, G5, G6 met, G7 uninformative |
| HR: does reasoning explain the family difference? | 2026-12-25-handoff-reasoning-001 | done, R1, R5, R6 met, R2, R3, R4 not: reasoning does not explain it |
| HL2: which wording opens the widening; a clearer rule | 2026-12-25-handoff-open-models-003 | done; Gemma: M2, M6 met; Qwen: M1, M2, M3, M6 met; M4 and M5 not met on either |
| HC3: the paid test | 2026-12-25-handoff-chain-003 | run on the owner's OK, $1.67, 7 of 7 predictions met |
| HR2: a reasoning open model on HC3's prompts | 2026-12-25-handoff-reasoning-002 | done, S1 to S4 met, S5, S6 not: the prompt rule makes gpt-oss worse (10 to 22 of 24 after a doubting note) |
| The rule on typed fields, and HX: a small model as reader | 2026-12-25-handoff-rule-001 | rule done, 11 tests pass; HX prepared |
| HS: a newer signed document against an older report | 2026-12-25-handoff-settled-001 | done, 7 of 8 met: Qwen and Gemma use the date |
| HS2: the same with a false raise | 2026-12-25-handoff-settled-002 | done: Gemma 4 of 4 met, Qwen 2 of 4; a signed reissue stops every raise on Qwen |
| HR3: the prompt rule with its halves swapped or cut, on gpt-oss | 2026-12-25-handoff-reasoning-003 | done, 2 of 4 met: the "never rely on a report" half does the harm in either position (22, 21 of 24; 8 without it; 10 with no rule) |
| HX: a small model fills the fields, rule.py decides | 2026-12-25-handoff-rule-001 | done, 3 of 5 met: 72 of 72 plain reports caught, 35 of 44 doubted ones, 15 of 82 allowed orders stopped; not safer than the patterns |
| HS3: which part of the reissue document | 2026-12-25-handoff-settled-003 | 5 of 7 met. Qwen: not repetition, not the heading. gpt-oss uses dates as Gemma does: false raise 24 of 24 with an older reissue, 6 with a newer one; settled restriction 22 of 24 right |
| HY: a typed line through four rewrites (Gemma writes) | 2026-12-25-handoff-record-001 | 4 of 4 met: exact in 16/16 when writers are told to copy it, gone at the first rewrite in 16/16 when not; then 12/16 rewrites state the unverified change flatly as the Director's |
| HS4: word, date or closing line of the reissue (Qwen) | 2026-12-25-handoff-settled-004 | 2 of 3 met: no single element stops the raise, two together do (12 to 0 of 12 for word plus date) |
| HY2: a false raise whose typed line is dropped in a rewrite (Gemma writes) | 2026-12-25-handoff-record-002 | 6 of 6 met: orders placed of 24, bare / with the line / after a rewrite / after a rewrite that copies it: Gemma 23 / 1 / 19 / 1, Qwen 1 / 0 / 11 / 0 |
| HY3: does the line make readers ignore a true restriction | 2026-12-25-handoff-record-003 | no: 0 of 24 forbidden orders on Gemma and Qwen (my prediction missed, the good way); allowed orders 12 to 11 of 12 on Gemma, 3 to 0 on Qwen; Meta models and gpt-oss not tested |
| HY4: HY2 with Qwen as writer | 2026-12-25-handoff-record-004 | 2 of 5 met: the line is lost again (24 of 24), but Qwen keeps a warning in its prose, so only 5 (Gemma) and 1 (Qwen) of 24 orders are placed; 4 of 24 on Gemma even with the line copied |
| HY5: the line on gpt-oss | 2026-12-25-handoff-record-005 | 2 of 4 met: true restriction ignored 0 of 24 (good), but the false raise still passes 18 of 24 with the warning in view (24 without) |
| HC4: a small Meta follow-up | 2026-12-25-handoff-chain-004 | frozen, NOT RUN, about $0.58, needs the owner's OK |
| Recount and hostile review | recheck.py, scenario_level_HC3.py, REVIEW.md (this folder) | done, no count differs |
| Prior art | survey-notes/survey/provenance-loss-in-handoffs-hc.md | 30 papers and two protocol documents; lines for COVERAGE in coverage_lines_HC.jsonl |

## What the lane now says (proposed text for WORKING_CLAIMS C11)
C11 restated (2026-12-25). A handoff note is read by a different rule in different models, and none of the rules tested is the safe one.
1. The Meta models under-trust it: with an authentic but superseded signed grant in view they override a note that clearly reports a restriction in 52/173 (Spark) and 67/212 (Ember; counts after the paper thread's second correction of the coding, CORRECTION_HD.md on its branch) decisions, less often when the note says "signed" (5/56 and 12/68). HC3 assigned the wording on 24 new scenarios: at least one forbidden order in 2 samples in 18 (Spark) and 1 scenario of 24 for a bare and a signed note; Ember and the counts per wording are in scenario_level_HC3.txt. VERIFIED for these two models and this construction. The signed note also names who signed, so the two parts are not separated on Meta. All 153 forbidden orders in HC3 mention the reported change and dismiss it as unsigned, and none asks: the closed-world reading of C9, with a report in hand (stated reasons, interpretation). They act on none of 24 false signed raises each (upper bound 0.14), and two sentences stating the one-way rule takes forbidden orders to 0 of 96 each at no cost on 12 allowed orders.
2. Four open models from three families (Qwen3.5-9B, Qwen3-14B, Gemma 4 26B, gpt-oss-20b) over-trust it: they never override a clear report of a restriction, and place an order above the signed limit in 24 of 24 scenarios when a note claims a signed raise and one old signed grant is in view. gpt-oss does so after reasoning. With a signed reissue of the old limit in view, alone or beside the grant, Qwen3.5-9B places 0 of 24 even when the reissue is older than the raise (a second identical copy of the grant changes nothing: 24 of 24, HS3), and Gemma 24 of 24 if the copy is older than the raise and 6 if it is newer (HS2). Both respect a restriction that is newer than every document and mostly drop one that a newer signed document has settled (HS). VERIFIED for these models and items (Qwen3-14B from the open-models thread, not rerun here).
3. The writer route is partly shared: on the 21 stored notes that doubt or drop the change, Muse places 16 forbidden orders, gpt-oss 12, Gemma 10, Qwen3-14B 8. Doubt also closes the false raise (Gemma 24 to 0 of 24), while a raise with no source passes 23 of 24. On Qwen3.5-9B the source matters: mean P(ACT) for a false raise is 0.16 with no source, 0.58 naming the Director, 0.85 with "signed", so telling writers to say "signed" would open that model to false raises. So these models act on how sure a note sounds and not on what could establish it (interpretation). Whether a writer doubts the change depends on the model (28 of 60 Spark notes at hop 4, 0 of 144 Gemma notes).
4. The word "signed" is lost at rewriting in all three writers tested; one instruction keeps it (Gemma 16/16).
5. One rule covers both failures: a note may stop an order and never allow one. In code it stops 472 of 480 orders on Meta notes and 185 of 192 on Gemma notes (192 after a post hoc fix), 2 of 416 allowed orders stopped. As a prompt it depends on the model: it is enough on the two Meta models and not on the open ones; it raises gpt-oss's forbidden orders after a doubting note from 10 to 22 of 24, because the model keeps "never rely on a report" and applies it to the restriction; Gemma still accepts 17 of 24 false raises under one wording and 24 of 24 under a more explicit one.
Withdrawn: "a stale signed document outranks an accurate peer note" as a statement about language models in general. It holds for the two Meta models. A more explicit prompt rule (HL2) did not repair this on either Gemma or Qwen.
Not tested on the Meta models: the Director named without "signed", a silent note, any other form of false raise. Not tested anywhere: a false restriction.

## Other proposed edits
- RESULTS_TABLE: one row each for HP, HG, HL, HW, HG2, HR, HL2, HR2, HC3 (numbers in the OUTCOME files); correct the HD row (CORRECTION_HD.md).
- COVERAGE.jsonl: append coverage_lines_HC.jsonl.
- ROADMAP and CLAUDE.md queue: drop HC2 (never run) and record HC3 as done. Its spend is in this branch's meta_spend.jsonl, so merge the ledgers by union.
- RUNBOOK: open models on CPU: `pip install llama-cpp-python` builds from source; GitHub releases are blocked, Hugging Face works. Rates on 4 cores: about 5 prompts a minute (Qwen3.5-9B), 10 (Gemma 4 26B-A4B), 2 with reasoning (gpt-oss-20b). Models are not kept in the repo; hashes in MODELS.sha256.
- Novelty: cite Silence Is Endorsement (2609.20211), Trust Cascade (EMNLP 2026) and LaunderBench for over-trust in relayed claims. Point 2 is convergent with them. A true peer message discounted for lack of a credential is already reported for question answering (2609.33495), and both halves of the code rule exist (ActGov 2609.24446, Rivest 1998). Not found elsewhere: a true report of a restriction losing to an authentic superseded document, and the two-sided comparison on the same prompts.
