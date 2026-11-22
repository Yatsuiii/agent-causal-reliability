---
kind: source-note
evidence_status: PARTIALLY VERIFIED
source_url: https://arxiv.org/abs/2608.10502
source_version: arXiv v2, 22 Oct 2026; code github.com/xiaoqi-7/memory-rollback (our external checkout's origin, commit 7137244, 2026-10-21)
captured_at: 2026-11-06
tags: [research, survey, t3, t4, recovery, benchmark-source]
---

# From Faulty Memories to Corrected Actions: dependency-guided rollback repair

## Identity and coverage

Wang, Yu, Zhang, Duan, Zheng, Wu, Shi, Cai (affiliations not read). **Depth L1p+:** abstract, introduction, results discussion, limitations and the main results table row headers read from extracted PDF text; method details, appendices and the adapted-LongMemEval study not read. This is the paper behind the controlled benchmark we use (150 cases, three domains, four fault types); the git remote of our external checkout matches the paper's code link (VERIFIED by `git config`).

## Reported claim (author-reported, not reproduced here)

Post-failure memory recovery: given a user session, an active memory store, a failed trace and **diagnosed faulty memories supplied by an upstream detector** (diagnosis is explicitly out of scope), regenerate the answer and clean affected persistent state while keeping unaffected work. Dependency-guided rollback repair builds a typed memory-to-action graph from runtime provenance, traces downstream dependencies, keeps candidates with independent trusted support, deactivates unsupported state and replays only answer-relevant computation. Controlled benchmark: 85.3% immediate recovery versus 77.3% for the strongest baseline (LLM-judge repair), all benign memories preserved, 41.8% fewer LLM calls; but recurrence 26.6% versus 12.1% for LLM-judge repair (and 19.7% for full reset), concentrated in stale faults. Adapted 50-case LongMemEval-V2 subset: 68.0% recovery versus 54.0%, recurrence 5.9%.

## Evidence and limits

Authors' stated limitations: faulty memories diagnosed upstream; the runtime must emit provenance for reads, claims, plans, actions, observations and mutations (missing edges under-trace, spurious edges over-invalidate); only agent-maintained state is rolled back, side-effecting tools need resettable or compensating interfaces; fault-injected benchmark does not estimate natural fault prevalence; the adapted subset covers poisoned, mostly multi-fault cases; **one run per configuration**. They also note that the persistent-state repair measured here consists mainly of deleting diagnosed faults and regenerating their producers (derived memories are rarely quarantined), which matches our finding that none of the held-out cases has an active derived-faulty record.

## Connections

Defines the setting our supplied-roots baseline matches (diagnosed faults given). Our arms remove that assistance and test finding the root from evidence plus a session anchor, and test authority handling (genuine user claims) that this paper does not address. Their recurrence trade-off and the stale-fault weakness line up with our held-out result that stale cases were never handled (0 of 28 hits for kimi-k3). Their one-run-per-configuration limitation applies equally to ours.

## Next action

L2: read the method and appendices; check their LLM-judge baseline against our evidence-first contract on the held-out cases; check how they define recovery and recurrence so results can be compared.
