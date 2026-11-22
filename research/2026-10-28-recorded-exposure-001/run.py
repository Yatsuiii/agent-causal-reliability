"""Source-bound, single-use observational audit; no native/model imports."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

import exposure as e

HERE = e.HERE


def read(path):
    return json.loads(Path(path).read_bytes())


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def pins_match(reg):
    for path, want in reg["pins"].items():
        assert digest(path) == want, path


def registry():
    rows = [json.loads(s) for s in (e.DATA / "registry.jsonl").read_text().splitlines()]
    assert len({r["case_id"] for r in rows}) == len(rows)
    return {row["case_id"]: row for row in rows}


def prepare():
    cases = read(e.STATE / "FREEZE.json")["cases"]
    assert len(cases) == 40 and e.SENTINEL not in cases
    entries = registry()
    files = {
        e.DATA / "registry.jsonl",
        Path(sys.executable).resolve(),
        HERE / "PROTOCOL.md",
    }
    files.update(HERE.glob("*.py"))
    for cid in (*cases, e.SENTINEL):
        files.update(e.DATA / path for path in entries[cid]["paths"].values())
    for path in ("agent/react_agent.py", "agent/trace_logger.py"):
        files.add(e.REPO / path)
    pins, archives = {}, {}
    for prior in (e.STATE, e.PRIOR):
        for name, want in read(prior / "MANIFEST.json").items():
            assert digest(prior / name) == want
            pins[str(prior / name)] = want
        files.add(prior / "MANIFEST.json")
        archive = prior.with_suffix(".zip")
        want = archive.with_suffix(".zip.sha256").read_text().split()[0]
        assert digest(archive) == want
        archives[str(archive)] = want
    for path in files:
        pins[str(path)] = digest(path)
    reg = {
        "cohort_cases": cases,
        "sentinel_cases": [e.SENTINEL],
        "pins": pins,
        "archives": archives,
        "source_revision": "713724491b9bbc6e55f0f9d8723da0eb0766ced7",
        "native_model_provider_domain_tool_calls": 0,
        "paid_usd": 0,
    }
    pins_match(reg)
    save(HERE / "REGISTRATION.json", reg)
    print(
        json.dumps(
            {
                "prepared": True,
                "cohort_cases": 40,
                "separate_sentinel": 1,
                "pins": len(pins),
            }
        )
    )


def execute():
    reg = read(HERE / "REGISTRATION.json")
    pins_match(reg)
    out = HERE / "run-001"
    out.mkdir(exist_ok=False)
    save(
        out / "CLAIM.json",
        {
            "state": "consumed",
            "registration_sha256": digest(HERE / "REGISTRATION.json"),
        },
    )
    try:
        entries, cache, rows, events = registry(), {}, [], []
        old = {
            row["case_id"]: row
            for row in map(
                json.loads, (e.STATE / "run-001/CASES.jsonl").read_text().splitlines()
            )
        }
        for cid in reg["cohort_cases"] + reg["sentinel_cases"]:
            entry = entries[cid]
            packet = {}
            for key, relative in entry["paths"].items():
                if relative not in cache:
                    cache[relative] = [
                        json.loads(s)
                        for s in (e.DATA / relative).read_text().splitlines()
                    ]
                packet[key] = [
                    r for r in cache[relative] if r["task_id"] == entry["task_id"]
                ]
            assert len(packet["session"]) == 1
            session = packet["session"][0]["session"]
            row, reads = e.analyze(
                cid,
                entry["task_id"],
                entry["faulty_memory_ids"],
                packet["faulty_tracesteps"],
                packet["faulty_memories"],
                f"user_input_{len(session)}",
            )
            row["session_sha256"] = e.version(session)
            row["group"] = "cohort" if cid in reg["cohort_cases"] else "sentinel"
            if cid in old:
                assert row["final_read_status"] == "UNIQUE"
                assert row["unique_final_read"]["views"] == old[cid]["views"]
                assert row["unique_final_read"]["step_id"] == old[cid]["read_step_id"]
            rows.append(row)
            events.extend(reads)
        for name, items in (("CASES.jsonl", rows), ("READS.jsonl", events)):
            with (out / name).open("x") as stream:
                for row in items:
                    stream.write(json.dumps(row, sort_keys=True) + "\n")
        cohort = [r for r in rows if r["group"] == "cohort"]

        def group_summary(group):
            ids = {r["case_id"] for r in group}
            return e.summarize(group, [r for r in events if r["case_id"] in ids])

        result = {
            "cohort": group_summary(cohort),
            "by_fault_class": {
                kind: group_summary([r for r in cohort if r["fault_class"] == kind])
                for kind in sorted({r["fault_class"] for r in cohort})
            },
            "sentinel": group_summary([r for r in rows if r["group"] == "sentinel"]),
            "prior_final_read_contract_matches": 40,
            "native_model_provider_domain_tool_calls": 0,
            "paid_usd": 0,
            "interpretation": "recorded ID exposure only; no semantic or causal harm inference",
        }
        save(out / "RESULTS.json", result)
        pins_match(reg)
        print(json.dumps(result, sort_keys=True))
    except BaseException as exc:
        save(out / "FAILURE.json", {"type": type(exc).__name__})
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("prepare", "execute"))
    args = parser.parse_args()
    {"prepare": prepare, "execute": execute}[args.command]()
