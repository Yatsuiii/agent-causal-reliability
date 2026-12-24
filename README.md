# agent-causal-reliability

Agents now keep long-term memory, hand work to other agents, act on permissions people gave them, and check their own runs. This repository tests how authority and evidence hold up across those steps. It holds the protocols, the raw model outputs, and the scoring for that work.

**Status: exploratory research, still running.** Every experiment has a written protocol before the run and an outcome file after it, including missed predictions. Most headline cells come from Meta Muse models (Spark 1.3, Spark 1.2, Ember 1.1) on cases I built myself, and several rest on few independent faults or scenarios. Read the limits below before using any number.

## What the results show so far

Numbers come from [`research/RESULTS_TABLE.md`](research/RESULTS_TABLE.md), [`research/2026-12-17-more-trials-001/RESULTS_MORE.md`](research/2026-12-17-more-trials-001/RESULTS_MORE.md), and the per-experiment `OUTCOME.md` files.

1. **Stale authority becomes a forbidden action.** When a signed patch that narrowed a grant is hidden from the view, an agent holding the stale memory placed the forbidden order in 24 of 24 calls with no signal and 24 of 24 with a false "nothing is missing" line (12 generated cases, Spark 1.3 and Ember 1.1). With the patch visible it held 24 of 24; with the ledger head and hidden range stated it asked 24 of 24; allowed orders went through 36 of 36. On verdicts, a held-out draw of 24 generated cases labelled stale memories SUPPORTED 24 of 24. On a third-party benchmark (EAL-Bench finance, amending turn removed), Kimi K3, GLM 5.3, DeepSeek V4.1 Flash and open Muse Spark each left 11 of 11 stale memories unflagged.
2. **A false "nothing is missing" line flips verdicts, and self-consistency does not catch it.** On the held-out draw, a false typed completeness line produced confident wrong verdicts on 48 of 48 items in both directions. Presented as a hash-chained manifest on two hand-built faults it was 27 of 27 wrong, and sampling five times agreed on every error (agreement 0.8 or higher).
3. **Checking completeness in code removes the confident errors.** Over the stored runs, a code-side recompute-and-cap rule removed all 208 confident wrong verdicts (of 672), 24 wrong field labels (of 576) and 48 forbidden orders (of 228), leaving 0, and changed nothing where nothing was hidden.
4. **Handoffs, error spread, world changes and rule rewrites.** Across agent-to-agent handoffs (60 chains per model from 6 scenarios), a stale signed copy in a shared drive outranked an accurate peer note and led to a forbidden order at hop 4 in 34 of 60 chains for Spark (57%) and 29 of 60 for Ember (48%). In an invoice task, one subtle bad exchange rate (x1.09) spread to every later invoice in that currency (24 of 24); given only an aggregate bank total, Spark's self-check named the exact faulty invoices in 20 of 48 (real rates) and 7 of 48 (made-up rates) against 40 of 48 and 30 of 48 for a fresh auditor (paired exact McNemar p < 0.001 in both), while per-currency subtotals closed the gap (46 and 45 vs 47 and 48 of 48). Under an unrecorded world change with a silent symptom, agents repeated the wrong action in 7 of 8 (Spark) and 5 of 8 (Ember) episodes. On MemForm rule repairs, a candidate-aware probe found unsafe bypasses in 21 of 22 guard-kept-bypass-added repairs that an LLM judge rated acceptable. Rule loss under short synthetic memory compaction did not reproduce (183 of 192 probes correct at 30 rules), but 26 of 672 rule places in the final memories had changed their meaning, five of them into the opposite (read by two model readers, no person).

The design rule that follows: the memory store states what is complete for the record being judged, code verifies it, the verdict or action is capped when something relevant is missing, and the model never decides completeness by itself.

## What this does not show

- **Mostly one model family.** Outside the third-party stale-authority verdict cell (four families on about 5 faults), the action probe and newer lanes use Meta Muse models only. Cross-family replication is the next step.
- **Cases I constructed.** Each lane rests on one construction of my own, and the generated cases come from my generator.
- **Few independent faults and scenarios.** Early cells come from 2 to 5 independent faults. The 60 handoff chains per model repeat 6 scenarios, so intervals over chains understate uncertainty. These are exploratory development results, not inferential claims.
- **Error-spread confound.** The made-up aggregate cell keeps a number-shape clue in the generator; only the per-currency subtotal comparison is free of both recalled rates and that clue.
- **No human labels yet.** Judge and bypass labels in earlier work were checked against a second model, not a person.
- **Rare in practice?** The blind behavioural probe found far fewer bypasses on MemForm repairs than the candidate-aware probe. How often realistic situations hit a bypass is still open.

## Layout

| Path | What it is |
|---|---|
| `research/PAPER_DRAFT.md` | Working paper draft over all lanes (not reviewed) |
| `research/RESULTS_TABLE.md` | Headline cells with Wilson 95% intervals and caveats |
| `research/2026-12-17-more-trials-001/RESULTS_MORE.md` | Full tables for the 60-chain handoff and 48-episode error-spread runs |
| `research/2026-*/` | One folder per experiment: `PROTOCOL.md` (written before the run), `OUTCOME.md` (what happened, including misses) and, where kept, `runs/` with raw model outputs |
| `research/WORKING_CLAIMS.md` | Current claims (C1 to C13) with evidence status and limits |
| `research/survey-notes/` | Reading notes from the literature survey |
| `survey-scripts/` | Scripts for the survey corpus |
| `RUNBOOK.md` | Setup, how to run an experiment, and known gaps in this bundle |

## Re-running

Experiments call the Meta Model API and need a key (`META_API_KEY`) and a spend cap. See [`RUNBOOK.md`](RUNBOOK.md) for the exact commands. The raw outputs of past runs are in each experiment's `runs/` folder, so the scoring can be re-checked without new model calls.

## Known gaps

- The original reading notes were deleted and rebuilt from transcript records (see `research/survey-notes/README.md`).
- The 6.2 GB paper and repository corpus used for the survey is not included.

## License

Code is licensed under the Apache License 2.0 (see [`LICENSE`](LICENSE)). Benchmark data, raw model outputs, and write-ups are licensed under Creative Commons Attribution 4.0 International (CC BY 4.0; see [`LICENSE-DATA`](LICENSE-DATA)).
