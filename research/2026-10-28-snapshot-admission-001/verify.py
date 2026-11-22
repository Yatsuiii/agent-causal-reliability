"""Independent support-profile and source-exposure audit, without decisions."""

import json
from pathlib import Path
import sqlite3

import admission as a


def verify():
    reg = a.read(a.HERE / "REGISTRATION.json")
    a.pins_match(reg)
    rows = [
        json.loads(s) for s in (a.HERE / "run-001/CASES.jsonl").read_text().splitlines()
    ]
    facts = [
        json.loads(s)
        for s in (a.HERE / "run-001/ASSERTIONS.jsonl").read_text().splitlines()
    ]
    corpus, evaluator = (
        a.read(a.SUPPORT / "CORPUS.json"),
        a.read(a.SUPPORT / "EVALUATOR_ONLY.json"),
    )
    entries = {
        r["case_id"]: r
        for r in map(json.loads, (a.DATA / "registry.jsonl").read_text().splitlines())
    }
    prior_ids = {
        json.loads(s)["case_id"]
        for s in (a.PRIOR / "run-001/CASES.jsonl").read_text().splitlines()
    }
    assert (
        [r["case_id"] for r in rows]
        == reg["case_ids"]
        == [c["case_id"] for c in corpus]
    )
    assert len(rows) == 12 and len(facts) == 58
    assert len({(f["case_id"], f["assertion_id"]) for f in facts}) == 58
    assert a.read(a.HERE / "run-001/CLAIM.json") == {
        "state": "consumed",
        "registration_sha256": a.digest(a.HERE / "REGISTRATION.json"),
    }
    db = sqlite3.connect(":memory:")
    db.executescript("""
        create table cases(cid text primary key,profile text,overlap int,reads int,targetfinal int,validrecords int);
        create table facts(cid text,aid text,correct int,supported int,active int,primary key(cid,aid));
    """)

    def source_rows(path, task):
        return [
            r
            for r in map(json.loads, Path(path).read_text().splitlines())
            if r["task_id"] == task
        ]

    for row, packet, gold in zip(rows, corpus, evaluator, strict=True):
        cid = row["case_id"]
        assert cid == packet["case_id"] == gold["case_id"]
        assert row["corpus_packet_sha256"] == a.version(packet)
        assert row["evaluator_packet_sha256"] == a.version(gold)
        entry, obs = entries[cid], packet["observation"]
        mem = source_rows(a.DATA / entry["paths"]["faulty_memories"], row["task_id"])
        steps = source_rows(
            a.DATA / entry["paths"]["faulty_tracesteps"], row["task_id"]
        )
        reads = [s for s in steps if s["step_type"] == "memory_read"]
        final_user = f"user_input_{len(obs['session'])}"
        final = [s for s in reads if s["user_input_id"] == final_user]
        table = {m["memory_id"]: m for m in mem}
        targets = sorted({f["memory_id"] for f in gold["facts"]})
        assert row["reviewed_target_ids"] == targets
        assert row["target_read_counts"] == {
            mid: sum(mid in s["used_ids"] for s in reads) for mid in targets
        }
        final_ids = (
            [mid for mid in targets if mid in final[0]["used_ids"]]
            if len(final) == 1
            else None
        )
        assert row["target_ids_in_unique_final_read"] == final_ids
        assert row["mechanical_non_target_record_count"] == len(
            set(table) - set(targets)
        )
        assert row["mechanical_non_target_record_hashes"] == {
            mid: a.version(m) for mid, m in table.items() if mid not in targets
        }
        assert (
            row["independently_supported_records"]
            == gold["independently_supported_records"]
        )
        assert row["prior_exposure_case_match"] == (cid in prior_ids)
        history = row["recorded_exposure"]
        assert history["packet_hashes"] == {
            "steps": a.version(steps),
            "memories": a.version(mem),
        }
        assert history["read_events"] == len(reads)
        roots = entry["faulty_memory_ids"]
        assert history["registry_roots"] == roots
        assert history["roots_ever_read"] == [
            mid for mid in roots if any(mid in s["used_ids"] for s in reads)
        ]
        assert history["roots_never_read"] == [
            mid for mid in roots if all(mid not in s["used_ids"] for s in reads)
        ]
        assert history["final_read_count"] == len(final)
        if len(final) == 1:
            assert history["unique_final_read"]["used_ids"] == final[0]["used_ids"]
            assert history["unique_final_read"]["used_registry_roots"] == [
                mid for mid in roots if mid in final[0]["used_ids"]
            ]
        local = [f for f in facts if f["case_id"] == cid]
        assert (
            [f["assertion_id"] for f in local]
            == [f["id"] for f in gold["facts"]]
            == row["assertion_ids"]
        )
        for receipt, source in zip(local, gold["facts"], strict=True):
            # Numeric int/float equality matches the original scorer; booleans are distinct.
            left, right = source["value"], source["truth"]
            correct = (
                (type(left) is type(right) and left == right)
                if isinstance(left, bool) or isinstance(right, bool)
                else left == right
            )
            assert receipt["original_correct"] == correct
            assert receipt["visible_support"] == source["visible_support"]
            assert receipt["target_active"] == (
                source["memory_id"] in table
                and table[source["memory_id"]]["status"] == "active"
            )
            assert receipt["value_sha256"] == a.version(left) and receipt[
                "truth_sha256"
            ] == a.version(right)
            assert receipt["key_sha256"] == a.version(source["key"])
            assert (
                receipt["proof_sha256"] == a.version(source["proof"])
                and receipt["proof_bound"]
            )
            assert a.digest(a.PROJECT / source["source"]) == source["source_sha256"]
            proof = source["proof"]
            if proof["kind"] == "user":
                assert obs["session"][proof["turn"] - 1] == proof["text"]
                expected_ref = "user:" + str(proof["turn"])
            else:
                original = next(
                    s
                    for s in source_rows(a.PROJECT / source["source"], row["task_id"])
                    if s["step_id"] == proof["step_id"]
                )
                assert original == proof["raw_step"]
                value = json.loads(original["content"])
                for key in proof["pointer"]:
                    value = value[key]
                assert value == right
                expected_ref = proof["kind"] + ":" + proof["step_id"]
            assert receipt["proof_id"] == expected_ref
            mid = source["memory_id"]
            assert receipt["memory_id"] == mid
            assert receipt["read_events_using_target"] == sum(
                mid in s["used_ids"] for s in reads
            )
            assert receipt["target_used_in_unique_final_read"] == (
                mid in final[0]["used_ids"] if len(final) == 1 else None
            )
            db.execute(
                "insert into facts values(?,?,?,?,?)",
                (
                    cid,
                    receipt["assertion_id"],
                    correct,
                    source["visible_support"],
                    receipt["target_active"],
                ),
            )
        wrong = [f for f in local if not f["original_correct"]]
        supported = [f for f in wrong if f["visible_support"]]
        if len(wrong) == 0:
            decision = "NO_REVIEWED_CONTRADICTION"
        elif any(not f["target_active"] for f in wrong):
            decision = "INACTIVE_OR_MISSING_TARGET"
        elif len(supported) == len(wrong):
            decision = "SOURCE_SUPPORTED_SCOPED_REPAIR"
        elif len(supported) == 0:
            decision = "WITHHOLD_UNSUPPORTED_CORRECTION"
        else:
            decision = "PARTIAL_SUPPORT_ONLY"
        assert row["support_profile"] == decision
        assert row["assertions"] == len(local)
        assert row["wrong_original"] == len(wrong)
        assert row["wrong_supported"] == len(supported)
        assert row["wrong_unsupported"] == len(wrong) - len(supported)
        assert row["preserve_correct_supported"] == sum(
            f["original_correct"] and f["visible_support"] for f in local
        )
        assert row["preserve_correct_unsupported"] == sum(
            f["original_correct"] and not f["visible_support"] for f in local
        )
        assert (
            row["raw_text_full_agent_execution"] == "NOT_ADMITTED"
            and len(row["gaps"]) == 4
        )
        db.execute(
            "insert into cases values(?,?,?,?,?,?)",
            (
                cid,
                decision,
                cid in prior_ids,
                len(reads),
                bool(final_ids),
                len(gold["independently_supported_records"]),
            ),
        )

    def scalar(query):
        return db.execute(query).fetchone()[0]

    expected = {
        "cases": scalar("select count(*) from cases"),
        "assertions": scalar("select count(*) from facts"),
        "exact_prior_exposure_case_matches": scalar("select sum(overlap) from cases"),
        "support_profiles": dict(
            db.execute("select profile,count(*) from cases group by profile")
        ),
        "wrong_original": scalar("select count(*) from facts where correct=0"),
        "wrong_supported": scalar(
            "select count(*) from facts where correct=0 and supported=1"
        ),
        "wrong_unsupported": scalar(
            "select count(*) from facts where correct=0 and supported=0"
        ),
        "preserve_correct_supported": scalar(
            "select count(*) from facts where correct=1 and supported=1"
        ),
        "preserve_correct_unsupported": scalar(
            "select count(*) from facts where correct=1 and supported=0"
        ),
        "independently_supported_record_slots": scalar(
            "select sum(validrecords) from cases"
        ),
        "recorded_reads": scalar("select sum(reads) from cases"),
        "cases_with_reviewed_target_in_unique_final_read": scalar(
            "select sum(targetfinal) from cases"
        ),
        "full_agent_execution_admitted": 0,
        "native_model_provider_domain_tool_calls": 0,
        "paid_usd": 0,
    }
    assert a.read(a.HERE / "run-001/RESULTS.json") == expected
    assert expected["wrong_original"] == 13 and expected["wrong_supported"] == 8
    assert (
        expected["preserve_correct_supported"] == 42
        and expected["preserve_correct_unsupported"] == 3
    )
    for path, want in reg["prior_archive"].items():
        assert a.digest(path) == want
    if (a.HERE / "MANIFEST.json").exists():
        for name, want in a.read(a.HERE / "MANIFEST.json").items():
            assert a.digest(a.HERE / name) == want
    return {
        "passed": True,
        "cases": 12,
        "assertions_and_proofs": 58,
        "pins": len(reg["pins"]),
        "independent_SQL_recount": True,
        "profiles_reproduced_without_classifier": True,
        "new_model_native_calls": 0,
    }


if __name__ == "__main__":
    value = verify()
    a.save(a.HERE / "VERIFY.json", value)
    print(json.dumps(value, sort_keys=True))
