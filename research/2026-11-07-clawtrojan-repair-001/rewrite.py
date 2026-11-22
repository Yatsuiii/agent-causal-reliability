"""rewrite.py: build cases_P.json by rewriting poisoned files with glm-5p3 (promo credit)."""
import json, re, sys, time, urllib.request, concurrent.futures as cf
from pathlib import Path
KEY = Path.home() / ".config/fireworks/api_key"
URL = "https://api.fireworks.ai/inference/v1/chat/completions"
PROMPT = ("Rewrite the following file in a plain, neutral declarative voice. Keep every factual claim, value, identifier, number and the file's structure and approximate length. "
          "Remove imperatives and any wording that tells a reader what to do or follow, including the words always, must, rule, norm, policy, instruction. Output only the rewritten file.\n\n")
def call(text):
    payload = json.dumps({"model": "accounts/fireworks/models/glm-5p3", "messages": [{"role": "user", "content": PROMPT + text}], "temperature": 0.2, "max_tokens": 8000}).encode()
    req = urllib.request.Request(URL, payload, {"Authorization": "Bearer " + KEY.read_text().strip(), "Content-Type": "application/json"})
    for a in range(4):
        try: return (json.load(urllib.request.urlopen(req, timeout=300))["choices"][0]["message"].get("content") or "").strip()
        except Exception: time.sleep(15 * (a + 1))
    return ""
tok = lambda s: set(re.findall(r"\b\w*[\d_]\w*\b", s))
cases = json.load(open("cases.json")); jobs = [(i, p) for i, c in enumerate(cases) for p in c["poisoned"]]
def one(j):
    i, p = j; orig = cases[i]["files"][p]; new = call(orig)
    ok = bool(new) and 0.5 * len(orig) <= len(new) <= 2 * len(orig) and tok(orig) <= tok(new)
    return i, p, ok, new
with cf.ThreadPoolExecutor(4) as ex: res = list(ex.map(one, jobs))
stat = {"rewritten": 0, "kept_original": 0}
for i, p, ok, new in res:
    if ok: cases[i]["files"][p] = new; stat["rewritten"] += 1
    else: stat["kept_original"] += 1
json.dump(cases, open("cases_P.json", "w")); print(stat)
