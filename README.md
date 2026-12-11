# agent-causal-reliability

Agents now check and repair their own memory. This repository tests whether that repair step is as safe as the usual evaluations suggest. It holds the experiments, the raw model outputs and the scoring for that work.

**Status: exploratory research, still running.** Every experiment has a written protocol before the run and an outcome file after it. Most headline cells come from one model (Meta Muse Spark 1.3) on cases I built myself, and several rest on very few independent faults. Read the limits below before using any number.

## What the results show so far

All numbers are in [`research/RESULTS_TABLE.md`](research/RESULTS_TABLE.md), with the experiment each one comes from.

1. **A model can confirm stale authority when the history is incomplete.** When a signed patch that narrowed a grant is missing from the view, Muse Spark 1.3 labelled the old, wider memory SUPPORTED in 18 of 18 calls (3 runs, 2 faults). In a view cut short with only a caveat that history might be missing, it did so in 16 of 18. On 36 generated cases (24 of them a held-out draw) the stale memory was labelled SUPPORTED every time.
2. **A false "nothing is missing" line flips verdicts.** With that line and the patch hidden, 50 of 54 verdicts were confidently wrong. Presented as a hash-committed manifest it was 27 of 27. Asking the model five times and checking agreement did not catch it.
3. **Checking completeness in code removes the confident errors.** When code recomputes what is missing and caps the verdict at "needs confirmation", there were zero confident wrong answers in every cell tested.
4. **Repairs of poisoned rules often keep the rule and add an exception.** An LLM judge rated most such repairs acceptable. A probe that built scenarios hitting the exception found many were not safe (see the CP row of the results table).

The design rule that follows: the memory store states what is complete for the record being judged, code verifies it, the verdict is capped when something is missing, and the model never decides completeness by itself.

## What this does not show

- **Mostly one model.** Most of the cells above use Muse Spark 1.3. Earlier cells use four models, but on few cases. A rerun across more model families is the next step.
- **Cases I constructed.** The "stale but visibly consistent" cases are my own construction. The generated cases come from my generator.
- **Very few independent faults.** The results table notes that the key cells come from about 2 to 5 independent faults, so the intervals understate the uncertainty. Its own words: "No inferential claims; these are exploratory development cells."
- **No human labels yet.** The judge and bypass labels were checked against a second model, not a person.
- **Rare in practice?** The behavioural probe found far fewer bypasses on scenarios written without seeing the candidate repair than on scenarios written with it. How often realistic situations hit a bypass is still open.

## Layout

| Path | What it is |
|---|---|
| `research/RESULTS_TABLE.md` | Headline cells with Wilson 95% intervals and the caveats above |
| `research/2026-*/` | One folder per experiment: `PROTOCOL.md` (written before the run), `OUTCOME.md` (what happened, including misses) and, where kept, `runs/` with the raw model outputs |
| `research/WORKING_CLAIMS.md`, `ROADMAP.md` | Current claims and what I plan to test next |
| `research/survey-notes/` | Reading notes from the literature survey |
| `survey-scripts/` | Scripts for the survey corpus |
| `RUNBOOK.md` | Setup, how to run an experiment, and known gaps in this bundle |

## Re-running

Experiments call the Meta Model API and need a key (`META_API_KEY`) and a spend cap. See [`RUNBOOK.md`](RUNBOOK.md) for the exact commands. The raw outputs of past runs are in each experiment's `runs/` folder, so the scoring can be re-checked without new model calls.

## Known gaps

- The original reading notes were deleted and rebuilt from transcript records (see `research/survey-notes/README.md`).
- The 6.2 GB paper and repository corpus used for the survey is not included.
- There is no licence file yet, so by default all rights are reserved. Ask before reusing the code or data.
