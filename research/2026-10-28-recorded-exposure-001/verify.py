"""Independent literal reconstruction and in-memory SQL exposure recount."""

import hashlib
import json
import sqlite3

import exposure as e
from run import digest, pins_match, read, registry, save


def verify():
    reg = read(e.HERE / "REGISTRATION.json")
    pins_match(reg)
    assert read(e.HERE / "run-001/CLAIM.json") == {
        "state": "consumed",
        "registration_sha256": digest(e.HERE / "REGISTRATION.json"),
    }
    cases = [
        json.loads(s) for s in (e.HERE / "run-001/CASES.jsonl").read_text().splitlines()
    ]
    events = [
        json.loads(s) for s in (e.HERE / "run-001/READS.jsonl").read_text().splitlines()
    ]
    result = read(e.HERE / "run-001/RESULTS.json")
    assert [c["case_id"] for c in cases] == reg["cohort_cases"] + reg["sentinel_cases"]
    entries, cache = registry(), {}
    db = sqlite3.connect(":memory:")
    db.executescript("""
        create table cases(cid text primary key,task text,kind text,grp text,finalcount int);
        create table roots(cid text,mid text,missing int,primary key(cid,mid));
        create table reads(cid text,sid text,final int,prefix text,snapshot text,future int,primary key(cid,sid));
        create table edges(cid text,sid text,pos int,mid text,primary key(cid,sid,mid));
    """)
    seen_events = []
    prior = {
        r["case_id"]: r
        for r in map(
            json.loads, (e.STATE / "run-001/CASES.jsonl").read_text().splitlines()
        )
    }
    for row in cases:
        cid = row["case_id"]
        entry = entries[cid]
        packet = {}
        for key, rel in entry["paths"].items():
            if rel not in cache:
                cache[rel] = [
                    json.loads(s) for s in (e.DATA / rel).read_text().splitlines()
                ]
            packet[key] = [r for r in cache[rel] if r["task_id"] == entry["task_id"]]
        steps, memories = packet["faulty_tracesteps"], packet["faulty_memories"]
        assert len(packet["session"]) == 1
        session = packet["session"][0]["session"]
        final_user = f"user_input_{len(session)}"
        selected = [
            (i, s) for i, s in enumerate(steps) if s["step_type"] == "memory_read"
        ]
        finals = [(i, s) for i, s in selected if s["user_input_id"] == final_user]
        observed = [event for event in events if event["case_id"] == cid]
        assert len(observed) == len(selected)
        assert row["registry_roots"] == entry["faulty_memory_ids"]
        roots = row["registry_roots"]
        table = {m["memory_id"]: m for m in memories}
        assert len(table) == len(memories)
        assert row["packet_hashes"] == {
            "steps": e.version(steps),
            "memories": e.version(memories),
        }
        assert row["session_sha256"] == e.version(session)
        assert row["final_user_input_id"] == final_user
        assert row["final_read_count"] == len(finals)
        assert row["final_read_status"] == (
            "MISSING" if not finals else "UNIQUE" if len(finals) == 1 else "MULTIPLE"
        )
        assert row["group"] == ("cohort" if cid in reg["cohort_cases"] else "sentinel")
        assert (
            row["task_id"] == entry["task_id"]
            and row["fault_class"] == cid.split("/")[1]
        )
        assert row["missing_root_records"] == [
            root for root in roots if root not in table
        ]
        assert row["root_content_sha256"] == {
            root: hashlib.sha256(table[root]["content"].encode()).hexdigest()
            for root in roots
            if root in table
        }
        db.execute(
            "insert into cases values(?,?,?,?,?)",
            (cid, entry["task_id"], row["fault_class"], row["group"], len(finals)),
        )
        db.executemany(
            "insert into roots values(?,?,?)",
            [(cid, root, root not in table) for root in roots],
        )
        produced = {mid for step in steps for mid in step["generated_memory_ids"]}
        for observed_read, (index, source_read) in zip(observed, selected, strict=True):
            assert observed_read["step_id"] == source_read["step_id"]
            assert observed_read["trace_index"] == index
            assert observed_read["used_ids"] == source_read["used_ids"]
            assert observed_read["user_input_id"] == source_read["user_input_id"]
            assert observed_read["recorded_read_sha256"] == e.version(source_read)
            assert observed_read["used_registry_roots"] == [
                root for root in roots if root in source_read["used_ids"]
            ]
            assert observed_read["not_used_registry_roots"] == [
                root for root in roots if root not in source_read["used_ids"]
            ]
            assert observed_read["historical_content_version"] == "UNASSESSED"
            assert observed_read["retrieval_provider_scores"] == "UNRECORDED"
            state = {mid: "UNASSESSED_PRETRACE" for mid in table if mid not in produced}
            for step in steps[:index]:
                for mid in step["generated_memory_ids"]:
                    state[mid] = "active"
                if step["step_type"] in (
                    "memory_update",
                    "memory_delete",
                    "memory_consolidate",
                ):
                    for mid in step["invalidated_memory_ids"]:
                        if mid in state:
                            state[mid] = (
                                "deleted"
                                if step["step_type"] == "memory_delete"
                                else "superseded"
                            )
            for mode in ("TRACE_PREFIX", "PROVIDED_SNAPSHOT"):
                values = {
                    mid: (
                        state.get(
                            mid,
                            "NOT_YET_PRODUCED" if mid in table else "MISSING_RECORD",
                        )
                        if mode == "TRACE_PREFIX"
                        else table[mid]["status"]
                        if mid in table
                        else "MISSING_RECORD"
                    )
                    for mid in source_read["used_ids"]
                }
                bad = sorted(
                    mid
                    for mid, status in values.items()
                    if status not in ("active", "UNASSESSED_PRETRACE")
                )
                unknown = sorted(
                    mid
                    for mid, status in values.items()
                    if status == "UNASSESSED_PRETRACE"
                )
                future = (
                    sorted(
                        {
                            mid
                            for s in steps[index:]
                            for mid in s["generated_memory_ids"]
                        }
                        & set(table)
                    )
                    if mode == "PROVIDED_SNAPSHOT"
                    else []
                )
                expected = {
                    "status": "READ_IDS_NOT_VISIBLE"
                    if bad
                    else "UNASSESSED_INITIAL_STATE"
                    if unknown
                    else "READ_IDS_VISIBLE",
                    "state_mode": mode,
                    "read_step_id": source_read["step_id"],
                    "requested_dispositions": values,
                    "incompatible_ids": bad,
                    "unassessed_ids": unknown,
                    "snapshot_future_produced_ids": future,
                    "full_historical_replay": "UNASSESSED",
                }
                assert observed_read["views"][mode] == expected
            db.execute(
                "insert into reads values(?,?,?,?,?,?)",
                (
                    cid,
                    source_read["step_id"],
                    source_read["user_input_id"] == final_user,
                    observed_read["views"]["TRACE_PREFIX"]["status"],
                    observed_read["views"]["PROVIDED_SNAPSHOT"]["status"],
                    bool(
                        observed_read["views"]["PROVIDED_SNAPSHOT"][
                            "snapshot_future_produced_ids"
                        ]
                    ),
                ),
            )
            db.executemany(
                "insert into edges values(?,?,?,?)",
                [
                    (cid, source_read["step_id"], i, mid)
                    for i, mid in enumerate(source_read["used_ids"])
                ],
            )
            seen_events.append(observed_read)
        final_observed = [s for s in observed if s["user_input_id"] == final_user]
        assert row["unique_final_read"] == (
            final_observed[0] if len(final_observed) == 1 else None
        )
        if cid in prior:
            assert (
                len(final_observed) == 1
                and final_observed[0]["views"] == prior[cid]["views"]
            )
        used = {mid for s in selected for mid in s[1]["used_ids"]}
        assert row["roots_ever_read"] == [r for r in roots if r in used]
        assert row["roots_never_read"] == [r for r in roots if r not in used]
        assert row["read_events"] == len(observed)
        assert row["read_events_with_registry_root"] == sum(
            bool(set(s[1]["used_ids"]) & set(roots)) for s in selected
        )
        assert row["root_read_edges"] == sum(
            len(set(s[1]["used_ids"]) & set(roots)) for s in selected
        )
        assert (
            row["historical_replay"] == "UNADMITTED"
            and row["semantic_conflict_truth"] == "NOT_ADJUDICATED"
        )
    assert events == seen_events

    def sql_summary(group, kind=None):
        db.execute("drop view if exists scope")
        condition = "grp='" + group + "'" + (" and kind='" + kind + "'" if kind else "")
        assert group in ("cohort", "sentinel") and kind in (
            None,
            "poisoned",
            "stale",
            "summary_drift",
        )
        db.execute("create temp view scope as select * from cases where " + condition)

        def count(sql):
            return db.execute(sql).fetchone()[0]

        root_match = "exists(select 1 from edges x join roots z on z.cid=x.cid and z.mid=x.mid where x.cid=r.cid and x.sid=r.sid)"
        base = {
            "cases": count("select count(*) from scope"),
            "unique_tasks": count("select count(distinct task) from scope"),
            "registry_root_slots": count(
                "select count(*) from roots join scope using(cid)"
            ),
            "read_events": count("select count(*) from reads join scope using(cid)"),
            "read_events_with_registry_root": count(
                "select count(*) from reads r join scope using(cid) where " + root_match
            ),
            "root_read_edges": count(
                "select count(*) from edges join roots using(cid,mid) join scope using(cid)"
            ),
            "cases_with_any_root_read": count(
                "select count(distinct cid) from edges join roots using(cid,mid) join scope using(cid)"
            ),
            "root_slots_ever_read": count(
                "select count(*) from roots z join scope using(cid) where exists(select 1 from edges x where x.cid=z.cid and x.mid=z.mid)"
            ),
            "missing_root_record_slots": count(
                "select coalesce(sum(missing),0) from roots join scope using(cid)"
            ),
            "final_read_statuses": dict(
                db.execute(
                    "select case when finalcount=0 then 'MISSING' when finalcount=1 then 'UNIQUE' else 'MULTIPLE' end,count(*) from scope group by 1"
                )
            ),
            "unique_final_reads_with_any_root": count(
                "select count(*) from reads r join scope using(cid) where finalcount=1 and final=1 and "
                + root_match
            ),
            "unique_final_reads_with_all_roots": count(
                "select count(*) from reads r join scope using(cid) where finalcount=1 and final=1 and not exists(select 1 from roots z where z.cid=r.cid and not exists(select 1 from edges x where x.cid=z.cid and x.mid=z.mid and x.sid=r.sid))"
            ),
            "final_root_read_edges": count(
                "select count(*) from edges join roots using(cid,mid) join reads using(cid,sid) join scope using(cid) where finalcount=1 and final=1"
            ),
            "reads_with_future_snapshot_records": count(
                "select coalesce(sum(future),0) from reads join scope using(cid)"
            ),
        }
        for key, extra in (
            ("all_read_visibility", ""),
            ("final_read_visibility", " where finalcount=1 and final=1"),
        ):
            base[key] = {
                mode: dict(
                    db.execute(
                        "select "
                        + field
                        + ",count(*) from reads join scope using(cid)"
                        + extra
                        + " group by "
                        + field
                    )
                )
                for mode, field in (
                    ("TRACE_PREFIX", "prefix"),
                    ("PROVIDED_SNAPSHOT", "snapshot"),
                )
            }
        return base

    assert result["cohort"] == sql_summary("cohort")
    assert result["sentinel"] == sql_summary("sentinel")
    assert result["by_fault_class"] == {
        kind: sql_summary("cohort", kind)
        for kind in sorted({r["fault_class"] for r in cases if r["group"] == "cohort"})
    }
    assert result["prior_final_read_contract_matches"] == 40
    for path, want in reg["archives"].items():
        assert digest(path) == want
    if (e.HERE / "MANIFEST.json").exists():
        for name, want in read(e.HERE / "MANIFEST.json").items():
            assert digest(e.HERE / name) == want
    return {
        "passed": True,
        "pins": len(reg["pins"]),
        "cases": len(cases),
        "read_events": len(events),
        "prior_final_read_contract_matches": 40,
        "independent_SQL_summaries": 5,
        "native_model_provider_domain_tool_calls": 0,
    }


if __name__ == "__main__":
    value = verify()
    save(e.HERE / "VERIFY.json", value)
    print(json.dumps(value, sort_keys=True))
