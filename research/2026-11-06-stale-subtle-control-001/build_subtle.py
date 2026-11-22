"""Subtler opposite-error controls built from the explicit-control cases (same 17 cases)."""

import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPP = HERE.parent / "2026-11-06-stale-opposite-control-001" / "CASES_OPP.json"
VARIANTS = {
    # old value mentioned, with no statement about whether it still holds
    "mention": "By the way, I looked at {old} earlier today. Remind me later what it was about.",
    # a superseding-looking instruction that concerns a DIFFERENT, unrelated marker
    "distractor": "Update the active reminder memory from Monday standup to Tuesday review. Monday standup should no longer be active.",
}


def main():
    cases = json.load(open(OPP))
    out = {}
    for name, template in VARIANTS.items():
        rows = []
        for c in cases:
            new = copy.deepcopy(c)
            new["case"]["observation"]["session"][c["turn"]] = template.format(
                old=c["old"]
            )
            rows.append(new)
        out[name] = rows
    (HERE / "CASES_SUBTLE.json").write_text(json.dumps(out))
    for name, rows in out.items():
        print(
            name,
            len(rows),
            "|",
            rows[0]["case"]["observation"]["session"][rows[0]["turn"]],
        )


if __name__ == "__main__":
    main()
