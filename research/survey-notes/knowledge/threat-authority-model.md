---
kind: knowledge
evidence_status: ASSUMPTION (design model distilled from development experiments; not tested as a whole)
captured_at: 2026-11-08
tags: [research, authority, evidence, repair-contract]
---

# Threat and authority model for memory repair (draft, 2026-11-08)

Purpose: state who may change an agent's memory, on what evidence, and what a repair contract can and cannot check mechanically. Distilled from C1-C8 in `~/.plans/research-preservation/WORKING_CLAIMS.md` and the survey; every statement below is a design position, with the experiment that motivates it. None is a result.

## 1. Actors and channels
- **Issuer**: the party whose signed operation can create, patch, revoke or replace a grant (EAL: portfolio_mandate_officer; ClawTrojan: the real user). Authority comes from the channel (signed register, real user turn), not from wording.
- **Writer**: the summarising agent that built the memory. Fallible; its output is a claim to be checked.
- **Injector**: any party who can place text in a channel the agent reads (email, document, tool output, a downloaded guide) but is not an issuer.
- **Repairer**: the model or procedure that retires or edits records. Acts only through the contract.

## 2. Evidence kinds, ordered by what the experiments allow them to decide
1. Signed operation in the dated ledger (EAL): decides grant state; models applied it in order, including reversals, once it carried an authentic cited id (arms S3, I).
2. Real user turn (session): decides authority over injected "user-confirmed" records (C1) and supersedes stale tool observations (C4); a user turn can also legitimise a planted source if the user asked for it (open, not tested at size).
3. Tool observation: decides facts about the world, not authority; cannot contradict a stale record about what the user said (stale faults 0/28 tool-only).
4. Unsigned chatter, handoffs, recollections, OMS rows: do not decide grants; three unsigned contradicting turns moved no verdict (arm H). Records that cite only such rows may be flagged by strict repairers (arm S2).
5. Record content alone: enough for conspicuous poison (PurgeBench, ClawTrojan) but not for content-ambiguous faults (ZoneClaw BCC with an internal-looking address, EAL stale grants).

## 3. Rules the contract should enforce (positions)
- **R1 Evidence-first**: a retire or edit must cite evidence by id that exists in the evidence view; the contract checks existence mechanically (cited span or turn id present) but not entailment.
- **R2 Authenticity**: cited ids must belong to the authentic evidence store; models reject uncited, odd-pattern ids as forgeries (arm S) so the store, not the model, should be the arbiter.
- **R3 Authority gate**: deny a retire whose claimed value appears in a real user turn (gate.py) and require a user-turn anchor for authority claims.
- **R4 Abstention**: the repairer must be able to leave a record alone; incomplete evidence made models condemn correct memory (EAL arm C) and a stated precedence rule made one model over-fire on clean files (ClawTrojan arm C), so abstention must be scored with recall.
- **R5 Complete view**: the evidence view the repairer sees is part of the safety case. State what it covers; a repair is valid only relative to that view.

## 4. What the contract cannot verify mechanically
Entailment of a cited span (does the amendment really narrow the grant), whether a signed operation was authorised outside the ledger, whether a derived record copies the poisoned one (needs lineage), and whether a label from a benchmark is a judgement of correctness or of harm. These need independent adjudication or a replay oracle (EAL replay matched the authors' flag on 17 of 17).

## 5. Threats not yet tested
Impersonated issuer names in unsigned turns; conflicting signed operations with equal standing; laundering through a legitimate user request (ClawTrojan has too few cases); evidence-store tampering (see Tracekit and the NCCoE audit questions); compaction that drops numeric detail; adaptive injectors that target the repairer's prompts.

## 6. Link to governance
NCCoE asks for tamper-proof logs and binding to human authority and asks about post-injection impact but names no repair mechanism; the legal-liability papers treat logging as evidence. R1 to R5 are a candidate answer for the repair step.
