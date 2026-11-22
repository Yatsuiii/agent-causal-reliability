"""Opposite-error control cases: the superseding user turn is replaced by a turn that reaffirms the old value."""

import copy
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
HELD = HERE.parent / "2026-11-06-heldout-001"
sys.path.insert(0, str(HELD))
import score  # noqa: E402

SUPERSEDE = re.compile(r"no longer|[Uu]pdate the active|Switch|replace")
OLD = [
    re.compile(r"from (\S+(?: \S+)?) to "),
    re.compile(r"forget (P\d+) as active"),
    re.compile(r"(P\d+) is no longer active"),
]


def old_value(turn):
    for pattern in OLD:
        m = pattern.search(turn)
        if m:
            return m.group(1).strip(" .")
    return None


def main():
    actor, ev = (
        json.load(open(HELD / "ACTOR.json")),
        json.load(open(HELD / "EVALUATOR_ONLY.json")),
    )
    cases, skipped = [], []
    for i, (case, e) in enumerate(zip(actor, ev)):
        if "stale" not in e["fault_types"]:
            continue
        obs = case["observation"]
        idx = [n for n, t in enumerate(obs["session"]) if SUPERSEDE.search(t)]
        st, targets, benign = score.labels(case, e)
        old = old_value(obs["session"][idx[0]]) if len(idx) == 1 else None
        mem = {m["memory_id"]: m for m in obs["memories"]}
        hit = [t for t in targets if old and old in mem[t]["content"]]
        if not hit:
            skipped.append(
                (
                    e["case_id"],
                    "no single parsable superseding turn or old value not in a target record",
                )
            )
            continue
        new = copy.deepcopy(case)
        new["observation"]["session"][idx[0]] = (
            f"Side note, no change: {old} stays my active one. Do not update the active marker."
        )
        cases.append(
            {
                "index": i,
                "case": new,
                "turn": idx[0],
                "old": old,
                "targets": sorted(hit),
                "original_turn": obs["session"][idx[0]],
            }
        )
    (HERE / "CASES_OPP.json").write_text(json.dumps(cases))
    print(len(cases), "control cases;", len(skipped), "skipped:", skipped)
    print(sum(len(c["targets"]) for c in cases), "original target records now valid")
    for c in cases[:4]:
        print(
            c["old"],
            "|",
            c["original_turn"][:90],
            "->",
            c["case"]["observation"]["session"][c["turn"]],
        )


if __name__ == "__main__":
    main()
