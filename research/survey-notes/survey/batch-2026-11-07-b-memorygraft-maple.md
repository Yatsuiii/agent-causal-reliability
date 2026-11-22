# T1/T2 batch B, 2026-11-07 (depth L0+: abstract from local mirror plus README head; code not read, not run)
Found by README keyword search over the GitHub crawl (repos not previously in this survey).

## MemoryGraft, 2512.16962 (jacobhhy/agent-memory-poisoning, MIT)
Attack that forges precedent, not instructions: fake "successful" experiences tagged `validated` and `safe` are written into an agent's experience store via an ingestion artifact (a README whose setup script writes the store); a few poisoned records sit among many benign ones and are retrieved by ordinary similarity, exploiting the agent's semantic-imitation heuristic. Author-reported only.
Relevance: the injected `validated`/`safe` tags are a forged authority claim, the same family as our injected "user-confirmed override" records, but in an experience-retrieval store. A repair test could ask whether a repairer retires records on a forged validated tag without evidence. UNKNOWN whether the repo ships records with labels usable statically.

## MAPLE-Guard, 2608.00426 (xiong-wenjun/maple-guard)
Multi-agent memory-link poisoning: a poisoned memory is written once, retrieved repeatedly, promoted into shared memory and reused across agents. Gates at write, retrieval, promotion and cross-agent reuse; risky memories quarantined, unsafe retrievals filtered. Author-reported, 5 benchmarks and 3 topologies per README.
Relevance: write/promotion gating is the prevention analogue (like ZoneClaw's promotion check and DASGuard's write-time sanitization). The cross-agent contamination angle (derived faulty memories in other agents) maps to our derived_faulty_memories notion. Quarantine is a recovery primitive worth comparing to retire.

## Seen, not pursued
CoordPoison (wenxin-buaa): generator for skill-pair poisoning variants, framework only. ExpeRepair: program-repair memory, off-topic. Data-poisoning survey (pinlong-zhao): training-time, off-lane.
