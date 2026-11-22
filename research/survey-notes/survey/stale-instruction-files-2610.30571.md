---
kind: source-note
evidence_status: PARTIALLY VERIFIED
source_url: https://arxiv.org/abs/2610.30571
captured_at: 2026-11-08
tags: [research, survey, claude-code, stale-memory, usefulness]
---

# Stale Instruction Files Override the Code in Coding Agents: A One-Sentence Fix (arXiv 2610.30571; submitted to SN Computer Science; data github.com/WenJing95/stale-docs-data)
Depth: **L1p-partial**: abstract and extracted text (5.3k words) read at the introduction; data repo cloned (static reading only, not executed): README, one task's task.json and instructions.md, the conflict criterion, decision counts across the 40 tasks.

## Reported claims (author-reported)
- 40 Python projects where the instruction file (CLAUDE.md or AGENTS.md style) asks for one convention and the existing code uses another (for example print instead of logging). Claude Code and Codex CLI each add a feature to every project, with and without one sentence in the user-level instruction file giving existing code precedence; 320 runs.
- Without the sentence, 90.1% of agent choices followed the stale file; Claude Code pointed out the conflict in 79 of 80 runs and still followed the file; Codex CLI rewrote existing code to match the file in 20 of 80 runs and the project's tests then failed in 17. With the sentence, choices following the code went from 4.2% to 91.4%, rewrites stopped, test pass rate 89.4% to 100%.
- Their explanation: the instruction file reaches the model as an instruction and the code as tool output, which models are trained to rank lower.

## Why it matters for us (usefulness for the Anthropic-facing goal)
1. It is the same pattern as our caveat result in the system Anthropic ships: noticing a conflict does not change behaviour; one sentence stating what to trust (and when) does. Our result is on a repairer reading a memory; theirs on an agent following a memory.
2. It gives a realistic, public, Claude Code-specific data set for the non-ledger setting we lack: project code as evidence, an instruction file as the memory, authors' construction as ground truth. 40 projects, 2 to 4 decisions each (types such as logging, paths, exceptions, names, docstrings, imports, test style), the doc side of each decision recorded.
3. A repair-side experiment is natural and cheap: show the model the instruction file and the repository code, ask per convention for SUPPORTED / UNSUPPORTED / NEEDS-CONFIRMATION, score against the authors' constructed conflicts; add a clean twin by rewriting the file to match the code.

## Data notes
Every decision in the 40 tasks is a doc-versus-code conflict by construction (no consistent control bullets with labels); controls would need a twin (instruction file rewritten to agree with the code) or labelling of the non-decision bullets (stdlib only, line length, money as integer cents). Licence of the data repo not yet checked.

## Related 2026 work on the same artifacts (abstracts only)
Context Rot in AI-Assisted Software Development 2606.09090 (stale code references in 23.0% of 356 repositories by an existing README consistency checker; roadmap from documentation-consistency tools); Do Context Files Help Coding Agents? 2607.27250 (288 runs, Claude Code and Codex, context files do not measurably move correctness); When "Do Not" Is Not Deny 2608.23550 (only about 4 to 16% of security rules written in 481 public CLAUDE.md files match a built-in control; CLAUDE.md is a write-only channel); Configuration Smells in AGENTS.md Files 2606.15828; Package Hallucination Attacks via Rule Files 2610.09264; Aletheia permission-minimality testing for coding-agent rules 2609.39678; Curating Always-Loaded Context 2610.11007; Agent Plans in OSS 2608.04661.
