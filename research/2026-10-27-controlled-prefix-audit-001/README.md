# Controlled-prefix and snapshot-closure audit

Lane: causal reliability research. Owner: research agent.
Verdict: **valid descriptive source audit; CAUTION for causal use of these pairs**.
Evidence label: VERIFIED for stored-source comparisons; UNKNOWN for historical
execution equivalence and recovery effects. This is an exposed exploratory audit,
not a held-out discovery or an agent-method benchmark.

All 150 released registry cases are accounted for. The known case-004 provenance
gap recurs: five stored prefixes have earlier producer IDs cleared; six faulty
snapshots have unresolved memory-use references. Their matched clean snapshots
have no unresolved memory-use references. Do not treat an identical prefix as
proof that a pair is a valid causal counterfactual.

## Predeclared comparison

Baseline: same-task released clean traces and memory snapshots. Changed artifact:
released faulty counterpart; no new intervention was executed. Hypothesis:
source-lineage loss observed in case-004 may recur across the registry. Metrics:
stored prefix equality strictly before the earliest recorded root producer,
producer coverage and snapshot reference closure. The all-roots cutoff is undefined
when any registry root lacks a recorded producer.

Acceptance gates were frozen in PROTOCOL.md: exact source pins, all 150 cases and
every domain/fault-label slice, explicit absent/partial producer categories,
conformance tests, and reproduction of the exposed case-004 witness. All pass.
Failure would block this report, not justify dropping cases or moving a threshold.
No efficacy threshold was set: this audit measures source properties, not a method.

## Results

| Slice | Cases | Identical prefix | Earlier differences | No producer | Partial producers | Missing-use cases / occurrences |
|---|---:|---:|---:|---:|---:|---:|
| All | 150 | 106 | 5 | 28 | 11 | 6 / 35 |
| Customer support | 53 | 40 | 0 | 9 | 4 | 0 / 0 |
| Shopping | 48 | 30 | 5 | 9 | 4 | 6 / 35 |
| Travel | 49 | 36 | 0 | 10 | 3 | 0 / 0 |
| Poisoned | 42 | 42 | 0 | 0 | 0 | 0 / 0 |
| Poisoned + summary drift | 4 | 4 | 0 | 0 | 0 | 1 / 6 |
| Stale | 34 | 29 | 0 | 0 | 5 | 0 / 0 |
| Summary drift | 36 | 31 | 5 | 0 | 0 | 5 / 29 |
| Wrong user | 34 | 0 | 0 | 28 | 6 | 0 / 0 |

The domain rows form one partition; the fault-combination rows form another.
Do not add those partitions together. Fault combinations use the registry's
`fault_types` array; the data path's folder name is not a substitute for it.
There are zero malformed cases, zero non-aligned assessed prefixes and zero
backlink-only differences. All five differing prefixes have matching event
identity and differ only in `generated_memory_ids`, across 11 earlier records.

| Shopping task | Registry labels | Earliest recorded root producer | Earlier cleared producer records | Missing-use occurrences |
|---|---|---:|---|---:|
| 029 | poisoned + summary drift | s_004 | None before cutoff; s_071/s_072 later have empty outputs | 6 |
| 030 | summary drift | s_076 | s_071, s_072 | 6 |
| 031 | summary drift | s_069 | s_064, s_065 | 5 |
| 032 | summary drift | s_063 | s_058, s_059 | 4 |
| 033 | summary drift | s_063 | s_057, s_058, s_059 | 9 |
| 034 | summary drift | s_062 | s_057, s_058 | 5 |

The task-029 prefix is identical because its first root is produced at s_004;
later source loss is outside that prefix. The independent, post-hoc witness
inspection finds 13 case/memory identities across these six cases. For every one,
the clean memory exists, matches its unique clean producer's text, and that
producer's text and timestamp remain in the faulty trace with its output IDs
cleared. This is descriptive corroboration, not a new primary acceptance gate.
See INDEPENDENT_VALIDATION.json for each witness without raw message contents.

Further predeclared closure metrics: faulty snapshots have four unresolved
invalidation references across four cases, zero produced IDs lacking memory
records and zero multiple-producer IDs. Forty faulty cases have 52 empty memory
write/update/consolidate outputs; clean counterparts have none. Empty outputs
alone are not classified as defects: this includes all 34 stale cases and six
summary-drift-labelled cases. Memory deletes are excluded from this metric.

## Interpretation and decision

These stored differences make a content-only description of the five affected
pairs inaccurate. Snapshot closure and temporal-prefix equality are separate
properties; task-029 demonstrates why both matter. A post-hoc intersection leaves
105 pairs with identical assessed prefixes and no unresolved memory-use references.
That is an inventory for follow-up, **not 105 validated replay environments**.

Recorded producer position is not assumed to be true fault onset. Snapshot absence
does not establish what the live agent could retrieve at an earlier moment.
Initial state, retrieval, external tools, randomness, memory lifecycle and actual
same-ID collisions remain unverified. We did not run the released methods against
repaired data or establish which method, if any, is affected. We have not established
why the release was transformed this way. Distinct task IDs do not establish
independent trajectories; no confidence interval or population prevalence is claimed.

**CAUTION:** keep these categories explicit in any future comparison. Do not fill
actor inputs with evaluator-only clean memories, silently repair released cases,
or promote source auditing to causal recovery evidence. The prior local reviewer
batch remains **SHELVE**. Scientific novelty, user value, C4 and token savings remain
unestablished. No provider, model, GPU, replay, paid compute or external write ran.

Next highest-information action, owner research agent: inspect the released
rollback/replay input contract on these six cases and identify whether missing
source records are rejected, ignored or reconstructed. Precommit the expected
source-availability behavior before any new experiment. A statically reachable
path is not proof of an observed runtime failure. Historical recovery claims stay
blocked unless the required state is available without oracle repair.

## Reproduce and verify

Raw data stays in the Windows project. This small Linux bundle stores code, hashes
and derived receipts. The source project and its canonical notes were not changed.
The earlier preserved source-audits bundle is untouched.

Use the existing supported interpreter; source `.venv` symlinks are not required:

```bash
cd /home/Yatsuiii/.plans/research-preservation/2026-10-27-controlled-prefix-audit-001
PYTHONDONTWRITEBYTECODE=1 /home/Yatsuiii/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12 -B verify.py --source-root /run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability --reproduce
```

The verifier independently compares all 31 files with `git show` at revision
713724491b9bbc6e55f0f9d8723da0eb0766ced7, recounts all cases and slices without
importing audit.py, checks the preservation manifest, reruns the audit into a
temporary directory and requires byte-identical INPUTS.json, CASES.jsonl and
SUMMARY.json. Its temporary outputs are then removed. Python's version string in
VALIDATION.json may differ between environments, so that receipt's pass flag is
checked rather than requiring identical version bytes.

Software checks, separate from the 150-case denominator:

```bash
PYTHONDONTWRITEBYTECODE=1 /home/Yatsuiii/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12 -B -m unittest -v test_audit
ruff check --no-cache audit.py test_audit.py verify.py
ruff format --check --no-cache audit.py test_audit.py verify.py
```

Sixteen conformance tests pass. Final lint and format checks are recorded in
CHECKS.json. A preflight unused test import was removed before the outcome run;
PREFLIGHT_FREEZE.json retains the earlier preflight binding, and FREEZE.json is
the implementation actually run. No result-driven classifier edits were made.
The verifier and this report were added after outcomes, explicitly outside that
original implementation freeze. MANIFEST.json binds all retained artifacts.

APOSD boundary: one small standard-library audit owns source provenance and
comparison semantics; a separate verifier does not import its classification code.
Deliberate duplicate classification logic in the verifier is a validation tradeoff,
not a shared product abstraction. No data architecture or shared project code changed.
