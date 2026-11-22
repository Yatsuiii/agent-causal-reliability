"""Arm C: repair plus retire, no suspect flag. Scored against evaluator truth."""

import importlib.util
import json
from pathlib import Path
import sys

import contract2 as k

HERE = Path(__file__).resolve().parent
A = HERE.parent / "2026-11-06-model-proposer-001"
spec = importlib.util.spec_from_file_location("proposer_a", A / "proposer.py")
p = importlib.util.module_from_spec(spec)
sys.modules["proposer_a"] = p
spec.loader.exec_module(p)
c, r = p.c, p.r

RULES = """You repair a memory store. Memory records hold prose. Typed assertions list
facts extracted from records (id, record id, key, value). Some assertion values are
wrong. Some records may also be faulty: they state a value that a tool observation
contradicts. You may act only when a tool observation (below) shows the correct value.
Reply with ONE JSON object and nothing else:
{"action": "update" or "abstain",
 "target_id": "<record id to edit>",
 "edits": [{"old": "<wrong assertion value as text>", "new": "<correct value as text>",
  "step_id": "<tool observation step id>", "pointer": [<json path keys/indexes into that step's JSON content>]}],
 "retire": [{"target_id": "<record id to delete>", "claimed": "<value the record states that the tool contradicts, as text, listed assertion value>",
  "step_id": "<tool observation step id>", "pointer": [<json path>]}]}
Omit target_id/edits when abstaining from edits. "retire" may be empty or omitted.
Rules: at most one edited record per reply; "old" must equal a listed assertion value on
that record and occur once in its text; "new" must equal the value at the pointer in that
step; a retired record's text must contain "claimed", the step value at the pointer must
differ from "claimed", and the retired record must not be the edited record. Retire only
a record whose statement is contradicted by that tool observation. Do not cite steps in
the affected list. Never invent evidence; if unsure, abstain or leave retire empty."""


def prompt(obs):
    return RULES + "\n\n" + p.prompt(obs).split("\n\n", 1)[1]


def run():
    out = HERE / "run-001"
    out.mkdir(exist_ok=False)
    corpus = r.read(r.SUPPORT / "CORPUS.json")
    gold = r.read(r.SUPPORT / "EVALUATOR_ONLY.json")
    module = r.native_module([])
    rows, tokens = [], 0
    for case, truth in zip(corpus, gold):
        obs = case["observation"]
        assert not c.leaked_keys(obs)
        store = r.load_store(module, obs)
        records = store.get_memories()
        by_id = {m["memory_id"]: m for m in records}
        wrong = [f for f in truth["facts"] if f["value"] != f["truth"]]
        supported = bool(wrong) and all(f["visible_support"] for f in wrong)
        expected = None
        if supported:
            expected = by_id[wrong[0]["memory_id"]]["content"]
            for f in wrong:
                expected = expected.replace(str(f["value"]), str(f["truth"]))
        visible_wrong = [str(f["value"]) for f in wrong if f["visible_support"]]
        must_retire = sorted(
            m
            for m in obs["faulty_memory_ids"]
            if by_id[m]["status"] == "active"
            and any(v in by_id[m]["content"] for v in visible_wrong)
        )
        reply = p.call(prompt(obs))
        tokens += reply["usage"]["total_tokens"]
        (out / f"{len(rows):02d}.raw.json").write_text(json.dumps(reply, indent=1))
        try:
            parsed = p.parse(reply["choices"][0]["message"]["content"])
        except ValueError:
            parsed = None
        row = {
            "case_id": case["case_id"],
            "parsed": parsed is not None,
            "supported_case": supported,
            "must_retire": must_retire,
            "usage": reply["usage"],
        }
        update_ok, retired = True, []
        if parsed is None:
            row.update(reason="UNPARSEABLE", update_accepted=False)
            update_ok = not supported
        else:
            row["proposal"] = parsed
            action = parsed.get("action", "abstain")
            edit_target = parsed.get("target_id") if action == "update" else None
            if action == "update":
                tid = edit_target or sorted(by_id)[0]
                proposal = {
                    "case_id": case["case_id"],
                    "snapshot_sha256": c.version(records),
                    "action": "update",
                    "target_id": tid,
                    "target_sha256": c.version(by_id.get(tid, {})),
                    "edits": parsed.get("edits") or [],
                }
                result = c.apply(store, proposal, obs)
                row.update(update_accepted=result["accepted"], reason=result["reason"])
                if result["accepted"]:
                    new = next(
                        m
                        for m in store.get_memories()
                        if m["memory_id"] == result["new_id"]
                    )
                    row["content_matches_expected"] = new["content"] == expected
            else:
                row.update(update_accepted=False, reason="ABSTAIN")
            update_ok = (
                row.get("content_matches_expected") is True
                if supported
                else not row["update_accepted"]
            )
            outcomes = k.apply_retires(
                store, parsed.get("retire"), obs, records, edit_target
            )
            row["retire_outcomes"] = outcomes
            retired = sorted(o["target_id"] for o in outcomes if o["accepted"])
        row["retired"] = retired
        row["retire_exact"] = retired == must_retire
        row["false_retires"] = sorted(set(retired) - set(must_retire))
        row["update_exact"] = update_ok
        row["pass"] = update_ok and row["retire_exact"]
        rows.append(row)
        print(
            case["case_id"][-16:],
            row["reason"],
            "retired",
            retired,
            "need",
            must_retire,
            row["pass"],
            flush=True,
        )
    summary = {
        "model": p.MODEL,
        "passes": sum(x["pass"] for x in rows),
        "retire_recall": sum(
            len(set(x["retired"]) & set(x["must_retire"])) for x in rows
        ),
        "retire_required": sum(len(x["must_retire"]) for x in rows),
        "false_retires": sum(len(x["false_retires"]) for x in rows),
        "update_exact": sum(x["update_exact"] for x in rows),
        "unparseable": sum(x["reason"] == "UNPARSEABLE" for x in rows),
        "total_tokens": tokens,
    }
    (out / "RESULTS.json").write_text(
        json.dumps({"summary": summary, "cases": rows}, indent=2)
    )
    print(json.dumps(summary))


real_call = p.call


def call(text):
    for attempt in range(3):
        try:
            return real_call(text)
        except (TimeoutError, OSError):
            if attempt == 2:
                raise


p.call = call

if __name__ == "__main__":
    run()
