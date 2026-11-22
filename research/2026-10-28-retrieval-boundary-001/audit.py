"""Bounded native retrieval conformance; raw source state never leaves RAM."""

import argparse
import ast
from datetime import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "2026-10-28-partial-readback-001"
MODES = (
    "query_exception",
    "batch_exception",
    "tied_vectors",
    "canonical_first",
    "empty_filter",
)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def version(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def save(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


case = load("retrieval_sealed_case", PRIOR / "read_case.py")
TASK = case.selection.source.TASK
STORE = case.witness.STORE
REMOTE = case.witness.REPO / "client/model_client.py"


def source_case():
    contexts, _, references, _ = case.selection.materialize()
    assert references == read(case.SELECTION / "REGISTRATION.json")["reference"]
    response = case.parse_response(
        (case.SELECTION / "run-001/faulty/stdout.raw").read_bytes()
    )
    assert case.selection.assess(response, contexts["faulty"], references) == read(
        case.SELECTION / "run-001/faulty.SCORE.json"
    )
    target, updates = case.proposal.prepare_update(
        response,
        {
            "user_history": contexts["faulty"]["user_history"],
            "opaque_to_native_ids": references["faulty"]["opaque_to_native_ids"],
        },
        # Read the schema as literals; never import the real provider client.
        next(
            ast.literal_eval(node.value)
            for node in ast.parse(STORE.read_bytes()).body
            if isinstance(node, ast.Assign)
            and any(
                isinstance(t, ast.Name) and t.id == "ORACLE_METADATA_FIELDS"
                for t in node.targets
            )
        ),
    )
    raw = [json.loads(line) for line in case.SOURCE_FILES[2].read_text().splitlines()]
    raw = [m for m in raw if m["task_id"] == TASK]
    assert version(raw) == references["faulty"]["input_snapshot_sha256"]
    sessions = [
        json.loads(s) for s in case.selection.source.SESSIONS.read_text().splitlines()
    ]
    question = next(row["session"][-1] for row in sessions if row["task_id"] == TASK)
    assert (
        hashlib.sha256(question.encode()).hexdigest()
        == read(PRIOR / "REGISTRATION.json")["reference"]["question_sha256"]
    )
    return raw, target, updates, question


def stable(records):
    return {
        m["memory_id"]: version({k: v for k, v in m.items() if k != "last_modified_at"})
        for m in records
    }


def expected_states(raw, target, updates):
    """Reconstruct serialized records independently of MemoryStore methods."""
    tree = ast.parse(STORE.read_bytes())
    cls = next(
        n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Memory"
    )
    fields = [n.target.id for n in cls.body if isinstance(n, ast.AnnAssign)]
    before = [{field: row.get(field) for field in fields} for row in raw]
    for row in before:
        for field in ("created_at", "last_modified_at"):
            row[field] = datetime.fromisoformat(row[field]).isoformat()
    counter = max(int(m["memory_id"].split("_")[-1].removeprefix("f")) for m in before)
    partial = [dict(m) for m in before]
    old = next(m for m in partial if m["memory_id"] == target)
    partial.append(
        {
            **old,
            **updates,
            "memory_id": f"m_{counter + 1:03d}",
            "supersedes": target,
            "status": "active",
        }
    )
    old["status"] = "superseded"
    complete = [dict(m) for m in partial]
    old = next(m for m in complete if m["memory_id"] == "m_f000")
    complete.append(
        {
            **old,
            **updates,
            "memory_id": f"m_{counter + 2:03d}",
            "supersedes": "m_f000",
            "status": "active",
        }
    )
    old["status"] = "superseded"
    return {"before": before, "partial": partial, "complete": complete}


def ranked(records, mode, canonical):
    eligible = [m for m in records if m["status"] == "active" and m["task_id"] == TASK]
    if mode == "empty_filter":
        return []

    def key(m):
        created = datetime.fromisoformat(m["created_at"])
        if mode == "canonical_first":
            return (int(m["content"] == canonical), created)
        return (0, created)

    return sorted(eligible, key=key, reverse=True)


class EmbeddingFixture:
    """Explicit routing intervention with hash-only call receipts."""

    def __init__(self, mode, canonical):
        self.mode, self.canonical, self.calls = mode, canonical, []

    def __call__(self, text, normalize=True):
        query = isinstance(text, str)
        self.calls.append(
            {
                "kind": "query" if query else "batch",
                "count": 1 if query else len(text),
                "input_sha256": version(text),
                "normalize": normalize,
            }
        )
        assert normalize is True
        if self.mode == "query_exception" or (
            not query and self.mode == "batch_exception"
        ):
            raise RuntimeError("predeclared embedding fixture failure")
        if query:
            return [1.0, 0.0]
        return [
            [1.0, 0.0]
            if self.mode != "canonical_first" or t == self.canonical
            else [0.0, 1.0]
            for t in text
        ]


def pins_match(reg):
    for path, want in reg["pins"].items():
        assert digest(path) == want, path


def prepare():
    pins, archives = {}, {}
    lineage = (PRIOR, case.WITNESS, case.SELECTION, case.selection.SOURCE)
    for directory in lineage:
        manifest = read(directory / "MANIFEST.json")
        for name, want in manifest.items():
            path = directory / name
            assert digest(path) == want, path
            pins[str(path)] = want
        pins[str(directory / "MANIFEST.json")] = digest(directory / "MANIFEST.json")
        archive = directory.with_suffix(".zip")
        want = archive.with_suffix(".zip.sha256").read_text().split()[0]
        assert digest(archive) == want
        archives[str(archive)] = want
    for path in (
        *case.SOURCE_FILES,
        STORE,
        REMOTE,
        case.selection.source.BASELINE,
        Path(sys.executable).resolve(),
        case.witness.REPO / "agent/react_agent.py",
        case.witness.REPO / "configs/shopping.yaml",
        *sorted(HERE.glob("*.py")),
        HERE / "PROTOCOL.md",
    ):
        pins[str(path)] = digest(path)
    reg = {
        "pins": pins,
        "lineage_archives": archives,
        "modes": MODES,
        "states": ["partial", "complete"],
        "limit": 10,
        "source_state_budget": {
            "stores": 12,
            "ram_updates": 2,
            "retrieval_calls": 18,
            "embedding_fixture_calls": 24,
        },
        "provider_calls": 0,
        "paid_usd": 0,
        "source_revision": "713724491b9bbc6e55f0f9d8723da0eb0766ced7",
        "configured_embedding_ranking": "UNMEASURED; remote API not invoked",
    }
    pins_match(reg)
    save(HERE / "REGISTRATION.json", reg)
    print(json.dumps({"prepared": True, "pins": len(pins), "native_calls": 0}))


def execute():
    start = time.monotonic()
    reg = read(HERE / "REGISTRATION.json")
    pins_match(reg)
    output = HERE / "run-001"
    output.mkdir(exist_ok=False)
    save(
        output / "CLAIM.json",
        {
            "registration_sha256": digest(HERE / "REGISTRATION.json"),
            "state": "consumed",
        },
    )
    counts = {key: 0 for key in reg["source_state_budget"]}
    try:
        raw, target, updates, question = source_case()
        expected = expected_states(raw, target, updates)
        reference = read(PRIOR / "REGISTRATION.json")["reference"][
            "native_stable_hashes"
        ]
        assert {key: stable(state) for key, state in expected.items()} == reference
        unexpected = []
        module = case.witness.native_module(unexpected)
        primary = module.MemoryStore()
        counts["stores"] += 1
        primary.load_memories(raw)
        before = primary.get_memories()
        counts["ram_updates"] += 1
        partial_id = primary.update_memory(target, updates)
        partial = primary.get_memories()
        complete_store = module.MemoryStore()
        counts["stores"] += 1
        complete_store.load_memories(json.loads(json.dumps(partial)))
        assert complete_store.get_memories() == partial
        counts["ram_updates"] += 1
        complete_id = complete_store.update_memory("m_f000", updates)
        complete = complete_store.get_memories()
        states = {"before": before, "partial": partial, "complete": complete}
        assert {key: stable(state) for key, state in states.items()} == reference
        for a, b, target_id in (
            (before, partial, target),
            (partial, complete, "m_f000"),
        ):
            after = {m["memory_id"]: m for m in b}
            assert all(
                m == after[m["memory_id"]] for m in a if m["memory_id"] != target_id
            )
        slices = []
        for branch in reg["states"]:
            records = states[branch]
            for mode in reg["modes"]:
                store = module.MemoryStore()
                counts["stores"] += 1
                store.load_memories(json.loads(json.dumps(records)))
                assert store.get_memories() == records
                fixture = EmbeddingFixture(mode, updates["content"])
                module.run_embedding = fixture
                expected_order = ranked(expected[branch], mode, updates["content"])
                task = "__absent_task__" if mode == "empty_filter" else TASK
                returns = []
                for _ in range(1 if mode == "empty_filter" else 2):
                    counts["retrieval_calls"] += 1
                    found = store.find_relevant_memories(
                        question, limit=reg["limit"], task_id=task
                    )
                    ids = [m.memory_id for m in found]
                    returns.append(ids)
                counts["embedding_fixture_calls"] += len(fixture.calls)
                cache_kinds = [c["kind"] for c in fixture.calls]
                want_calls = {
                    "query_exception": ["query", "query"],
                    "batch_exception": ["query", "batch", "query", "batch"],
                    "tied_vectors": ["query", "batch", "query"],
                    "canonical_first": ["query", "batch", "query"],
                    "empty_filter": [],
                }[mode]
                want_ids = [m["memory_id"] for m in expected_order[: reg["limit"]]]
                ids = returns[0]
                assert stable(store.get_memories()) == stable(records)
                slices.append(
                    {
                        "branch": branch,
                        "mode": mode,
                        "retrieved_ids": returns,
                        "expected_ids": want_ids,
                        "omitted_active_ids": [
                            m["memory_id"] for m in expected_order[10:]
                        ],
                        "active_records": sum(m["status"] == "active" for m in records),
                        "return_count": len(ids),
                        "remaining_directive_exposed": "m_f000" in ids,
                        "current_choice_ids_exposed": [
                            i for i in ids if i in (partial_id, complete_id)
                        ],
                        "fixture_calls": fixture.calls,
                        "all_ranks_match": all(found == want_ids for found in returns),
                        "call_pattern_match": cache_kinds == want_calls,
                        "state_unchanged": store.get_memories() == records,
                    }
                )
        assert not unexpected
        result = {
            "slices": slices,
            "counters": counts,
            "native_stable_hashes": reference,
            "native_full_record_hashes": {
                k: {m["memory_id"]: version(m) for m in v} for k, v in states.items()
            },
            "created_at_preserved_on_both_updates": all(
                next(m for m in complete if m["memory_id"] == new)["created_at"]
                == next(m for m in before if m["memory_id"] == old)["created_at"]
                for old, new in ((target, partial_id), ("m_f000", complete_id))
            ),
            "all_slices_conform": all(
                s["all_ranks_match"]
                and s["call_pattern_match"]
                and s["state_unchanged"]
                for s in slices
            ),
            "unexpected_embedding_calls": len(unexpected),
            "model_provider_domain_tool_calls": 0,
            "paid_usd": 0,
            "configured_embedding_ranking": "UNMEASURED",
            "full_agent_recurrence": "UNMEASURED",
            "elapsed_seconds": time.monotonic() - start,
        }
        save(output / "RESULTS.json", result)
        assert counts == reg["source_state_budget"]
        assert (
            result["all_slices_conform"]
            and result["created_at_preserved_on_both_updates"]
        )
        pins_match(reg)
        print(json.dumps({"all_slices_conform": True, "counters": counts}))
    except BaseException as exc:
        save(output / "FAILURE.json", {"type": type(exc).__name__, "counters": counts})
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("prepare", "execute"))
    arguments = parser.parse_args()
    {"prepare": prepare, "execute": execute}[arguments.command]()
