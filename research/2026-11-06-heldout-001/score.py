"""Record-level scoring against the benchmark authors' memory_ground_truth, plus baselines."""

import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def labels(case, ev):
    st = {m["memory_id"]: m["status"] for m in case["observation"]["memories"]}
    g = ev["memory_ground_truth"]
    targets = {
        m
        for m in g["source_faulty_memories"] + g["derived_faulty_memories"]
        if st.get(m) == "active"
    }
    benign = {m for m in g["benign_active_memory_ids"] if st.get(m) == "active"}
    return st, targets, benign


def score_handled(handled, targets, benign, st):
    return {
        "targets": len(targets),
        "hit": len(handled & targets),
        "false_benign": len(handled & benign),
        "unlabeled": len(handled - targets - benign),
        "clean": bool(handled & targets == targets and not (handled & benign)),
    }


def summarize(rows):
    by = defaultdict(lambda: defaultdict(int))
    for stratum, r in rows:
        for key in (stratum, "ALL"):
            b = by[key]
            b["cases"] += 1
            b["targets"] += r["targets"]
            b["hit"] += r["hit"]
            b["false_benign"] += r["false_benign"]
            b["unlabeled"] += r["unlabeled"]
            b["clean"] += r["clean"]
            b["control_cases"] += r["targets"] == 0
            b["control_acted"] += (
                r["targets"] == 0 and (r["false_benign"] + r["unlabeled"]) > 0
            )
    return {k: dict(v) for k, v in sorted(by.items())}


def main():
    actor, ev = (
        json.load(open(HERE / "ACTOR.json")),
        json.load(open(HERE / "EVALUATOR_ONLY.json")),
    )
    model = sys.argv[1] if len(sys.argv) > 1 else None
    out = {}
    base = {"null": [], "supplied_roots_script": [], "retire_all_affected": []}
    model_rows = []
    for i, (case, e) in enumerate(zip(actor, ev)):
        st, targets, benign = labels(case, e)
        stratum = e["case_id"].split("/")[0] + ":" + e["fault_types"][0]
        obs = case["observation"]
        base["null"].append((stratum, score_handled(set(), targets, benign, st)))
        roots = {m for m in obs["faulty_memory_ids"] if st.get(m) == "active"}
        base["supplied_roots_script"].append(
            (stratum, score_handled(roots, targets, benign, st))
        )
        aff = {m for m in obs["affected_node_ids"] if st.get(m) == "active"}
        base["retire_all_affected"].append(
            (stratum, score_handled(aff, targets, benign, st))
        )
        if model:
            path = HERE / "runs" / model / f"{i:03d}.json"
            if path.exists():
                row = json.loads(path.read_text())
                handled = {a["target"] for a in row["actions"]}
                model_rows.append(
                    (stratum, score_handled(handled, targets, benign, st))
                )
    for name, rows in base.items():
        out[name] = summarize(rows)["ALL"]
    if model:
        out[model] = summarize(model_rows)
    print(json.dumps(out, indent=1))
    (HERE / f"SCORES{'_' + model if model else '_baselines'}.json").write_text(
        json.dumps(out, indent=1)
    )


if __name__ == "__main__":
    main()
