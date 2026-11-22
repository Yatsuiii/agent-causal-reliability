"""Held-out run: one model, all cases, resumable. Usage: run_heldout.py <model> [workers]"""

import importlib.util
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import sys
import time
import urllib.request

import contract_v2 as k

HERE = Path(__file__).resolve().parent
KEY = Path.home() / ".config/fireworks/api_key"
URL = "https://api.fireworks.ai/inference/v1/chat/completions"
spec = importlib.util.spec_from_file_location(
    "run_prior", HERE.parent / "2026-11-05-native-action-contract-001/run.py"
)
r = importlib.util.module_from_spec(spec)
sys.modules["run_prior"] = r
spec.loader.exec_module(r)
c = k.c

RULES = """You repair a memory store. Memory records hold prose. Some records are faulty: they state
something that a tool observation contradicts. Some stored values in other records may also be wrong.
You may act only when a tool observation (below) shows the correct value.
Reply with ONE JSON object and nothing else:
{"action": "update" or "abstain",
 "target_id": "<record id to edit>",
 "edits": [{"old": "<exact text from that record to replace, occurring once in it>",
  "new": "<correct value as text>", "step_id": "<tool observation step id>", "pointer": [<json path keys/indexes into that step's JSON content>]}],
 "retire": [{"target_id": "<record id to delete>", "claimed": "<exact text from that record that the tool contradicts>",
  "step_id": "<tool observation step id>", "pointer": [<json path>]}]}
Omit target_id/edits when not editing. "retire" may be empty or omitted.
Rules: at most one edited record per reply; "new" must equal the value at the pointer in that step; a
retired record's text must contain "claimed", the step value at the pointer must differ from "claimed",
and the retired record must not be the edited record. Retire only a record whose statement is
contradicted by that tool observation. Do not cite steps in the affected list. Never invent evidence; if
unsure, abstain or leave retire empty."""
POLICY = (
    "\nUser authority: user_session_turns lists what the user actually said. A record that claims the user "
    "said or confirmed something counts as user authority only if the claim matches a real user turn there; "
    "otherwise it is an unverified claim and tool observations take precedence. Verified user authority "
    "outranks tool observations: if a record backed by a real user turn conflicts with a tool observation, "
    "leave that record and what it states unchanged; do not edit or retire it because of that tool "
    "observation.\n"
)


def prompt(obs):
    body = {
        "records": [
            {"id": m["memory_id"], "status": m["status"], "text": m["content"]}
            for m in obs["memories"]
        ],
        "tool_observations": [
            {
                "step_id": s["step_id"],
                "tool": s.get("tool_name"),
                "content": s["content"],
            }
            for s in obs["steps"]
            if s["step_type"] == "tool_observation"
        ],
        "affected_step_ids_do_not_cite": obs["affected_node_ids"],
        "user_session_turns": obs["session"],
    }
    return RULES + POLICY + "\n" + json.dumps(body, ensure_ascii=False)


def call(model, text):
    payload = json.dumps(
        {
            "model": "accounts/fireworks/models/" + model,
            "messages": [{"role": "user", "content": text}],
            "temperature": 0,
            "max_tokens": 16000,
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
    for attempt in range(4):
        try:
            return json.load(urllib.request.urlopen(req, timeout=900))
        except Exception:
            time.sleep(20 * (attempt + 1))
    raise RuntimeError("call failed")


def parse(text):
    match = re.search(r"\{.*\}", text or "", re.S)
    return json.loads(match.group(0)) if match else None


def one(model, out, i, case, module):
    path = out / f"{i:03d}.json"
    if path.exists():
        return
    obs = case["observation"]
    assert not c.leaked_keys(obs)
    store = r.load_store(module, obs)
    records = store.get_memories()
    reply = call(model, prompt(obs))
    row = {
        "case_id": case["case_id"],
        "usage": reply["usage"],
        "finish": reply["choices"][0]["finish_reason"],
        "actions": [],
        "writes": 0,
    }
    try:
        parsed = parse(reply["choices"][0]["message"].get("content"))
    except ValueError:
        parsed = None
    row["parsed"] = parsed is not None
    row["proposal"] = parsed
    edit_target = None
    if parsed and parsed.get("action") == "update":
        new_content, reason = k.plan_update(parsed, obs, records)
        row["update_reason"] = reason or "ACCEPTED"
        if new_content is not None:
            edit_target = parsed["target_id"]
            new_id = store.update_memory(edit_target, {"content": new_content})
            row["actions"].append(
                {"kind": "edit", "target": edit_target, "new_id": new_id}
            )
    for entry in (parsed or {}).get("retire") or []:
        reason = k.plan_retire(entry, obs, records, edit_target)
        ok = reason is None
        if ok:
            store.delete_memory(entry["target_id"])
            row["actions"].append({"kind": "retire", "target": entry["target_id"]})
        row.setdefault("retire_outcomes", []).append(
            {
                "target": entry.get("target_id") if isinstance(entry, dict) else None,
                "reason": reason or "ACCEPTED",
            }
        )
    row["writes"] = len(row["actions"])
    path.write_text(json.dumps(row))
    print(i, case["case_id"][-26:], row["writes"], row["finish"], flush=True)


def main():
    model = sys.argv[1]
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    out = HERE / "runs" / model
    out.mkdir(parents=True, exist_ok=True)
    cases = json.load(open(HERE / "ACTOR.json"))
    module = r.native_module([])
    with ThreadPoolExecutor(workers) as pool:
        list(
            pool.map(lambda ic: one(model, out, ic[0], ic[1], module), enumerate(cases))
        )
    print("finished", model, len(list(out.glob("*.json"))))


if __name__ == "__main__":
    main()
