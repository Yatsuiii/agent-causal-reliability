# Pinned caller/state semantics

The following source files are covered by this artifact's pins. This inspection
follows the frozen two-mode result; it does not change any corpus status or metric.

- agent/memory_store.py, find_relevant_memories: first filters status==active, then
  attempts embeddings, with recency fallback on exceptions. Native fixture runs
  this exact method with a local embedding failure. No original ranking is reproduced.
- agent/react_agent.py, run: obtains used_memories through that method and logs
  their actual IDs as memory_read.used_ids. Historical claim/final_answer citations
  are distinct and remain outside the new current-read checker.
- methods/ours/rollback_executor.py, _reduce_agent_state: loads pretrace records,
  forces generated records active as their production steps are applied, then
  applies recorded lifecycle changes. This is the prefix view used by earlier
  availability/assisted-readback work, not an implicit fault-snapshot reload.
- eval/run_recurrence_probe.py, RuntimeAdapter.execute(mode=fresh_memory): loads
  active_memories from a supplied repaired-memory file into a fresh store and runs
  a new probe. This explicitly supports snapshot-based fresh-turn evaluation;
  it does not reconstruct the original historical cutoff.
- agent/run_agent.py, respond_faulty_session: expects the seeded store **at the
  injection point**, cut_steps and replay_start_turn, then resumes session_turns.
  Its batch caller reads session_turns_to_run/replay_start_turn from faulty_sessions
  and nested memories/cut_steps from their separate records. A flat final memory/
  trace pair is not automatically that boundary package.

The controlled registry's inspected files include per-domain tasks_full_session
and flat faulty memory/trace records. We have not obtained an independently
verified injection-time state/event package for these40 cases. last_modified_by=
injected_fault_script marks provenance, not a sufficient activation schedule.
Do not infer the schedule from whichever state interpretation makes a row pass.

The new guard therefore requires an explicit mode and certifies only requested-ID
visibility. Full historical replay remains UNASSESSED in both modes. A future
experiment may explicitly use the provided snapshot for a fresh probe, or provide
a verified injection boundary for replay; those are different experiments.

Concrete opposite-direction witnesses:
- All10 stale cases: prefix operations retire the requested planted root, whereas
  the provided injection snapshot marks it active. Task019 native active-pool sets
  are4(prefix) versus5(snapshot); only the snapshot set matches the recorded read.
- Task009: prefix read IDs are visible, but supplied snapshot marks m_011/m_012
  superseded and contains later-produced m_013.
- Task033: prefix read IDs are visible, but supplied snapshot marks m_f005
  superseded and contains later-produced m_006.
- Task008: requested IDs are visible under both views, but the snapshot additionally
  includes later-produced m_008/m_009. Passing read-ID visibility is not historical
  no-future-information certification.

Task003, the admitted model study, has visible requested IDs under both modes.
This does not retroactively certify full historical replay, but there is no new
read-visibility rejection of that scoped constructed-state experiment.
