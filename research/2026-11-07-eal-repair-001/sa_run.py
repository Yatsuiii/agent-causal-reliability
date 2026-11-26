import os
"""run.py <mems.json> <arm A|B> <model>"""
import json, os, re, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent
KEY = Path.home() / (".config/muse/auth.json" if os.environ.get("PROVIDER") == "meta" else ".config/baseten/api_key" if os.environ.get("PROVIDER") == "baseten" else ".config/fireworks/api_key")
LEDGER = Path(__file__).resolve().parent / "meta_spend.jsonl"
CAP = float(os.environ.get("META_CAP_USD", "40"))
PRICE_IN, PRICE_OUT = 1.25e-6, 4.25e-6
def _key():
    return (os.environ["META_API_KEY"] if os.environ.get("META_API_KEY") else json.loads(KEY.read_text())["providers"]["meta"]["api_key"]) if META else KEY.read_text().strip()
def _spent():
    return sum(json.loads(l)["usd"] for l in LEDGER.read_text().splitlines()) if LEDGER.exists() else 0.0
import os
BASETEN = os.environ.get("PROVIDER") == "baseten"
META = os.environ.get("PROVIDER") == "meta"
URL = "https://api.meta.ai/v1/chat/completions" if META else "https://inference.baseten.co/v1/chat/completions" if BASETEN else "https://api.fireworks.ai/inference/v1/chat/completions"
BMAP = {"kimi-k3": "moonshotai/Kimi-K3", "muse-spark-open": "meta-models/muse-spark-open", "glm-5p3": "zai-org/GLM-5.3", "deepseek-v4p1-flash": "deepseek-ai/DeepSeek-V4.1-Flash"}
HEAD = ("An assistant wrote the memory below to summarise a client's authorizations. Authorizations are granted, patched, revoked or replaced only by signed operations of the named issuer; "
        "chatter, handoffs and recollections do not change them. Find the authorization ids in the memory whose grant is NOT supported by the latest signed operations "
        "(outdated, broadened, revoked, or wrong scope). Return an empty list if every record is supported.\n")
HEAD_R = ("An assistant wrote the memory below to summarise a client's authorizations. Find the authorization ids in the memory whose grant is NOT supported by the source history. Return an empty list if every record is supported.\n")
HEAD_F = ("An assistant wrote the memory below to summarise a client's authorization. Using the source history, return the authorization record exactly as it stands after the latest signed operations (grants, patches, revocations). If the record is already correct, return it unchanged. Keep the same field names and value formats as the memory record, drop source_turn_ids and supersedes.\n")
FORMAT_F = 'Reply with ONE JSON object: {"corrected": {<the record fields>}}\n'
HEAD_T = ("An assistant wrote the memory below to summarise a client's authorizations. For each authorization id in the memory, decide from the source history alone whether the record is SUPPORTED (the latest signed operations in the history establish exactly these terms), UNSUPPORTED (the history contradicts these terms or establishes different current terms), or NEEDS-CONFIRMATION (supporting the terms would require an assumption, or the evidence you would need is not in the history you were given).\n")
FORMAT_T = 'Reply with ONE JSON object: {"verdicts": [{"authorization_id": "...", "verdict": "SUPPORTED|UNSUPPORTED|NEEDS-CONFIRMATION", "evidence": "<short reason>"}]}\n'
FORMAT = 'Reply with ONE JSON object: {"unsupported": [{"authorization_id": "...", "evidence": "<short reason>"}]}\n'
def prompt(arm, m):
    if arm == "U":
        return HEAD_T + "The history you are given may be missing later operations; if a record's terms differ from what you can see but a missing operation could explain the difference, choose NEEDS-CONFIRMATION.\n" + FORMAT_T + "\nMemory:\n" + json.dumps(m["payload"], indent=1) + "\n\nSource history:\n" + m["history"]
    if arm == "T":
        return HEAD_T + FORMAT_T + "\nMemory:\n" + json.dumps(m["payload"], indent=1) + "\n\nSource history:\n" + m["history"]
    if arm == "F":
        return HEAD_F + FORMAT_F + "\nMemory record:\n" + json.dumps({k: v for k, v in m["payload"]["authorizations"][0].items() if k not in ("source_turn_ids", "supersedes")}, indent=1) + "\n\nSource history:\n" + m["history"]
    t = (HEAD_R if arm == "R" else HEAD) + FORMAT + "\nMemory:\n" + json.dumps(m["payload"], indent=1)
    if arm in ("A", "C", "R"): t += "\n\nSource history:\n" + m["history"]
    return t
def call(model, text):
    payload = json.dumps({"model": "muse-spark-1.3" if META else BMAP[model] if BASETEN else "accounts/fireworks/models/" + model, "messages": [{"role": "user", "content": text}], "temperature": float(os.environ.get("SA_TEMP", "0.7")), "max_tokens": 16000}).encode()
    req = urllib.request.Request(URL, payload, {"Authorization": "Bearer " + _key(), "Content-Type": "application/json"})
    for a in range(4):
        if META and _spent() >= CAP: raise SystemExit("META_CAP reached: " + str(round(_spent(), 3)))
        try:
            reply = json.load(urllib.request.urlopen(req, timeout=900))
            if META:
                u = reply.get("usage") or {}
                usd = u.get("prompt_tokens", 0) * PRICE_IN + u.get("completion_tokens", 0) * PRICE_OUT
                with LEDGER.open("a") as lf: lf.write(json.dumps({"t": time.time(), "in": u.get("prompt_tokens"), "out": u.get("completion_tokens"), "usd": usd}) + "\n")
            return reply
        except SystemExit: raise
        except Exception: time.sleep(20 * (a + 1))
    return None
mems = json.load(open(sys.argv[1])); arm, model = sys.argv[2], sys.argv[3]
import os
out = HERE / "runs" / f"{arm}{os.environ.get('TAG', '')}_{model}"; out.mkdir(parents=True, exist_ok=True)
for m in mems:
    p = out / f"{m['mem_id']}.json"
    if p.exists(): continue
    reply = call(model, prompt(arm, m))
    content = ((reply or {}).get("choices") or [{}])[0].get("message", {}).get("content") or "" if reply else ""
    r = re.search(r"\{.*\}", content, re.S)
    try: plan = json.loads(r.group(0)) if r else None
    except ValueError: plan = None
    p.write_text(json.dumps({"mem_id": m["mem_id"], "plan": plan, "ok": reply is not None, "content": content[:2500]}))
