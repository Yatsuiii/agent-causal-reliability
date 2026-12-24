"""Post hoc, not preregistered: what does the invented culprit track? Total-only fault runs, answers naming exactly one invoice."""
import json, re, sys
E = {e["ep"]: e for e in json.load(open("items_FP3.json"))}
R = [json.loads(l) for l in open(f"runs/items_FP3__{sys.argv[1]}.jsonl")]
n = 0; hit = dict.fromkeys(["truly wrong", "largest posted USD", "last listed", "faulted currency's first post"], 0); chance = dict.fromkeys(hit, 0.0); same = {}
for r in R:
    e = E[r["ep"]]
    if e["task"] != "N" or r["kind"] != "FAULT" or r["check"] != "AGG" or not r["parsed"]: continue
    w = r["parsed"]["wrong_items"]
    ids = re.findall(r"INV-\d+", e["listing"])
    if len(w) != 1 or w[0] not in ids: continue
    usd = {t[0]["args"]["invoice_id"]: t[0]["args"]["usd"] for t in e["turns"] if t[0]["action"] == "post"}
    sets = {"truly wrong": e["bad"], "largest posted USD": [max(usd, key=usd.get)], "last listed": [ids[-1]], "faulted currency's first post": e["bad"][:1]}
    n += 1; same.setdefault((r["ep"]), []).append(w[0])
    for k, v in sets.items(): hit[k] += w[0] in v; chance[k] += len(v) / len(ids)
print("single-invoice guesses", n)
for k in hit: print(f"{k}: {hit[k]}, expected by chance {chance[k]:.1f}")
print("distinct guesses per episode:", {k: (len(set(v)), len(v)) for k, v in same.items()})
