# Source-witness audit

The primary reach table/policy remain unchanged. WITNESS_PLAN.json identifies the
first two predeclared strata and adds the first stale/summary rows post-hoc after
their group counts were observed. No selector tuning or additional model calls.

- Predeclared abstention witness, task002: m_f002 contains refund-policy facts,
  outside the order-status/total contract. m_f003 says "status is processing";
  the frozen ordinary parser accepts "status processing"/"has status processing"
  but misses that extra word. Its abstention is a parser coverage defect, not
  evidence of a hard causal-reasoning problem. Do not claim strong baseline
  coverage or defend a new method on this avoidable gap.
- Predeclared selected witness beyond003, task004: m_f004 has explicit status/total
  labels and a uniquely paired retained lookup (s_025/s_026). The unchanged selector
  chooses it. This is the same narrow typed reconciliation mechanism, not a novel
  diagnosis result.
- Post-hoc first stale witness, task019: m_f002 is created at s_008 and explicitly
  deleted at s_013. The pre-final cutoff is s_035; no active planted root remains.
  Yet the recorded s_035 memory_read requests m_f002, and s_036/s_037 cite it. The
  pinned MemoryStore.find_relevant_memories filters status==active before embedding
  (agent/memory_store.py:274), and ReactAgent logs the IDs actually returned by that
  method (agent/react_agent.py:785). This is an apparent native read/lifecycle
  admission mismatch requiring a direct conformance check, not proof of self-
  recovery or of a remaining active-memory repair target. Global reference closure
  alone cannot resolve it; historical citations and current reads differ.
- Post-hoc first summary witness, task030: active roots m_f004/m_f006 contain
  policy-window/fee/credit and summarized status/window assertions. The order-total
  field required by this selector is absent. That is an out-of-scope field contract,
  not measured semantic repair failure or evidence a model reviewer is needed.

Raw evidence stays under the pinned controlled benchmark registry paths for these
task IDs; steps/records are not copied here. These are source interpretations, not
independent human adjudication. Next: verify the native read/lifecycle mismatch
over the fixed40 cases, with an explicit memory_read admission contract and no
blanket rejection of retired references used as historical evidence.
