# T2/T5 batch C, 2026-11-07 (depth L0+: abstract from local mirror plus README head; code and paper bodies not read)
Found by README keyword search (authorization, delegation, approval, provenance) over the GitHub crawl.

## Loopjacking, 2609.21081 (adithyan-ak/loopjacking)
Human approval that does not bind to what is later executed: representation mismatch before approval (OpenClaw shell-wrapper, 2026.2.23, fixed in .24) and post-approval state substitution (Agno AgentOS 2.5.6 to 3.0.9; LangGraph Agent Server composition 0.7.5 to 0.14.0); OpenAI Agents SDK 0.22.x is a negative control with exact per-call binding. Purposive sample, authors state no prevalence estimate. Relevance (T5/T3): an approval is evidence only if bound to the exact operation; same shape as our evidence-kind rule (a cited record must be the thing it is cited for) and as the misbinding audit. Archive has recorded traces: possible static source of before/after state pairs for a binding check. Author-reported.

## FlowReview, 2610.00371 (yunbeizhang/flowreview, Apache-2.0)
Authorization-paired evaluation: score both blocking the prohibited use and completing the required authorized use. Reviewing combined artifacts cut the denied-commit rate from 86.0% to zero with no loss of authorized supply (author-reported, controlled composition). Finding stated in the abstract: preserving information and lineage alone does not ensure correct permission attribution; object identity and permission must stay connected to execution. Relevance: paired metric matches our recall-plus-abstention scoring; "lineage is not enough" is a caution for any provenance-only claim of ours. The data/ folder may hold labelled instances (UNKNOWN until inspected).

## Dive into Claude Code, 2604.14228 (vila-lab/dive-into-claude-code, 2.2k stars)
Source-level architecture analysis of Claude Code v2.1.88 plus comparison with OpenClaw and Hermes Agent: permission system with seven modes and an ML classifier, five-layer context compaction, MCP/plugins/skills/hooks, subagents, append-oriented session storage; claims 1.6% of the code is decision logic. Secondary analysis by outsiders; accuracy not checked against the product. Relevance: describes the substrate this very research runs on (memory files, compaction as a lossy rewrite of context, append-only sessions as the evidence trail). Compaction as a source of silently dropped constraints is a hypothesis worth a later check (SPECULATION).

## MS-Eval, 2610.22869 (lins-lab/ms-eval, MIT)
Benchmark of main-agent delegation to sub-agents in MCP-heavy work; delegation appropriateness and orchestration utility combined into one index. Author-reported: sub-agent specialization best practice; orchestration raises cost with contingent payoff. Relevance low (delegation efficiency, not authority or repair).

Not read this pass: ACP agent control protocol (chelof100), Prizm temporal authorization consistency (hipvlady), SUDP secret delegation (xhyumiracle), verifiable-clawguard TEE attestation.
