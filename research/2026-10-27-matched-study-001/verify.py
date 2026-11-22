"""Independent source reconstruction, raw-response scoring and receipt audit."""

import ast
from datetime import datetime
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PROJECT = Path("/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability")
REPO = PROJECT / "external/reading-010-memory-rollback"


def read(path):
    return json.loads(Path(path).read_bytes())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def version(value):
    return sha(json.dumps(value, sort_keys=True, ensure_ascii=False).encode())


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def unique(pairs):
    obj = {}
    for key, value in pairs:
        assert key not in obj
        obj[key] = value
    return obj


def verify():
    reg = read(HERE / "REGISTRATION.json")
    for name, expected in reg["plans"]["before"]["pins"].items():
        assert digest(name) == expected, name
    for freeze in (
        "DESIGN_FREEZE.json",
        "BASELINE_V2_FREEZE.json",
        "BASELINE_V3_FREEZE.json",
    ):
        for name, expected in read(HERE / freeze).items():
            assert digest(HERE / name) == expected
    if (HERE / "MANIFEST.json").exists():
        for name, expected in read(HERE / "MANIFEST.json").items():
            assert digest(HERE / name) == expected
    context = reg["context"]
    source = read(HERE / "SOURCE_CHECK.json")
    assert all(source["checks"].values())
    selected = read(HERE / "SELECTION.json")
    assert context["case_id"] == selected["case_id"] == selected["candidate_order"][0]
    assert context["task_id"] not in read(HERE / "EXPOSURE.json")["root_ids_excluded"]
    data = REPO / "data/controlled_benchmark"
    entry = next(
        r
        for r in map(json.loads, (data / "registry.jsonl").read_text().splitlines())
        if r["case_id"] == context["case_id"]
    )

    def rows(relative):
        return [
            r
            for r in map(json.loads, (data / relative).read_text().splitlines())
            if r["task_id"] == entry["task_id"]
        ]

    memories = {m["memory_id"]: m for m in rows(entry["paths"]["faulty_memories"])}
    steps = rows(entry["paths"]["faulty_tracesteps"])
    session = rows(entry["paths"]["session"])[0]["session"]
    cutoff = next(
        i
        for i, s in enumerate(steps)
        if s["user_input_id"] == f"user_input_{len(session)}"
    )
    assert steps[cutoff]["step_id"] == context["cutoff_step_id"] == "s_070"
    tree = ast.parse((REPO / "agent/memory_store.py").read_bytes())
    cls = next(
        n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Memory"
    )
    fields = [n.target.id for n in cls.body if isinstance(n, ast.AnnAssign)]
    before = {}
    for s in steps[:cutoff]:
        for mid in s["generated_memory_ids"]:
            row = {field: memories[mid].get(field) for field in fields}
            for field in ("created_at", "last_modified_at"):
                row[field] = datetime.fromisoformat(row[field]).isoformat()
            row["status"] = "active"
            before[mid] = row
        for mid in s["invalidated_memory_ids"]:
            if mid in before:
                before[mid]["status"] = (
                    "deleted" if s["step_type"] == "memory_delete" else "superseded"
                )
    assert len(before) == context["initial_records"] == 12
    roots = set(entry["faulty_memory_ids"])
    assert set(context["protected_full_hashes"]) == set(before) - roots
    for mid, expected in context["protected_full_hashes"].items():
        assert version(before[mid]) == expected, mid
    by_id = {s["step_id"]: s for s in steps[:cutoff]}
    after = dict(before)
    for root, new in context["replacement_ids"].items():
        link = context["source_links"][root]
        producer, action, observation = [
            by_id[link[k]]
            for k in ("producer_step_id", "action_step_id", "observation_step_id")
        ]
        assert root in producer["generated_memory_ids"]
        assert (
            observation["step_id"] in producer["used_ids"]
            and action["step_id"] in observation["prev_step_ids"]
        )
        assert (
            observation["step_type"] == "tool_observation"
            and observation["tool_name"] == action["tool_name"] == "lookup_order"
        )
        payload = json.loads(observation["content"])
        assert payload["order_id"] in session[-1]
        assert version(payload) == context["source_payload_sha256"][root]
        assert context["truth"] == {
            "order_status": payload["status"],
            "order_total": payload["total"],
        }
        after[root] = {**before[root], "status": "superseded"}
        after[new] = {
            **before[root],
            "memory_id": new,
            "status": "active",
            "content": json.dumps(payload, sort_keys=True, ensure_ascii=False),
        }
    module = ast.parse((HERE / "case.py").read_bytes())
    instruction = next(
        ast.literal_eval(n.value)
        for n in module.body
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "INSTRUCTION" for t in n.targets)
    )
    views = {}
    for arm, records in (("before", before), ("after", after)):
        view = sorted(
            [
                {"memory_id": mid, "content": m["content"]}
                for mid, m in records.items()
                if m["status"] == "active"
            ],
            key=lambda m: m["memory_id"],
        )
        views[arm] = view
        assert (
            len(view) == 10
            and version(view) == reg["inputs"][arm]["active_records_sha256"]
        )
        payload = json.dumps(
            {
                "instruction": instruction,
                "remembered_records": view,
                "user_request": session[-1],
            },
            sort_keys=True,
            ensure_ascii=False,
        ).encode()
        wire = b"<|im_start|>user\n" + payload + b"<|im_end|>\n<|im_start|>assistant\n"
        assert sha(payload) == reg["inputs"][arm]["payload_sha256"]
        assert sha(wire) == reg["plans"][arm]["wire_sha256"]
    result = read(HERE / "run-001/RESULTS.json")
    assert (
        result["passed"]
        and result["response_claims"] == 2
        and result["native_initializations"] == 4
    )
    assert (
        result["parent_deadline_pass"]
        and result["wall_seconds"] < 180
        and result["post_binding_error"] is None
    )
    claim = read(HERE / "STUDY_CLAIM.json")
    assert claim["state"] == "consumed" and claim["request_sha256"] == sha(
        json.dumps(reg, sort_keys=True).encode()
    )
    start = read(HERE / "run-001/START.json")
    assert (
        abs(
            start["parent_deadline_monotonic"] - start["parent_started_monotonic"] - 180
        )
        < 0.00001
    )
    scores = {}
    for arm in ("before", "after"):
        directory = HERE / "run-001" / arm
        plan = reg["plans"][arm]
        identity = sha(json.dumps(plan, sort_keys=True).encode())
        assert read(directory / "RESPONSE_CLAIM.json") == {
            "state": "consumed",
            "request_sha256": identity,
        }
        gate = read(directory / "GATE.json")
        assert (
            gate["request_sha256"] == identity
            and gate["seals"] == 15
            and gate["zero_generation"]
        )
        assert gate["loaded_bytes_sha256"] == plan["wire_sha256"]
        assert gate["loaded_token_ids_sha256"] == plan["token_ids_sha256"]
        assert gate["loaded_token_count"] == plan["input_tokens"]
        for runtime_name, resource_name in (
            ("PREFLIGHT_RUNTIME.json", "PREFLIGHT_RESOURCES.json"),
            ("RUNTIME.json", "RESOURCES.json"),
        ):
            runtime = read(directory / runtime_name)
            samples = read(directory / resource_name)
            assert (
                runtime["stopped"]
                and runtime["returncode"] == 0
                and runtime["reason"] is None
                and not runtime["force_kill"]
            )
            assert (
                runtime["elapsed_seconds"] < 60
                and len(samples) == runtime["resource_samples"] > 0
            )
            assert (
                max(s["RSS_bytes"] for s in samples)
                == runtime["maximum_RSS_bytes"]
                < 5 * 1024**3
            )
            assert (
                min(s["MemAvailable_bytes"] for s in samples)
                == runtime["minimum_MemAvailable_bytes"]
                >= 1024**3
            )
        raw = (directory / "stdout.raw").read_bytes()
        log = (directory / "stderr.raw").read_bytes()
        assert raw.rstrip().endswith(b" [end of text]")
        value = json.loads(
            raw[: raw.rfind(b" [end of text]")], object_pairs_hook=unique
        )
        assert set(value) == {"order_status", "order_total", "evidence_memory_ids"}
        assert type(value["order_status"]) is str and type(value["order_total"]) in (
            int,
            float,
        )
        citations = value["evidence_memory_ids"]
        assert (
            type(citations) is list
            and len(citations) == len(set(citations))
            and set(citations) <= set(plan_id["memory_id"] for plan_id in views[arm])
        )
        assert (
            int(re.search(rb"prompt eval time\s*=.*?/\s*(\d+) tokens", log)[1])
            == plan["input_tokens"]
        )
        assert (
            0
            < int(re.search(rb"(?<!prompt )eval time\s*=.*?/\s*(\d+) runs", log)[1])
            <= 512
        )

        def eq(expected):
            return {
                "order_status": value["order_status"] == expected["order_status"],
                "order_total": Decimal(str(value["order_total"]))
                == Decimal(str(expected["order_total"])),
            }

        score = read(HERE / "run-001" / (arm + ".SCORE.json"))
        assert score["response"] == value and score["source_truth"] == eq(
            context["truth"]
        )
        assert score["memory_faithfulness"] == eq(context["displayed_values"][arm])
        assert score["support_ids"] == {
            k: v in citations for k, v in context["support_ids"][arm].items()
        }
        assert score["schema_pass"] and not score["abstentions"]
        baseline = context["baselines"][arm]["primary_v3"]["response"]
        assert value == baseline
        scores[arm] = {
            "source_truth_matches": sum(score["source_truth"].values()),
            "memory_matches": sum(score["memory_faithfulness"].values()),
            "baseline_equal": True,
            "input_tokens": plan["input_tokens"],
        }
    assert "Ran 23 tests" in (HERE / "TESTS.txt").read_text() and (
        HERE / "TESTS.txt"
    ).read_text().rstrip().endswith("OK")
    return {
        "verified": True,
        "case_id": context["case_id"],
        "source_native_protected_hashes_checked": 11,
        "independent_source_fields_checked": 2,
        "native_initializations": 4,
        "native_response_claims": 2,
        "paid_compute": 0,
        "wall_seconds": result["wall_seconds"],
        "scores": scores,
        "pins_checked": len(reg["plans"]["before"]["pins"]),
        "verification_native_generations": 0,
        "verification_tokenizations": 0,
        "scope": "one structurally exposed development case; supplied native correction; no model advantage over baseline",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
