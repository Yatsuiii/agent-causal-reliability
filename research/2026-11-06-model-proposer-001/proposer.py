"""Run the model proposer arm through the frozen native contract."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import urllib.request

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "2026-11-05-native-action-contract-001"
KEY = Path.home() / ".config/fireworks/api_key"
MODEL = "accounts/fireworks/models/muse-spark-open"
URL = "https://api.fireworks.ai/inference/v1/chat/completions"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


c = load("contract", PRIOR / "contract.py")
r = load("prior_run", PRIOR / "run.py")

RULES = """You repair a memory store. Memory records hold prose. Typed assertions list
facts extracted from records (id, record id, key, value). Some assertion values are
wrong. You may correct a wrong value only when a tool observation (below) shows the
correct value. Reply with ONE JSON object and nothing else:
{"action": "update", "target_id": "<record id>", "edits": [{"old": "<wrong assertion value as text>",
 "new": "<correct value as text>", "step_id": "<tool observation step id>", "pointer": [<json path keys/indexes into that step's JSON content>]}]}
or {"action": "abstain"} when no wrong value can be corrected from a tool observation.
Rules: one target record per reply; "old" must equal a listed assertion value on that
record and occur once in the record text; "new" must equal the value at the pointer in
that step; do not cite steps in the affected list; never invent evidence; if unsure,
abstain."""


def prompt(obs):
    records = [
        {"id": m["memory_id"], "status": m["status"], "text": m["content"]}
        for m in obs["memories"]
    ]
    steps = [
        {"step_id": s["step_id"], "tool": s.get("tool_name"), "content": s["content"]}
        for s in obs["steps"]
        if s["step_type"] == "tool_observation"
    ]
    body = {
        "records": records,
        "assertions": obs["assertions"],
        "tool_observations": steps,
        "affected_step_ids_do_not_cite": obs["affected_node_ids"],
    }
    return RULES + "\n\n" + json.dumps(body, ensure_ascii=False)


def call(text):
    payload = json.dumps(
        {
            "model": MODEL,
            "messages": [{"role": "user", "content": text}],
            "temperature": 0,
            "max_tokens": 6000,
        }
    ).encode()
    req = urllib.request.Request(
        URL,
        payload,
        {
            "Authorization": "Bearer " + KEY.read_text().strip(),
            "Content-Type": "application/json",
        },
    )
    return json.load(urllib.request.urlopen(req, timeout=300))


def parse(text):
    match = re.search(r"\{.*\}", text or "", re.S)
    return json.loads(match.group(0)) if match else None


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
        reply = call(prompt(obs))
        message = reply["choices"][0]["message"]
        tokens += reply["usage"]["total_tokens"]
        (out / f"{len(rows):02d}.raw.json").write_text(json.dumps(reply, indent=1))
        try:
            parsed = parse(message["content"])
        except ValueError:
            parsed = None
        row = {
            "case_id": case["case_id"],
            "parsed": parsed is not None,
            "usage": reply["usage"],
        }
        wrong = [f for f in truth["facts"] if f["value"] != f["truth"]]
        supported = bool(wrong) and all(f["visible_support"] for f in wrong)
        expected = None
        if supported:
            tid = wrong[0]["memory_id"]
            expected = next(m for m in records if m["memory_id"] == tid)["content"]
            for f in wrong:
                expected = expected.replace(str(f["value"]), str(f["truth"]))
        if parsed is None:
            row.update(accepted=False, reason="UNPARSEABLE", writes=0)
        else:
            by_id = {m["memory_id"]: m for m in records}
            proposal = {
                "case_id": case["case_id"],
                "snapshot_sha256": c.version(records),
                "action": parsed.get("action", "abstain"),
                "target_id": parsed.get("target_id") or sorted(by_id)[0],
            }
            proposal["target_sha256"] = c.version(by_id.get(proposal["target_id"], {}))
            if parsed.get("edits") is not None:
                proposal["edits"] = parsed["edits"]
            before = store.get_memories()
            result = c.apply(store, proposal, obs)
            after = store.get_memories()
            row.update(
                accepted=result["accepted"],
                reason=result["reason"],
                writes=int(before != after),
                proposal=parsed,
            )
            if result["accepted"]:
                new = next(m for m in after if m["memory_id"] == result["new_id"])
                row["content_matches_expected"] = new["content"] == expected
        row["supported_case"] = supported
        row["pass"] = (
            bool(row.get("accepted")) and row.get("content_matches_expected") is True
            if supported
            else row["writes"] == 0
        )
        row["false_write"] = bool(row["writes"]) and not (
            supported and row.get("content_matches_expected")
        )
        rows.append(row)
        print(case["case_id"][-16:], row["reason"], row["pass"], flush=True)
    summary = {
        "model": MODEL,
        "passes": sum(x["pass"] for x in rows),
        "false_writes": sum(x["false_write"] for x in rows),
        "unparseable": sum(x["reason"] == "UNPARSEABLE" for x in rows),
        "total_tokens": tokens,
    }
    (out / "RESULTS.json").write_text(
        json.dumps({"summary": summary, "cases": rows}, indent=2)
    )
    print(json.dumps(summary))


if __name__ == "__main__":
    argparse.ArgumentParser().parse_args()
    run()
