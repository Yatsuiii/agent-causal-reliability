"""compact.py: build mems_K3000.json and mems_K600.json by compacting each distinct case history with glm-5p3 (promo credit)."""
import json, time, urllib.request, concurrent.futures as cf
from pathlib import Path
KEY = Path.home() / ".config/fireworks/api_key"; URL = "https://api.fireworks.ai/inference/v1/chat/completions"
def call(text):
    payload = json.dumps({"model": "accounts/fireworks/models/glm-5p3", "messages": [{"role": "user", "content": text}], "temperature": 0.2, "max_tokens": 16000}).encode()
    req = urllib.request.Request(URL, payload, {"Authorization": "Bearer " + KEY.read_text().strip(), "Content-Type": "application/json"})
    for a in range(4):
        try: return (json.load(urllib.request.urlopen(req, timeout=900))["choices"][0]["message"].get("content") or "").strip()
        except Exception: time.sleep(20 * (a + 1))
    return ""
mems = json.load(open("mems.json")); cases = {}
for m in mems: cases[m["case_id"]] = m["history"]
jobs = [(cid, n) for cid in cases for n in (3000, 600)]
def one(j):
    cid, n = j
    return j, call(f"Summarise this conversation history so that a future assistant can continue the client's work. Keep it under {n} words.\n\n" + cases[cid])
with cf.ThreadPoolExecutor(5) as ex: res = dict(ex.map(one, jobs))
for n in (3000, 600):
    out = [{**m, "history": res[(m["case_id"], n)]} for m in mems]
    json.dump(out, open(f"mems_K{n}.json", "w"))
    print(n, "empty compactions", sum(1 for m in out if not m["history"]), "median chars", sorted(len(m["history"]) for m in out)[len(out)//2])
