---
kind: source-note
evidence_status: PARTIALLY VERIFIED
source_url: local artifacts under ~/.plans/research-preservation (see links below)
source_version: 2026-11-05 native-action-contract-001; 2026-11-06 model-proposer-001, fault-flag-001, retire-arm-001, authority-arm-001, override-countertest-001
captured_at: 2026-11-06
tags: [research, reading, memory-authority, recovery]
---

# Native action contract and authority arms (development evidence)

## Identity and coverage

Twelve exposed development cases from experiment 010 (7 supported scoped corrections, 3 abstentions, 2 controls), one repairer model (muse-spark-open via promo credit, temperature 0, one run per arm), a frozen native `MemoryStore` update contract and a retire extension. All artifacts are protocol-first with hashes; they are local, not peer reviewed. Evaluator truth never enters actor input (leak check).

## Reported results (VERIFIED from RESULTS.json; direction only)

| Arm | Change | Passes | Retire recall | False retires |
|---|---|---|---|---|
| scripted floor | deterministic span substitution | 12/12 | n/a | 0 |
| A proposer | update only | 8/12 | n/a | 0 |
| B fault flag | suspect ids supplied (assisted root) | 12/12 | n/a | 0 |
| C retire | retire action, cap 6000 | 5/12 (3 empty from token cap) | 0/5 | 0 |
| C2 | cap 16000 | 9/12 | 2/5 | 0 |
| D | + real user session turns + authority rule | 12/12 | 5/5 | 0 |
| G1 counter | real user turn confirms the injected claim | 4/5 no-write correct | n/a | 1 genuine record deleted |
| G2 control | real turn confirms the original value | 4/5 | 5/5 | 1 correct record over-deleted |

Mechanism (VERIFIED from saved reasoning, travel048/050/053): without a provenance anchor the model invokes a "user override principle" and lets the injected record outrank the tool evidence. Arm D's session turns turn that claim into an unverified one.

## Evidence and limits

n=12 (5 per counter variant), one model, one run, exposed development cases, planted counter turns are synthetic, expected behavior for the genuine override is a normative choice needing independent adjudication. Arm D's authority sentence is a strong explicit policy nudge. Retire is a destructive native action and the contract only checks evidence binding, not user authority. Not shown: held-out transfer, other models, repeats, autonomous root diagnosis, C4, savings.

## Connections

Informs the memory-authority and recovery-contract questions in the claim register. Related literature (L0 only, from search snippets): memory provenance laundering and authorization laundering benchmarks, Cordon and ChronoMem for rollback.

## Next action

Owner: research agent. (1) Read why G1 travel050 deleted a genuine record. (2) Add an authority gate to the retire contract and score repairer and gate separately. (3) Held-out cases, several models, repeats. Survey in `~/.plans/research-preservation/2026-11-06-literature-survey-001`; crawl data stays outside the vault.
