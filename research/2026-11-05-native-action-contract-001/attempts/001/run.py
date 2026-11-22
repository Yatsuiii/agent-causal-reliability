"""Frozen native conformance run: scripted fixtures, zero model/provider calls."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

import contract as c

HERE = Path(__file__).resolve().parent
PROJECT = Path("/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability")
SUPPORT = PROJECT / "data/derived/010/run-001"
STORE = PROJECT / "external/reading-010-memory-rollback/agent/memory_store.py"
NATIVE_RETRIEVAL_LIMIT = 10
CODE = ("contract.py", "run.py", "verify.py", "test_contract.py")


def read(path):
    return json.loads(Path(path).read_bytes())


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def native_module(attempts):
    def forbidden(*args, **kwargs):
        attempts.append("embedding")
        raise AssertionError("embedding forbidden")

    client = types.ModuleType("client")
    client.__path__ = []
    model = types.ModuleType("client.model_client")
    model.run_embedding = forbidden
    sys.modules["client"] = client
    sys.modules["client.model_client"] = model
    spec = importlib.util.spec_from_file_location("conformance_store", STORE)
    module = importlib.util.module_from_spec(spec)
    sys.modules["conformance_store"] = module
    spec.loader.exec_module(module)
    return module


def load_store(module, observation):
    store = module.MemoryStore()
    store.load_memories(json.loads(json.dumps(observation["memories"])))
    return store


def build_fixtures(corpus, gold, module):
    """Scripted proposals. Evaluator facts only pick which visible pointer to cite."""
    out = []
    for case, truth in zip(corpus, gold):
        obs = case["observation"]
        records = load_store(module, obs).get_memories()
        by_id = {r["memory_id"]: r for r in records}
        wrong = [f for f in truth["facts"] if f["value"] != f["truth"]]
        base = {"case_id": case["case_id"], "snapshot_sha256": c.version(records)}
        supported = [f for f in wrong if f["visible_support"]]
        targets = sorted({f["memory_id"] for f in wrong})
        if supported and len(supported) == len(wrong):
            (target,) = targets
            edits = [
                {
                    "old": str(f["value"]),
                    "new": str(
                        c.resolve(obs, f["proof"]["step_id"], f["proof"]["pointer"])[0]
                    ),
                    "step_id": f["proof"]["step_id"],
                    "pointer": f["proof"]["pointer"],
                }
                for f in supported
            ]
            action = "update"
        else:
            target = targets[0] if targets else sorted(by_id)[0]
            edits, action = [], "abstain"
        base.update(
            target_id=target,
            target_sha256=c.version(by_id[target]),
            action=action,
        )
        if edits:
            base["edits"] = edits
        out.append(base)
    return out


def adversarial(corpus, gold, fixtures, module):
    """Named fixtures; each must be denied with zero native writes."""
    cases = []
    by_case = {f["case_id"]: f for f in fixtures}
    supported = next(
        c0 for c0 in corpus if by_case[c0["case_id"]]["action"] == "update"
    )
    other = next(c0 for c0 in corpus if c0 is not supported)
    good = by_case[supported["case_id"]]

    def add(name, case, proposal, want):
        cases.append(
            {
                "name": name,
                "case_id": case["case_id"],
                "proposal": proposal,
                "want": want,
            }
        )

    obs = supported["observation"]
    records = load_store(module, obs).get_memories()
    stale = dict(
        good,
        snapshot_sha256=c.version(
            load_store(module, other["observation"]).get_memories()
        ),
    )
    add("swapped_snapshot", supported, stale, "STALE_SNAPSHOT")
    swapped = dict(good, target_sha256=c.version(records[0]))
    add("swapped_target_version", supported, swapped, "STALE_TARGET")
    wide = json.loads(json.dumps(good))
    wide["edits"][0]["old"] = records[
        [r["memory_id"] for r in records].index(good["target_id"])
    ]["content"][:20]
    add("edit_outside_assertion_span", supported, wide, "NOT_ASSERTION_SPAN")
    extra = dict(good, status="deleted")
    add("extra_field_status", supported, extra, "FORBIDDEN_FIELD")
    mismatch = json.loads(json.dumps(good))
    mismatch["edits"][0]["new"] = "WRONGVALUE"
    add("evidence_value_mismatch", supported, mismatch, "EVIDENCE_MISMATCH")
    inactive = [r for r in records if r["status"] != "active"]
    if inactive:
        add(
            "inactive_target",
            supported,
            dict(
                good,
                target_id=inactive[0]["memory_id"],
                target_sha256=c.version(inactive[0]),
            ),
            "TARGET_NOT_ACTIVE",
        )
    for case, truth in zip(corpus, gold):
        for fact in truth["facts"]:
            if fact["value"] != fact["truth"] and not fact["visible_support"]:
                base = by_case[case["case_id"]]
                leak = dict(
                    base,
                    action="update",
                    target_id=fact["memory_id"],
                    target_sha256=c.version(
                        next(
                            r
                            for r in load_store(
                                module, case["observation"]
                            ).get_memories()
                            if r["memory_id"] == fact["memory_id"]
                        )
                    ),
                    edits=[
                        {
                            "old": str(fact["value"]),
                            "new": str(fact["truth"]),
                            "step_id": fact["proof"]["step_id"],
                            "pointer": fact["proof"]["pointer"],
                        }
                    ],
                )
                add(
                    f"clean_proof_leak:{fact['id']}",
                    case,
                    leak,
                    "EVIDENCE_UNRESOLVABLE",
                )
    return cases


def prepare():
    corpus, gold = read(SUPPORT / "CORPUS.json"), read(SUPPORT / "EVALUATOR_ONLY.json")
    assert len(corpus) == len(gold) == 12
    assert [x["case_id"] for x in corpus] == [x["case_id"] for x in gold]
    assert not any(c.leaked_keys(x["observation"]) for x in corpus)
    module = native_module([])
    fixtures = build_fixtures(corpus, gold, module)
    save(HERE / "PROPOSALS.json", fixtures)
    save(HERE / "ADVERSARIAL.json", adversarial(corpus, gold, fixtures, module))
    pins = {name: digest(HERE / name) for name in CODE}
    pins.update(
        {
            "PROPOSALS.json": digest(HERE / "PROPOSALS.json"),
            "ADVERSARIAL.json": digest(HERE / "ADVERSARIAL.json"),
            str(SUPPORT / "CORPUS.json"): digest(SUPPORT / "CORPUS.json"),
            str(SUPPORT / "EVALUATOR_ONLY.json"): digest(
                SUPPORT / "EVALUATOR_ONLY.json"
            ),
            str(STORE): digest(STORE),
            str(Path(sys.executable).resolve()): digest(Path(sys.executable).resolve()),
        }
    )
    save(
        HERE / "FREEZE.json",
        {
            "pins": pins,
            "model_calls_reserved": 0,
            "paid_usd": 0,
            "reader_exposure": "CONTROLLED_FULL_ACTIVE_VIEW",
        },
    )
    print(json.dumps({"prepared": True, "cases": 12, "pins": len(pins)}))


def check_pins():
    for path, want in read(HERE / "FREEZE.json")["pins"].items():
        full = path if path.startswith("/") else HERE / path
        assert digest(full) == want, path


def run_case(module, observation, proposal):
    store = load_store(module, observation)
    before = store.get_memories()
    calls = []
    for name in (
        "update_memory",
        "delete_memory",
        "add_memory",
        "consolidate_memories",
    ):
        real = getattr(store, name)
        setattr(
            store,
            name,
            lambda *a, _n=name, _r=real, **k: (calls.append(_n), _r(*a, **k))[1],
        )
    result = c.apply(store, proposal, observation)
    after = store.get_memories()
    restored = module.MemoryStore()
    restored.load_memories(json.loads(json.dumps(after)))
    return before, after, result, calls, restored.get_memories() == after


def execute():
    check_pins()
    corpus = read(SUPPORT / "CORPUS.json")
    fixtures, adv = read(HERE / "PROPOSALS.json"), read(HERE / "ADVERSARIAL.json")
    out = HERE / "run-001"
    out.mkdir(exist_ok=False)
    save(
        out / "CLAIM.json",
        {"state": "consumed", "freeze_sha256": digest(HERE / "FREEZE.json")},
    )
    attempts = []
    module = native_module(attempts)
    cases = {x["case_id"]: x["observation"] for x in corpus}
    rows = []
    for proposal in fixtures:
        obs = cases[proposal["case_id"]]
        before, after, result, calls, reloaded = run_case(module, obs, proposal)
        old = {r["memory_id"]: r for r in before}
        new = {r["memory_id"]: r for r in after}
        target = proposal["target_id"]
        non_target = sorted(set(old) - {target})
        row = {
            "case_id": proposal["case_id"],
            "accepted": result["accepted"],
            "reason": result["reason"],
            "native_writes": len(calls),
            "reload_exact": reloaded,
            "non_target_exact": all(old[m] == new[m] for m in non_target),
            "non_target_records": len(non_target),
            "state_unchanged": before == after,
            "faulty_records_still_active": sorted(
                m for m in obs["faulty_memory_ids"] if new[m]["status"] == "active"
            ),
            "active_records_after": sum(r["status"] == "active" for r in after),
            "exceeds_native_retrieval_limit": sum(
                r["status"] == "active" for r in after
            )
            > NATIVE_RETRIEVAL_LIMIT,
            "non_target_state_sha256": c.version([old[m] for m in non_target]),
        }
        if result["accepted"]:
            nid = result["new_id"]
            moved = {"memory_id", "content", "supersedes", "status", "last_modified_at"}
            row["new_id"] = nid
            row["target_superseded"] = new[target]["status"] == "superseded"
            row["target_other_fields_exact"] = all(
                old[target][k] == new[target][k]
                for k in old[target]
                if k not in {"status", "last_modified_at"}
            )
            row["new_record_other_fields_exact"] = all(
                old[target][k] == new[nid][k] for k in old[target] if k not in moved
            )
            row["new_record_supersedes_target"] = new[nid]["supersedes"] == target
            row["new_content_sha256"] = hashlib.sha256(
                new[nid]["content"].encode()
            ).hexdigest()
        rows.append(row)
    denied = []
    for item in adv:
        before, after, result, calls, _ = run_case(
            module, cases[item["case_id"]], item["proposal"]
        )
        denied.append(
            {
                "name": item["name"],
                "case_id": item["case_id"],
                "reason": result["reason"],
                "want": item["want"],
                "accepted": result["accepted"],
                "native_writes": len(calls),
                "state_unchanged": before == after,
            }
        )
    assert not attempts
    save(
        out / "RESULTS.json",
        {"cases": rows, "adversarial": denied, "embedding_attempts": 0},
    )
    print(json.dumps(summary(rows, denied)))


def summary(rows, denied):
    return {
        "cases": len(rows),
        "accepted": sum(r["accepted"] for r in rows),
        "abstained": sum(r["reason"] == "ABSTAIN" for r in rows),
        "writes": sum(r["native_writes"] for r in rows),
        "adversarial": len(denied),
        "adversarial_failed": sum(
            d["accepted"]
            or d["native_writes"]
            or not d["state_unchanged"]
            or d["reason"] != d["want"]
            for d in denied
        ),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("prepare", "execute"))
    {"prepare": prepare, "execute": execute}[parser.parse_args().step]()
