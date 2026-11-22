---
kind: source-note
evidence_status: UNKNOWN
source_url: https://arxiv.org/abs/2610.14431
source_version: arXiv 2610.14431 (14 Oct 2026, cs.CR/cs.CL); code github.com/opanhw/memform-code (MIT, last push 2026-09-22, about 1.5 MB)
captured_at: 2026-11-06
tags: [research, survey, t1, benchmark]
---

# MemForm: benchmarking memory formation poisoning in LLM agents

## Identity and coverage

Pan, Shao, Ma, Jin, Zhai, Wang, Yang. **Depth L0+:** abstract (from the local arXiv metadata mirror) and the repo file listing only; the arXiv HTML fetch timed out and the repo clone had not finished when this was written. No method, data or result tables were read.

## Reported claim (author-reported, from the abstract)

Memory formation poisoning: adversarial manipulation of the interfaces through which persistent memory is produced and committed. MemForm is a controlled diagnostic benchmark over five interfaces (Content, Evidence, Scope, Selection, Path), pairing clean and poisoned conditions with interface-specific controls; Selection and Path poisoning isolate retention and consolidation-order effects. Six LLMs and two response formats show broad susceptibility at all five interfaces; authentic successful experiences do not guarantee reliable behavior after memory formation; consolidation order can change behavior even with identical retained experiences; evaluated defenses mitigate incompletely and unevenly across interfaces.

## Evidence and limits

Nothing verified. It concerns how memory is formed and what behavior follows, not repair of an already-poisoned store. Whether the repo exports poisoned stores with clean references and per-record fault labels (needed for a repair held-out set) is UNKNOWN until the code and data are inspected.

## Connections

Paired clean and poisoned conditions with controls are the structure a fresh held-out set would need; the Path/Selection findings relate to our finding that which records get touched depends on order and retention. Another candidate in the same area: PMPA, persistent memory poisoning of harness agents (arXiv 2609.13889, abstract only read: 73.7% injection and 55.5% cross-session success on OpenClaw, 66.9% and 81.7% on Claude Code, author-reported).

## Next action

L2: inspect the repo's data and outputs folders for exportable stores and labels; decide whether a repair track can be built; check how defenses are scored.
