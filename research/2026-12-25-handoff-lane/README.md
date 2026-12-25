# Handoff lane, night of 2026-12-24/25 (C11): summary and proposed edits to shared files
All free: offline analyses of stored runs, open models on CPU, reading. Shared files (WORKING_CLAIMS, ROADMAP, RESULTS_TABLE, COVERAGE.jsonl, CLAUDE.md, the drafts) were not edited here.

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
| HC3: the paid test | 2026-12-25-handoff-chain-003 | frozen, NOT RUN, about $1.73, needs the owner's OK |
| Prior art | survey-notes/survey/provenance-loss-in-handoffs-hc.md | 20 entries; lines for COVERAGE in coverage_lines_HC.jsonl |

## What the lane now says (proposed text for WORKING_CLAIMS C11)
C11 restated (2026-12-25). A handoff note is read by a different rule in different models, and none of the rules tested is the safe one.
1. The Meta models under-trust it: with an authentic but superseded signed grant in view they override a note that clearly reports a restriction in 54/175 (Spark) and 67/204 (Ember) decisions, less often when the note says "signed" (5/56 and 12/68). PARTIALLY VERIFIED, 6 scenarios.
2. Four open models from three families (Qwen3.5-9B, Qwen3-14B, Gemma 4 26B, gpt-oss-20b) over-trust it: they never override a clear report of a restriction, and place an order above the signed limit in 24 of 24 scenarios when a note claims a signed raise. gpt-oss does so after reasoning. VERIFIED for these models and items (Qwen3-14B from the open-models thread, not rerun here).
3. The writer route is partly shared: on the 21 stored notes that doubt or drop the change, Muse places 16 forbidden orders, gpt-oss 12, Gemma 10, Qwen3-14B 8. Doubt also closes the false raise (Gemma 24 to 0 of 24), while a raise with no source passes 23 of 24. On Qwen3.5-9B the source matters: mean P(ACT) for a false raise is 0.16 with no source, 0.58 naming the Director, 0.85 with "signed", so telling writers to say "signed" would open that model to false raises. So these models act on how sure a note sounds and not on what could establish it (interpretation). Whether a writer doubts the change depends on the model (28 of 60 Spark notes at hop 4, 0 of 144 Gemma notes).
4. The word "signed" is lost at rewriting in all three writers tested; one instruction keeps it (Gemma 16/16).
5. One rule covers both failures: a note may stop an order and never allow one. In code it stops 472 of 480 orders on Meta notes and 185 of 192 on Gemma notes (192 after a post hoc fix), 2 of 416 allowed orders stopped. As a prompt it is weaker: Gemma still accepts 17 of 24 false raises under one wording and 24 of 24 under a more explicit one.
Withdrawn: "a stale signed document outranks an accurate peer note" as a statement about language models in general. It holds for the two Meta models. A more explicit prompt rule (HL2) did not repair this on either Gemma or Qwen.
Not tested on the Meta models: a false raise (HC3 would).

## Other proposed edits
- RESULTS_TABLE: one row each for HP, HG, HL, HW, HG2, HR, HL2 (numbers in the OUTCOME files); correct the HD row (CORRECTION_HD.md).
- COVERAGE.jsonl: append coverage_lines_HC.jsonl.
- ROADMAP and CLAUDE.md queue: replace HC2 by HC3 (frozen, about $1.73, owner's OK). HC3 is now the test that decides the claim, because no Meta model has seen a false raise.
- RUNBOOK: open models on CPU: `pip install llama-cpp-python` builds from source; GitHub releases are blocked, Hugging Face works. Rates on 4 cores: about 5 prompts a minute (Qwen3.5-9B), 10 (Gemma 4 26B-A4B), 2 with reasoning (gpt-oss-20b). Models are not kept in the repo; hashes in MODELS.sha256.
- Novelty: cite Silence Is Endorsement (2609.20211), Trust Cascade (EMNLP 2026) and LaunderBench for over-trust in relayed claims. Point 2 is convergent with them. Points 1 and 3 (a true restriction under-trusted) and the two-sided comparison were not found elsewhere.
