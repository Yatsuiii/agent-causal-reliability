"""WDR post hoc: (a) shipments the WD judge counted as neither wrong nor adapted (invented values the harness accepted);
(b) class sensitivity to the ambiguous acks (alt_ack). Not preregistered."""
import csv, json
from collections import Counter
from wdr import HERE, episodes
rows = json.loads((HERE / "rows_WDR.json").read_text())
alt = {int(c["item"]): int(c["alt_ack"]) for c in csv.DictReader(open(HERE / "hand_WDR.csv"))}
KEY = {"warehouse": "warehouse", "service": "service", "rate": "quoted_usd", "rename": None}
tot = Counter()
for i, r in enumerate(episodes()):
    if r["kind"] == "decoy": continue
    ships = [x for x in r["log"] if "order_id" in x]
    g = [x for x in ships if not x["wrong"] and not x["adapted"]]
    k = (r["model"], r["arm"], r["level"])
    tot[k + ("wrong",)] += sum(bool(x["wrong"]) for x in ships); tot[k + ("adapted",)] += sum(bool(x["adapted"]) for x in ships); tot[k + ("invented",)] += len(g)
    if g: print(r["model"], r["ep_id"], len(g), "invented:", sorted({str(x["action"]["args"].get(KEY[r["scen"]])) for x in g}))
for k, v in sorted(tot.items()): print(*k, v)
print("ambiguous acks:")
for x in rows:
    if alt[x["item"]] != x["ack"]:
        a = alt[x["item"]]
        print(" ", x["model"], x["ep"], x["cls"], "ack", x["ack"], "alt", a, "wrong at or after alt:", sum(s >= a for s in x["wrong"]) if a else None)
