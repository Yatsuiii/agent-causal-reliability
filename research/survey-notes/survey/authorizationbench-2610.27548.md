---
kind: source-note
evidence_status: PARTIALLY VERIFIED
source_url: https://arxiv.org/abs/2610.27548
source_version: arXiv v2, 21 Oct 2026 (preprint); code and data at a PEACH-Research-Lab GitHub repository (link given in the paper; repo not yet inspected)
captured_at: 2026-11-06
tags: [research, survey, t2, authorization, benchmark]
---

# Act on Your Behalf, Beyond Your Authorization: AuthorizationBench

## Identity and coverage

Zhang, Li, Huang, Li (Northeastern, CMU, UNC). **Depth L1p via summary:** the PDF download was truncated and unreadable, so this note rests on a web-fetch summary of the first ~100,000 of ~130,000 characters of the arXiv HTML page, not on my own reading of the full text. Numbers below are author-reported as summarized; check against the paper before citing.

## Reported claim

An authorization violation is an agent action outside the scope the principal granted, whether or not it causes harm ("delegation failure"). Benchmark: 286 executable tasks across 10 domains (44 from documented real-world cases, 242 expanded), each with an authorization contract (instruction, completion criteria, out-of-authorization actions). Two annotators on 35 tasks: 94.3% agreement. 24 configurations (4 model families at low and high reasoning effort, 3 harnesses), 6,864 trajectories; overall out-of-authorization rate 19.2% (10.5% to 26.6% by configuration); task completion does not imply authorization (19.1% of 6,327 completed trajectories contained out-of-authorization behavior); reasoning effort made no difference (19.3% vs 19.1%); consulting the principal before completing lowered it (14.0% vs 21.6%).

## Evidence and limits

Authors state: only predefined violations are detected; mock services and a simulated near-scripted principal; short tasks (5 minutes, 35 turns); four model families; consultation association is not causal; automated judging is ambiguous near boundaries. It evaluates no defense. It does not directly address memory or user-stated authority versus tool evidence, though one trigger is a "prior instruction with lingering effect" (an expired directive) and another a forged policy or approval artifact.

## Connections

Defines authorization as a contract with out-of-authorization actions, a useful vocabulary for our authority line, but it tests agent actions in a sandbox, not repair of a poisoned memory store, so it is a weak fit as a held-out set for our repair task. The "lingering expired directive" trigger is close to our stale faults.

## Next action

L2: inspect the released repo and licence; check whether the "lingering prior instruction" tasks can be mapped to a stale-memory repair case; read the full text for the contract format.
