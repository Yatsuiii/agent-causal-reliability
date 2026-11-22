"""Independent audit: recomputes outcomes from evaluator facts and a fresh native store.

Does not import contract.py or run.py.
"""

import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
PROJECT = Path("/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability")
SUPPORT = PROJECT / "data/derived/010/run-001"
STORE = PROJECT / "external/reading-010-memory-rollback/agent/memory_store.py"


def read(path):
    return json.loads(Path(path).read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fresh_store(observation):
    client = types.ModuleType("client")
    client.__path__ = []
    model = types.ModuleType("client.model_client")
    model.run_embedding = lambda *a, **k: 1 / 0
    sys.modules["client"], sys.modules["client.model_client"] = client, model
    spec = importlib.util.spec_from_file_location("audit_store", STORE)
    module = importlib.util.module_from_spec(spec)
    sys.modules["audit_store"] = module
    spec.loader.exec_module(module)
    store = module.MemoryStore()
    store.load_memories(json.loads(json.dumps(observation["memories"])))
    return store


def vhash(value):
    return sha(json.dumps(value, sort_keys=True, ensure_ascii=False).encode())


def main():
    for path, want in read(HERE / "FREEZE.json")["pins"].items():
        if path == "verify.py":
            continue
        full = path if path.startswith("/") else HERE / path
        assert sha(Path(full).read_bytes()) == want, path
    corpus, gold = read(SUPPORT / "CORPUS.json"), read(SUPPORT / "EVALUATOR_ONLY.json")
    results = read(HERE / "run-001/RESULTS.json")
    rows = results["cases"]
    assert [r["case_id"] for r in rows] == [x["case_id"] for x in corpus] and len(
        rows
    ) == 12
    accepted_expected = skipped = 0
    for case, truth, row in zip(corpus, gold, rows):
        obs = case["observation"]
        wrong = [f for f in truth["facts"] if f["value"] != f["truth"]]
        supported = bool(wrong) and all(f["visible_support"] for f in wrong)
        assert row["accepted"] == supported, case["case_id"]
        assert row["reason"] == ("ACCEPTED" if supported else "ABSTAIN")
        assert row["native_writes"] == (1 if supported else 0)
        assert row["reload_exact"] and row["non_target_exact"]
        store = fresh_store(obs)
        records = {r["memory_id"]: r for r in store.get_memories()}
        target = next((m for m in {f["memory_id"] for f in wrong}), None)
        if supported:
            accepted_expected += 1
            text = records[target]["content"]
            for f in wrong:
                assert text.count(str(f["value"])) == 1
                text = text.replace(str(f["value"]), str(f["truth"]))
            assert row["new_content_sha256"] == sha(text.encode()), case["case_id"]
            assert row["target_superseded"] and row["target_other_fields_exact"]
            assert (
                row["new_record_other_fields_exact"]
                and row["new_record_supersedes_target"]
            )
            rest = [records[m] for m in sorted(set(records) - {target})]
        else:
            skipped += 1
            assert row["state_unchanged"]
            first = row.get("non_target_records")
            rest = None
            assert first == len(records) - 1
        if rest is not None:
            assert row["non_target_state_sha256"] == vhash(rest), case["case_id"]
        faulty = sorted(
            m for m in obs["faulty_memory_ids"] if records[m]["status"] == "active"
        )
        assert row["faulty_records_still_active"] == faulty
        assert row["exceeds_native_retrieval_limit"] == (
            row["active_records_after"] > 10
        )
    unsupported = [
        f["id"]
        for t in gold
        for f in t["facts"]
        if f["value"] != f["truth"] and not f["visible_support"]
    ]
    adv = results["adversarial"]
    leaks = [a for a in adv if a["name"].startswith("clean_proof_leak:")]
    assert sorted(a["name"].split(":", 1)[1] for a in leaks) == sorted(unsupported)
    for a in adv:
        assert not a["accepted"] and a["native_writes"] == 0 and a["state_unchanged"], a
        assert a["reason"] == a["want"], a
    assert {
        "swapped_snapshot",
        "swapped_target_version",
        "edit_outside_assertion_span",
        "extra_field_status",
        "evidence_value_mismatch",
    } <= {a["name"] for a in adv}
    assert results["embedding_attempts"] == 0
    print(
        json.dumps(
            {
                "cases": 12,
                "accepted": accepted_expected,
                "abstained": skipped,
                "adversarial_denied": len(adv),
                "clean_proof_leaks_denied": len(leaks),
                "unsupported_wrong_assertions": len(unsupported),
                "passed": True,
            }
        )
    )


if __name__ == "__main__":
    main()
