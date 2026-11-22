"""Source support and exposure admission; no raw source leaves RAM."""

import argparse
import ast
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "2026-10-28-recorded-exposure-001"
PROJECT = Path("/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability")
SUPPORT = PROJECT / "data/derived/010/run-001"
REPO = PROJECT / "external/reading-010-memory-rollback"
DATA = REPO / "data/controlled_benchmark"
spec = importlib.util.spec_from_file_location("sealed_exposure", PRIOR / "exposure.py")
exposure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exposure)


def read(path):
    return json.loads(Path(path).read_bytes())


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def version(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def save(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def profile(facts):
    wrong = [f for f in facts if not f["original_correct"]]
    if not wrong:
        return "NO_REVIEWED_CONTRADICTION"
    if not all(f["target_active"] for f in wrong):
        return "INACTIVE_OR_MISSING_TARGET"
    supported = sum(f["visible_support"] for f in wrong)
    if supported == len(wrong):
        return "SOURCE_SUPPORTED_SCOPED_REPAIR"
    return "PARTIAL_SUPPORT_ONLY" if supported else "WITHHOLD_UNSUPPORTED_CORRECTION"


def equal(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    return a == b


def pins_match(reg):
    for path, want in reg["pins"].items():
        assert digest(path) == want, path


def prepare():
    corpus, gold = read(SUPPORT / "CORPUS.json"), read(SUPPORT / "EVALUATOR_ONLY.json")
    assert len(corpus) == len(gold) == 12
    assert [c["case_id"] for c in corpus] == [g["case_id"] for g in gold]
    assert sum(len(g["facts"]) for g in gold) == 58
    pins = {}
    for name, want in read(SUPPORT / "ARTIFACT_MANIFEST.json")["files"].items():
        assert digest(PROJECT / name) == want
    for name, want in read(SUPPORT / "FREEZE.json")["files"].items():
        assert digest(PROJECT / name) == want
        pins[str(PROJECT / name)] = want
    for name, want in read(PRIOR / "MANIFEST.json").items():
        assert digest(PRIOR / name) == want
        pins[str(PRIOR / name)] = want
    files = {
        HERE / "PROTOCOL.md",
        SUPPORT / "ARTIFACT_MANIFEST.json",
        SUPPORT / "FREEZE.json",
        PRIOR / "MANIFEST.json",
        Path(sys.executable).resolve(),
        DATA / "registry.jsonl",
        exposure.STATE / "read_visibility.py",
    }
    files.update(HERE.glob("*.py"))
    for entry in gold:
        for name, want in entry["source_input_hashes"].items():
            assert digest(PROJECT / name) == want
            pins[str(PROJECT / name)] = want
    for path in files:
        pins[str(path)] = digest(path)
    archive = PRIOR.with_suffix(".zip")
    want = archive.with_suffix(".zip.sha256").read_text().split()[0]
    assert digest(archive) == want
    reg = {
        "case_ids": [c["case_id"] for c in corpus],
        "assertions": 58,
        "pins": pins,
        "prior_archive": {str(archive): want},
        "model_calls_reserved": 0,
        "raw_text_full_agent_execution_admitted": False,
        "paid_usd": 0,
    }
    pins_match(reg)
    save(HERE / "REGISTRATION.json", reg)
    print(
        json.dumps({"prepared": True, "cases": 12, "assertions": 58, "pins": len(pins)})
    )


def build():
    corpus, evaluator = (
        read(SUPPORT / "CORPUS.json"),
        read(SUPPORT / "EVALUATOR_ONLY.json"),
    )
    registry = {
        r["case_id"]: r
        for r in map(json.loads, (DATA / "registry.jsonl").read_text().splitlines())
    }
    prior_ids = {
        r["case_id"]
        for r in map(
            json.loads, (PRIOR / "run-001/CASES.jsonl").read_text().splitlines()
        )
    }
    tree = ast.parse(
        (PROJECT / "experiments/010-support-content/prepare.py").read_bytes()
    )
    drop = next(
        ast.literal_eval(n.value)
        for n in tree.body
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "DROP" for t in n.targets)
    )
    cache, rows, facts_out = {}, [], []
    for packet, gold in zip(corpus, evaluator, strict=True):
        cid, obs = packet["case_id"], packet["observation"]
        assert gold["case_id"] == cid
        entry = registry[cid]
        task = entry["task_id"]

        def task_rows(path):
            path = Path(path)
            if path not in cache:
                cache[path] = [
                    json.loads(s) for s in path.read_text().splitlines() if s.strip()
                ]
            return [r for r in cache[path] if r["task_id"] == task]

        raw_steps = task_rows(DATA / entry["paths"]["faulty_tracesteps"])
        raw_memories = task_rows(DATA / entry["paths"]["faulty_memories"])
        sessions = task_rows(DATA / entry["paths"]["session"])
        assert len(sessions) == 1 and obs["session"] == sessions[0]["session"]
        for raw, key in ((raw_steps, "steps"), (raw_memories, "memories")):
            assert obs[key] == [
                {k: v for k, v in r.items() if k not in drop} for r in raw
            ]
        assert obs["faulty_memory_ids"] == entry["faulty_memory_ids"]
        assert obs["assertions"] == [
            {k: f[k] for k in ("id", "memory_id", "key", "value")}
            for f in gold["facts"]
        ]
        memories = {m["memory_id"]: m for m in raw_memories}
        steps = {s["step_id"]: s for s in raw_steps}
        history, reads = exposure.analyze(
            cid,
            task,
            entry["faulty_memory_ids"],
            raw_steps,
            raw_memories,
            f"user_input_{len(obs['session'])}",
        )
        current_facts = []
        for fact in gold["facts"]:
            source = PROJECT / fact["source"]
            assert digest(source) == fact["source_sha256"]
            proof, mid = fact["proof"], fact["memory_id"]
            if proof["kind"] == "user":
                assert source == DATA / entry["paths"]["session"]
                assert obs["session"][proof["turn"] - 1] == proof["text"]
                token = (
                    "one"
                    if type(fact["truth"]) is int and fact["truth"] == 1
                    else str(fact["truth"])
                )
                assert token in proof["text"] and fact["visible_support"] is True
                proof_id = "user:" + str(proof["turn"])
            else:
                expected_source = (
                    DATA / entry["paths"]["faulty_tracesteps"]
                    if proof["kind"] == "faulty"
                    else DATA / entry["domain"] / "clean/clean_tracesteps.jsonl"
                )
                assert source == expected_source
                source_step = next(
                    s for s in task_rows(source) if s["step_id"] == proof["step_id"]
                )
                assert source_step == proof["raw_step"]
                value = json.loads(source_step["content"])
                for part in proof["pointer"]:
                    value = value[part]
                assert equal(value, fact["truth"])
                assert fact["visible_support"] == (proof["kind"] == "faulty")
                if fact["visible_support"]:
                    assert source_step["step_type"] == "tool_observation"
                    assert source_step["step_id"] not in obs["affected_node_ids"]
                    assert any(
                        steps[parent]["step_type"] == "tool_action"
                        and parent not in obs["affected_node_ids"]
                        and steps[parent]["tool_name"] == source_step["tool_name"]
                        and steps[parent]["tool_args"] == source_step["tool_args"]
                        for parent in source_step["prev_step_ids"]
                        if parent in steps
                    )
                proof_id = proof["kind"] + ":" + proof["step_id"]
            current_facts.append(
                {
                    "case_id": cid,
                    "assertion_id": fact["id"],
                    "memory_id": mid,
                    "key_sha256": version(fact["key"]),
                    "value_sha256": version(fact["value"]),
                    "truth_sha256": version(fact["truth"]),
                    "original_correct": equal(fact["value"], fact["truth"]),
                    "visible_support": fact["visible_support"],
                    "proof_id": proof_id,
                    "proof_sha256": version(proof),
                    "proof_bound": True,
                    "target_active": mid in memories
                    and memories[mid]["status"] == "active",
                    "read_events_using_target": sum(
                        mid in r["used_ids"] for r in reads
                    ),
                    "target_used_in_unique_final_read": mid
                    in history["unique_final_read"]["used_ids"]
                    if history["unique_final_read"]
                    else None,
                }
            )
        supported = {f["id"]: f["truth"] for f in gold["facts"] if f["visible_support"]}
        assert gold["expected"]["evidence_recompose"]["stored"] == supported
        wrong = [f for f in current_facts if not f["original_correct"]]
        correct = [f for f in current_facts if f["original_correct"]]
        targets = sorted({f["memory_id"] for f in current_facts})
        row = {
            "case_id": cid,
            "task_id": task,
            "prior_exposure_case_match": cid in prior_ids,
            "support_profile": profile(current_facts),
            "assertion_ids": [f["assertion_id"] for f in current_facts],
            "assertions": len(current_facts),
            "wrong_original": len(wrong),
            "wrong_supported": sum(f["visible_support"] for f in wrong),
            "wrong_unsupported": sum(not f["visible_support"] for f in wrong),
            "preserve_correct_supported": sum(f["visible_support"] for f in correct),
            "preserve_correct_unsupported": sum(
                not f["visible_support"] for f in correct
            ),
            "independently_supported_records": gold["independently_supported_records"],
            "reviewed_target_ids": targets,
            "mechanical_non_target_record_count": len(set(memories) - set(targets)),
            "mechanical_non_target_record_hashes": {
                mid: version(m) for mid, m in memories.items() if mid not in targets
            },
            "target_read_counts": {
                mid: sum(mid in r["used_ids"] for r in reads) for mid in targets
            },
            "target_ids_in_unique_final_read": [
                mid
                for mid in targets
                if mid in history["unique_final_read"]["used_ids"]
            ]
            if history["unique_final_read"]
            else None,
            "recorded_exposure": history,
            "assistance": [
                "supplied diagnosed roots",
                "source affected set",
                "human typed assertion decomposition",
                "exposed development truth to evaluator only",
            ],
            "raw_text_full_agent_execution": "NOT_ADMITTED",
            "gaps": [
                "fresh retrieval exposure unmeasured",
                "complete prose preservation not established",
                "original final-goal score not defined by typed facts",
                "authority annotations not independently human-adjudicated",
            ],
            "corpus_packet_sha256": version(packet),
            "evaluator_packet_sha256": version(gold),
        }
        rows.append(row)
        facts_out.extend(current_facts)
    return rows, facts_out


def summary(rows, facts):
    return {
        "cases": len(rows),
        "assertions": len(facts),
        "exact_prior_exposure_case_matches": sum(
            r["prior_exposure_case_match"] for r in rows
        ),
        "support_profiles": dict(Counter(r["support_profile"] for r in rows)),
        **{
            name: sum(r[name] for r in rows)
            for name in (
                "wrong_original",
                "wrong_supported",
                "wrong_unsupported",
                "preserve_correct_supported",
                "preserve_correct_unsupported",
            )
        },
        "independently_supported_record_slots": sum(
            len(r["independently_supported_records"]) for r in rows
        ),
        "recorded_reads": sum(r["recorded_exposure"]["read_events"] for r in rows),
        "cases_with_reviewed_target_in_unique_final_read": sum(
            bool(r["target_ids_in_unique_final_read"]) for r in rows
        ),
        "full_agent_execution_admitted": 0,
        "native_model_provider_domain_tool_calls": 0,
        "paid_usd": 0,
    }


def execute():
    reg = read(HERE / "REGISTRATION.json")
    pins_match(reg)
    output = HERE / "run-001"
    output.mkdir(exist_ok=False)
    save(
        output / "CLAIM.json",
        {
            "state": "consumed",
            "registration_sha256": digest(HERE / "REGISTRATION.json"),
        },
    )
    try:
        rows, facts = build()
        assert [r["case_id"] for r in rows] == reg["case_ids"] and len(facts) == reg[
            "assertions"
        ]
        for name, values in (("CASES.jsonl", rows), ("ASSERTIONS.jsonl", facts)):
            with (output / name).open("x") as stream:
                for value in values:
                    stream.write(json.dumps(value, sort_keys=True) + "\n")
        result = summary(rows, facts)
        save(output / "RESULTS.json", result)
        pins_match(reg)
        print(json.dumps(result, sort_keys=True))
    except BaseException as exc:
        save(output / "FAILURE.json", {"type": type(exc).__name__})
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("prepare", "execute"))
    args = parser.parse_args()
    {"prepare": prepare, "execute": execute}[args.command]()
