# Governance primary sources and legal-liability papers (read 2026-11-07)

Depth labels: **L1p-summary** = fetched page summarised by a small model (not read line by line, may omit text); **L1p** = full text extracted with pdftotext and key passages read by me; secondary law-firm write-ups were NOT used as evidence.

## NIST CAISI AI Agent Standards Initiative (L1p-summary)
Source: https://www.nist.gov/node/1906621 (announced 2026-02-17, page updated 02-18).
- Three pillars: industry-led standards, open-source protocols, research on agent security and identity.
- Public input: CAISI RFI on agent security (due 9 Mar), ITL concept paper on agent identity and authorization (due 2 Apr), listening sessions from April.
- The page itself says nothing on rollback or oversight and gives no technical controls. UNKNOWN: whether follow-on drafts exist (secondary sources describe an NCCoE paper proposing OAuth/OIDC reuse; not verified against the primary).
- Relevance: identity/authorization = who may issue an instruction; our authority gate and provenance anchor address who may instruct a repair. Nothing here covers the repair/evidence side.

## Singapore IMDA Model AI Governance Framework for Agentic AI (L1p-summary of the MDDI release)
Source: https://www.mddi.gov.sg/newsroom/singapore-launches-new-model-ai-governance-framework-for-agentic-ai--/ (2026-01-22, voluntary, "living document").
- Four dimensions: bound risk upfront, meaningful human accountability (approval checkpoints), technical controls across lifecycle (baseline testing, whitelisted services), end-user responsibility. Names automation bias.
- Testing guidelines for agentic apps announced as under development. The release does not address monitoring or recovery explicitly. The full framework PDF was NOT read (UNKNOWN).

## EU AI Act Art. 72 post-market monitoring (L1p-summary of a legal-text mirror)
Source: https://www.springlex.eu/en/packages/ai-act/ai-act-regulation/article-72/
- Providers must run a documented post-market system that actively collects and analyses performance data over the lifetime, including interactions with other AI systems where relevant; plan is part of Annex IV documentation; Commission template due 2 Sep 2027.
- The mirror notes paragraph 3 was replaced by Regulation (EU) 2026/1744, so date and wording need checking against the Official Journal. Article 14 text was not fetched from a primary source (only secondary summaries seen): UNKNOWN. Nothing in Art. 72 mentions agents; applying it to agents is interpretation.

## Papers read from full text (L1p)
- 2606.00518 Yao, interaction-based agentic tort liability. Proposes four architectural commitments, including constraint verification gates before irreversible actions and **forensic logging**: tamper-evident records of prompts, tool calls, approvals, permission scopes, grounding events; missing or self-serving logs are evidence of defective design and can justify adverse inference. Treats a one-time permission as weak for long-lived agents; wants runtime grounding that can reconstruct "when delegation became drift". Legal scholarship, no experiments.
- 2602.17932 Mukherjee and Chang, Operational Agency (OA) and Operational Agency Graph. Ex post evidentiary framework mapping causal interactions among developers, deployers, users and AI; safety architecture as proxy for standard of care. Read abstract, structure and evidence passages only (30k words; not all). Assumes traceable provenance between human instruction and conduct; does not supply a mechanism.
- 2607.00941 Evidentiary-adequacy criterion for agentic oversight (L1p, abstract and intro): a record that cannot answer the operative oversight determination cannot evidence effective oversight; a supervisory record is evidence input toward Art. 14 and 26, not discharge of duties. Conditional legal claim by its own framing.

## Mapping to our evidence (hypotheses, not findings)
1. Legal demand: logs must reconstruct who authorized what (2606.00518, 2607.00941). Our result that stale faults were unfixable (0/28) until user-turn evidence was admitted is the same point at repair level: the record kind must be able to answer the determination. PARTIALLY VERIFIED (our run; governance side is argument).
2. Authority: injected "user-confirmed" records beat repairers unless real user turns plus a precedence rule are supplied; a governance regime with logged user turns makes that anchor available. ASSUMPTION that deployments retain such turns in a form a repairer can cite.
3. Gap: none of these sources specify how a recovery action (retire, edit) should be justified and logged. That is where a cited-evidence contract could contribute. SPECULATION until tested against a governance-derived requirement list.

## NCCoE concept paper: Accelerating the Adoption of Software and AI Agent Identity and Authorization (L1p: full text extracted with pdftotext, 3,030 words, key sections read; added 2026-11-08)
Source: nccoe.nist.gov concept paper PDF (Feb 2026; authors NIST; comment period closed 2 Apr 2026; a later project page reports a comment summary and rolling review).
- Scope: applying identity standards (OAuth/OIDC/SCIM-style) to software and AI agents; six question groups, including auditing and non-repudiation and prompt-injection prevention and mitigation.
- Auditing and non-repudiation questions (read): "How can we ensure that agents log their actions and intent in a tamper-proof and verifiable manner?"; "How do we ensure non-repudiation for agent actions and binding back to human authority." Prompt injection group asks what controls help prevent direct and indirect injections and what controls "minimize the impact" after injection occurs.
- Logging and Transparency focus bullet links agent and system actions to the human authority behind them. Human-in-the-loop approval appears for escalation.
- Not found in the text (keyword search): memory, rollback, recovery after compromise. So the primary document asks for tamper-proof logs and binding to human authority, and asks about post-injection impact, but names no repair mechanism for corrupted agent state.
Relevance: this is the governance statement of the evidence-view requirement our EAL results isolate (a repairer can only be as right as the verifiable record of who authorized what), and it confirms the gap: recovery of already corrupted state is unspecified. Tamper-evident audit systems (Tracekit, batch E) are an engineering response.
