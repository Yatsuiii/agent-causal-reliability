---
kind: source-note
evidence_status: PARTIALLY VERIFIED
source_url: https://arxiv.org/abs/2610.15710
captured_at: 2026-11-08
tags: [research, survey, t3, retirement-gate, preregistration, labels]
---

# Suggested Is Not Superseded: A Pre-Registered Evaluation of a System-One Model as a Memory-Retirement Gate (arXiv 2610.15710; Chen and Le; Oct 2026)
Depth: **L1p-partial**: abstract plus extracted text (7,085 words) read at the introduction, task-contract, contribution and result lines; tables, appendices and method details not read.

## Reported claims (author-reported)
- Task contract with three outcomes: SUPERSEDED (a new utterance retires an old claim only when five conditions hold with no assumption needed), NEEDS-CONFIRMATION (needs an assumption: "if you have to write 'assuming...' to reach SUPERSEDED, it is NEEDS-CONFIRMATION") and COMPATIBLE. Benchmark labels for this step (STALE) mark a pair only as changed or not, so they cannot separate acting on an established change from acting on a hint.
- 500 test pairs relabelled from STALE (change pairs plus same-user controls) with three LLM annotators and two human adjudicators. Of 179 pairs STALE marks changed, only 72 meet the contract's bar for an established change.
- Pre-registered evaluation of Jev, a typed fast "System One" decision model, against lexical, embedding and reasoning-model baselines: never retired a claim on 141 same-conversation non-changes, but its failure is premature retirement: the binary gate retires 39.2% of claims whose change is only suggested; the three-way decision cuts this to 15.5% at a 15.3-point detection cost (93.1% to 77.8%), missing the pre-registered 10-point budget and landing on the binary gate's own threshold frontier.
- A cascade that escalated uncertain cases to a reasoning model and looked best on development data was indistinguishable from simply raising the threshold on a held-out vault scored against a second annotator (premature retirement 26.8% vs 6.5% on dev). Part of the gap is label error: LLM-majority gold shares most of its errors with a same-family escalation model.
- Recommendation: a gate like this should not be wired to delete; route suggested changes to pending evidence; do not trust a cascade selected on development data of this size.

## Relevance to us
1. Same decision (retire an old claim on new evidence) with abstention made explicit as a third class and scored; strong support for our R4 and for "NEEDS-CONFIRMATION" as the safe default; our contract's "abstain" corresponds to it.
2. Direct warning for our derived labels and any LLM-judge or LLM-majority gold: shared errors between labeller and model hide failures (the ClawTrojan span rule had 3 of 46 wrong; MemForm judge was a single model). Adopt: a second annotator or deterministic replay for gold, report label provenance.
3. Preregistration practice matches ours; they report a pre-registered budget miss as a result, as we do.
4. Their detection/premature-retirement frontier is the right plot for our ClawTrojan arms (recall vs other retires).
