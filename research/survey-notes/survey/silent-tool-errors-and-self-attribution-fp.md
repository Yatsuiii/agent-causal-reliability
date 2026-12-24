# Silent tool errors and self-attribution: prior art that bounds the FP lane (C10), read 2026-12-25
Purpose: before FP3 (does making the agent account for the mismatch repair its self-check?), check whether the FP failure and the self vs auditor gap are already known. All numbers author-reported.

## Self-Attribution Bias: When AI Monitors Go Easy on Themselves (Khullar, Hopkins, Wang, Roger; arXiv 2603.04582v1, Mar 2026; depth L1p-partial: main text through section 4.2)
- A model rates an action as more correct or less risky when the action sits in its own earlier assistant turn than when the same action is quoted in a user turn. Ten models; code correctness (SWE-bench), code risk with injected hazards, computer use, email leaks. Saying "you wrote this" does little; the turn structure drives it.
- Strongest on-policy (the model really generated the action) and often reduced or absent with fixed, prefilled actions. Code correctness AUROC: 0.99 baseline vs 0.89 (same turn) and 0.92 (previous turn) on-policy; 0.99 in the off-policy version. Changing the reasoning budget has no consistent effect.
- For C10: this is the closest prior art for the self vs fresh auditor gap, and it was missing from our earlier FP note. FP2 and MT are an instance of it in a new place (a tool fault in a multi-step run, with an outside check that states a mismatch), so C10 must not claim the gap itself as new. The finding that higher effort does not help the self-check agrees with theirs.
- For FP3: scripted runs are off-policy, so FP3 may understate the self's blind spot. A null self vs auditor gap in FP3 would agree with this paper and would not contradict FP2.

## RITE: resilience to silent tool errors in e-commerce agents (arXiv 2610.27777, Oct 2026; depth L1p-partial: abstract, introduction, State Checker section, limitations, conclusion)
- Replays a fixed run up to a chosen step, returns a correct, silently wrong or explicitly failed value there, then lets the agent continue: 167 matched units, 501 instances, 10 models. Silent errors roughly halve task success and usually go unnoticed.
- Three stages lose cases: noticing, fetching again, carrying the corrected value through. A light State Checker raises noticing and fetching more than final success ("making agents look is easier than making them repair").
- For C10: propagation of one silent tool error is known. FP3 must score the repair (exact wrong set), not only the flag, which it does.

## ToxicBench: When Tools Silently Lie (Tao, Yin; arXiv 2609.37153v1, Sep 2026; depth L1p-partial: abstract, introduction, limitations, conclusion)
- 118 data-analysis tasks, three agent frameworks; a proxy changes what a successful tool call returns. Task success falls 26 to 39 points. An ordinary retry is a strong control when only one call is corrupted; when the corruption repeats, agents adopt the wrong answer even after checking.
- For C10: "one more attempt" is the control to beat for any checking prompt. FP3 uses REVIEW (the same room to write, without the reconcile demand) for that purpose. Their wrong entity binding is the same kind of fault as FP3's wrong site record.

## When Small Tool-Using Agents Flag a Corrupted Result Yet Act On It (Gao, Yuan; arXiv 2612.04866v1, Dec 2026; depth L1p-partial: through the method section)
- Models up to 8B often say a result is corrupted and then use it (11 of 12 model by dataset cells above a preregistered 10 percent margin; largest on table questions, absent on arithmetic). The corruption stays linearly decodable (AUROC 0.94 to 0.96 on the acted-on items).
- For C10: their gap is knowing vs acting on one result. Ours is an after-the-run check that has the mismatch stated and still answers that nothing is wrong. It also resembles C12 (drift noticed, written down, not acted on).

## When Tools Lie (Jegatheesan, Lihinikaduarachchi; arXiv 2610.08097v1, Oct 2026; depth L1p-partial: main text)
- 31 math problems, one corrupted tool call, two Claude models. Mandatory reflection in the same context recovers accuracy to 100 percent (from 72.4 and 81.5); optional fresh-context checking does not, because it is rarely called. 11 of 55 reflections simply repeated the call and got the true value.
- For C10: apparent counter-evidence to "the self-check fails". The differences: their agent can call tools again and recompute, ours answers from the log alone.

## L0 (search snippets only)
"When Tool Outputs Go Wrong: Belief Revision in Tool-Using Agents" (ICML 2026 virtual page 77959), "When Agents Trust the Wrong Tool Output" (NeurIPS 2026 virtual page 166680), Tools Fail (2406.19228).

## Where this leaves C10
Known: silent tool errors spread and go unnoticed; models judge their own turns more leniently than quoted ones; looking is easier to induce than repairing.
Not found in what was read: a post-run self-check given an outside check that states the mismatch and still answering "nothing wrong"; the granularity result (a per-group check closes the gap, a total does not); a comparison of a reconcile demand with an equal amount of undirected review, with a false-alarm cost on mismatches that have an innocent explanation. FP3 tests the last one. RITE's State Checker is a demand to doubt every tool result before use, not to account for a stated mismatch. Novelty stays UNKNOWN until the two L0 items are read.
