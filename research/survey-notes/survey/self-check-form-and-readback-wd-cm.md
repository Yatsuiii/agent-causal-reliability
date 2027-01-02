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

## Addition 2027-01-01: does reasoning help an agent notice, and at what price? (read for WDP11, author-reported)
- 2609.05587, Agents' Overreliance on Unreliable Tools (L1p-partial; Section 4.1, D.1 and the contrasts in the appendix read today): for Qwen3-30B and 235B the thinking version adopts wrong tool output less often than the instruct version in all three tools for the first kind of corruption (code executor: 12.8 and 18.7 points less), mixed for the second kind (4.1 points more for the 30B, p 0.08; 10.7 less for the 235B). Instruct and thinking are different checkpoints, so this compares models and not one model answering in two ways. Final answers warn in 4.2 percent of adopting runs although the reasoning often notes the conflict.
- 2610.17694, HelpMeOut (L1p-partial: abstract, results, appendix summary): monitoring a person's steps for errors. With reasoning switched off most of 13 configurations almost never raise an alarm; with it the larger ones alarm on target in 42 to 50 percent of faulty episodes and also on 30 to 77 percent of correct ones; more effort adds nothing (GPT-5.5 low against medium). So reasoning trades misses for false alarms when the task IS to monitor. 60 episodes.
- NeurIPS 2026 workshop or poster 166680, When Agents Trust the Wrong Tool Output (L0+, abstract page): caution prompts lower unsafe acceptance and raise needless deferral; count both.
- What is left for WDP11: one model answering in two ways, an agent whose task is to act and not to monitor, its own two earlier actions as the evidence, and a line from code that is true or false.

## Addition 2027-01-02: how a warning is worded, and whether it is acted on (read for WDP12, author-reported)
- 2611.19275, ToolPulse, 'Beyond Clumsy Agentic Tool Calling' (L1p-partial: abstract, the comparison of assistance strategies, prompt templates, conclusion): middleware that adds a line to the tool result when a coding agent repeats itself or ignores an error. 1,350 runs of SWE-agent, 90 bug-fix tasks, three backbones. Of the eligible triggers a short reminder is followed by a substantive change in 67.8 percent, a guided one in 59.2 (141/238), a visual one in 52.6 (152/289), advice from a second model in 56.1. Repair rates stay close to the baseline. So naming the problem briefly was at least as good as explaining it. Strategies meet different triggers in different runs, so these are not paired.
- Difference from WDP12: their triggers are the agent's own loops and errors that are visible in the log; ours is a wrong value that the agent took from its memory and that the tool accepted without an error. They do not vary where the line stands relative to the request, nor whether it names the source of the value. Two searches on 2027-01-02 found no test of either (a weak negative).
- 2612.04866 (read before, see silent-tool-errors-and-self-attribution-fp.md) remains the nearest case of 'flagged and used anyway' for models of at most 8B parameters.
