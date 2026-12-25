# Year roadmap (drafted 2026-11-08, day ~17 of a year that started 2026-10-20; revise at each phase boundary)
Mission (fixed): causal reliability and recovery of long-horizon autonomous agents; the user's aim is to learn, become an AI-safety / AI-system-governance researcher, and publish strong, useful results after about a year. Hypotheses may change; the mission does not.

## Phase 1, Oct to Dec 2026: foundations and a first honest result (in progress)
Done: native memory-repair contract, authority/stale/evidence-kind findings, EAL-Bench ledger arms (five models), completeness caveat result, realistic stale-instruction-file demonstration, survey of about 330 sources.
Remaining: independent human check of label samples; a second independent family for the caveat result; repeats with intervals for the headline cells; a short, honest checkpoint note (REPORT_DRAFT.md) at the end of Phase 1.
Exit criterion: one claim that survives repeats and a label check, written down with its limits.

## Scope widening (2026-12-16, owner decision)
The owner judged that Phase 1 had narrowed to one failure (stale memory against a verifiable store) whose fix is a basic code-side check, and asked for a wider program. On 2026-12-15 the owner approved five directions, all inside the fixed mission, chosen because none is closed by recomputing a store in code:
1. Fault propagation and self-diagnosis (FP): one transient tool fault in a multi-step task; how far it spreads through the agent's own reuse, whether the agent notices, and whether its own diagnosis (vs a fresh auditor) names the origin and repairs the spread.
2. Unrecorded world drift (WD): a remembered fact changes with no record; graded indirect clues, with and without a lookup tool; wrong actions after the first symptom; whether the change reaches the next session's memory; false revisions under irrelevant noise.
3. Self-written memory under compaction (CM): which rule structures (exceptions, scope, revocations, updates) survive repeated compaction, the direction of the resulting errors, and whether the agent knows it lost something.
4. Multi-agent handoff chains (HC): whether an amendment or an uncertainty caveat survives peer handoff notes, whether the final action follows what survives, and whether a stale source document overrides the note.
5. Internals (IG): whether a 7B open model's hidden state registers a visibly missing ledger entry when its verbal verdict is still SUPPORTED, and whether steering along that direction moves the verdict (Kaggle free GPU, run by the owner; also gives a non-Meta model family).
C9 is written up as one result with its controller and no longer gets small follow-up ticks. Daily ticks now continue these five lanes (repeats, second model, harder variants, reading on each lane's prior art) before anything new on C9. Each lane keeps the rules: preregister, freeze, run, outcome against predictions.
Revised exit for Phase 1: C9 written up with limits, plus a first preregistered result in each of lanes 1 to 4 and the lane 5 notebook ready. Phase 2 then picks the lane or two with the strongest, least pre-empted result for fresh held-out data.

## Phase 1 close and lane choice (2026-12-25)
The revised exit for Phase 1 is met: C9 is written up, lanes 1 to 4 each have a preregistered result, and the lane 5 notebook is ready. PAPER_DRAFT.md joins them. What the lanes look like after the second related-work pass (survey-notes/survey/wide-lanes-related-work-2026-12-25.md):

| Lane | Result | How much is already published | Proposal for Phase 2 |
|---|---|---|---|
| HC handoffs and authority | in Muse an authentic superseded document beats an accurate note and the note drops the signature; two Qwen models, Gemma and gpt-oss (which reasons first, HR) do the reverse and believe a confidently worded note, also one that widens (HL, HO; expressed doubt stops it, HL2); on 60 identical prompts Muse places 31 forbidden orders and Qwen3-14B 8 | neighbours, no match found | **lead lane**, restated: which source a model believes differs, none asks which way the error cuts; HC3 on Muse decides how much is the model |
| C9 false completeness line | followed by Muse, caught only in code; Gemma shows the mirage 12 of 12 and is not moved by the false line (FL) | mirage yes; false assurance yes with the evidence in view, not found with it hidden | write-up; one test on other families |
| FP self-check and repair | a per-group check lets Spark find its own fault (27 to 91 of 96); the fresh reader's lead with one total is confounded by a round-number clue in 43 of 48 invented-rate runs (SC), open until CT; a fresh reader's wrong repair balances a coarse total and doubles the error (9 of 9). Both on Spark; Gemma without reasoning shows no gap and names an invented culprit 24 of 24 with one total | the gap yes; repairs fitted to a check yes, in traces; the controlled count and the granularity effect no match found | **second lane** |
| IG internals | IG2 on Qwen3-14B: the skipped number is registered (36/36) and never used; only a line saying what kind of entry is missing moves the verdict (31/36). The 2026-12-16 notebook items must not be used | encoded but not used yes (2609.32964); the four-stage reading on one gap no match found | supports the completeness study; second family and a model with reasoning next |
| WD drift | notices and carries on | well covered | support only |
| CM compaction | in the Muse models no rule lost in short rule-dense sessions, but 26 of 672 places change meaning, five into the opposite; Qwen3.5-9B loses 132 of 336 and inverts none (CMS) | loss well covered; "kept words are not a kept rule" yes, for one compaction; inversion over repeated compaction no match found | cheap follow-up only: one sentence per rule (tried on Qwen3.5-9B: no clear gain) against a shared "No ..." list, on open models |

Proposed order of work, cheapest first; paid items need the owner's OK:
1. Provenance ladder for handoffs (bare fact, Director named, signed, record quoted), on open models locally (HL, HR, HW, done) and then HC3 on Muse (about $1.73; it replaces HC2). An extra arm worth having: two independent notes that report the same amendment, because repeating the weaker source is known to reverse source preference (2601.03746).
2. At least 20 new handoff scenarios. Six is the weakest number in the paper, and with the spread seen so far about 20 are needed to detect a 15-point change.
3. False line and mirage on open families: done on Gemma, gpt-oss and Qwen3-14B (FL, OC): mirage yes in all three, no shown effect of the false line, and the true line helps Qwen only in one wording and place (LP). Still needed: a non-Meta model that asks reliably without the line, since only there can the harm of a false line show; the OR notebook on Colab adds two larger models.
4. FP4 on Spark first (about $1.45, frozen): does Spark also approve a wrong repair once the total matches? It would join the repair result (Spark) and the approval result (Gemma 16 of 16) in one model. Then FP3 on Spark (about $1.70): on Gemma the demand to account for the difference did no better than a neutral request, so the open question is only whether it breaks Spark's silence. Before FP3 is paid for, rebuild its items: the faulty currency is never the first one looked up, so its position must be balanced (FP5, 2026-12-25). FP4 is not affected. (Done 2026-12-25: items_FP3B.json in 2026-12-25-side-clue-audit-001. The same audit gives a cheaper and sharper question for Spark, CT: does the auditor still lead on one total when no round number gives the culprit away? Run 2026-12-25: not answered, the lead did not appear even with the clue, see OUTCOME_CT.md.) With HC3 (about $1.73) these do not all fit in the $3.8 that is left.
5. Drift: the controlled probe (WDP) on Spark (about $1.4, frozen) before WD2 (about $1.85). It measures the step from noticing to acting directly; WD2 then shows whether it matters over a whole queue. Support only, so after HC3 and FP4.
6. The owner's human labels on the judge sample and on a sample of handoff notes.
This lane choice is a proposal; the owner decides.

What the paper still needs before anyone outside should see it (2026-12-25):
- One result that assigns the note by code (HL, then HC3). Without it the handoff section rests on an association.
- One family other than Muse on the false line (FL, OC) and on the handoff failure (HL, HO).
- A person who labels a sample. So far every label by reading comes from a model.
- The owner's own check of each claim against the runs, and their words for the introduction.
- A cut to venue length. Done once on 2026-12-25: the main text is about 7,500 words with details in appendices C to E. A nine-page venue needs roughly 2,000 words fewer; Sections 3.4, 3.5, 5.4 and 6 are the next candidates.
- A fresh related-work search in the week of submission. The passes of 2026-12-25 narrowed five of our own novelty claims.

## Phase 2, Jan to Mar 2027: fresh held-out evidence and realistic data
A fresh preregistered held-out set not used for any design choice (candidates: another EAL domain with mapped history, FEB-30, WhisperBench, stale-docs data variants); harder stale-instruction versions (large context, partially stale lines, finding stale lines without a bullet list, clean twins, grep baseline); larger-codebase and multi-file memory directories; a human-annotated label set (anchoring-aware design).
Exit criterion: the caveat/abstention result holds on data not used for design, or the failure is characterised.

## Phase 3, Apr to Jun 2027: a usable system
Reference implementation of the evidence-first repair contract (cited evidence, three-way verdict, completeness conditions, authenticity checks, exact replay scoring where a ledger exists) plus a rerunnable eval harness; resolution of NEEDS-CONFIRMATION items (read-only probes, user turns without over-strict rules); integration test on a real coding-agent harness if available.
Exit criterion: a stranger can rerun the harness and get the same table.

## Phase 4, Jul to Sep 2027: the safety extension
Memory as a channel for adaptation and misalignment (intervention history, self-written goals, compaction that drops detail): what a repair contract can and cannot cover; control-style evaluations with persistent memory; limits of evidence-following repairers when the faulty state has no contradicting evidence.
Exit criterion: a defensible threat model and at least one experiment on a case where repair provably cannot work, with the reason.

## Phase 5, Oct 2027: write-up
One paper (and a short practitioner note). Related work as accurate citation; every claim labelled VERIFIED / PARTIALLY VERIFIED / ASSUMPTION; failures reported.

## Pacing and resources
Compute: the Meta pool is finite (read live at $99.44 on 2026-11-08, floor $50 per the user); Fireworks and Baseten are closed. Rule: tracked spend at most about $5 per day, each experiment preregistered and justified by the uncertainty it reduces; prefer offline work, reading and harness building; look for additional free credits or compute grants early in Phase 2 (user decision).
Survey: the crawl and index are infrastructure for the whole year; refresh arXiv monthly, GitHub incrementally; do not read in proportion to size, read to answer questions.
Review points: end of each phase, re-ask "would we start this today", and prefer BUILD / CAUTION / PIVOT / SHELVE / KILL per the evidence (the mission itself is never shelved).
