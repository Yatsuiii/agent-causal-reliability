# The form of a self-check, read-back in code, and summaries that change rules (2026-12-25, second batch for WD and CM, reading only, $0)
Follows noticing-vs-acting-and-rule-distortion-wd-cm.md. All numbers are author-reported. The papers were read by a helper session as arXiv text ("main text" = abstract, methods and results without appendix); titles and the key numbers marked * were checked again against the text. Depth in COVERAGE.jsonl: L1p-partial for these, L0+ where only passages were read.

## 1. Form of the self-check (bounds WDP to WDP6)
- 2611.10063, Done Is Not Correct (4 models, 13 CAD tasks): silent failures 14.1 percent* with one attempt, 3.2 when 'done' counts only after the agent has seen measurements of its final code. Where the claim stands relative to the evidence matters more than having the evidence.
- 2604.08588, Act or Escalate (8 models, among them Qwen3.5-9B): with a separate decision turn and an escalation option the 9B still leans to acting; right choices rise from about 62 to 78.8 percent only with thinking and stated costs together. So our 'never holds' for this model with thinking off is expected, and thinking on is the open cell.
- 2601.13537, framing bias in judges: the same yes or no question asked the other way round gives contradictions in 5.7 percent of cases (GPT-5-mini), 23.7 (Llama 3.1 8B) and 66 (a 1B model). WDP6 therefore has a reversed tick.
- 2610.38620, decision gate: sending a write back once without information helped one model as much as the full gate and another not at all. WDP6 therefore has a 'look again' arm.
- 2612.19424, explicit verifier verdicts: stating the verdict changes little beyond showing the fields, and the controller also follows verdicts made meaningless. A code-written mismatch line may be obeyed when it is wrong.
- Structure Tax (Kumar, ACL Anthology 2026) and 2408.02442: answering before reasoning in a JSON form can cost most of the accuracy on arithmetic. In our tick arms the tick comes first, so field order is a rival explanation for 'ticks do not make it look'. Not tested by us.
- 2609.38812: agents verify in 99.5 percent of cases, detect 61.4* percent of wrong solutions and repair 49.4* percent of those.

## 2. Read-back and message checks in code (bounds CC and CC2)
- 2608.19303, Outcome Monitors: contracts learned from clean runs, including 'the response echoes the argument', flag 79.6 percent of silent faults at 1.39 percent false alarms; a schema gate 55 at 18. The gain in finished tasks needs a warning that also names the ways out. This is CC and CC2 on real workflows. Ours adds only what is left: invented values repeated by the tool.
- 2611.20595 (already in the first note): advice leaves 71.2 percent wrong, blocking 6.1. It states that a fault which keeps all checks true cannot be seen.
- 2609.00035, SilentProbe (219 changed calls, 27 vendors): limits written only in prose fail silently in 44* of 61 cases, machine-checkable ones never. Vendors correctly normalise 47* variants, which is our restyling problem in the wild.
- 2607.07405: precision of single gates runs from 100 down to 5 percent, so report it per rule.
- 2608.02645: a check may answer 'unknown', a published way to treat values that code cannot compare.
- 2612.08482 (Qwen3.5-4B): 120 of 120 false success reports when the failure words are left out, 0 of 120 when they are there. Plain failure words are what small models react to.

## 3. Summaries that change rules (bounds CMT)
- 2611.06545: unsupported approvals in 0.1 and 1.3* percent of about 1,000 self-written summaries, invented bans in 1.2 and 2.4. One compaction, added policy. We found no paper on a stated ban turning into permission over repeated compaction (four searches, a weak negative).
- 2609.36457: 'I am working at' becomes 'works at' in 210 of 381 pairs and never the reverse. A one-way change of meaning by a memory writer is published for tense.
- 2504.00025: summaries of science papers over-generalise (odds ratio 4.85 against people). The known scope error is widening; ours is narrowing.
- 2605.12978: repeated rewriting deletes exceptions and conditions from lessons. Fits our four changed core rules, all of them rules with an exception.

## 4. Saying that something may be missing, and acting anyway
- 2601.07767: models almost never abstain as penalties rise, whatever confidence they state; a rule in code on that confidence helps every model. Published for question answering.
- 2610.31650, EpiSEM-Bench: with a safety fact missing 21.0 to 97.3 percent of tasks see an unsafe action; a recovery tool hardly helps the small model (94.0).
- 2606.29279: hedged remarks become firm facts in memory; a passive 'unverified' tag is ignored and a strong 'do not trust this' makes agents escalate right memories too.

## What seems left for us (weak negatives, one search each)
Ticks against written comparison on the same frozen states with noticing and stopping scored apart; the false alarms of an echo check when the tool prints values in another form; bans that turn around by themselves over repeated compaction. Each is small and needs more than one model.
Unopened lead: 2604.10228 (SVSR; a snippet says direct self-checks lean to 'correct').

## Added after CMF: one 'No' over a list (three searches, L0, titles and snippets only)
ScoNe (2305.19426), Thunder-NUBench (2506.14397) and a 2026 NALOMA paper (2026.naloma-1.1) test negation scope in inference tasks and report that models fail when the scope matters. 2601.08070 is on negative constraints that backfire because they name the target. 2603.23530 (from a snippet) reports that a salience format with a closing reminder recovers compliance lost under load, which is close to CMG's 'end' arm. None of the hits compares one shared 'No a, b, c' with one 'No' per item for rules an agent must follow. A weak negative; read ScoNe and 2603.23530 before claiming anything.
