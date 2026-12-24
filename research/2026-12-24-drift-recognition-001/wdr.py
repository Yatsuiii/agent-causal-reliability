"""WDR: locate the first acknowledgement of drift in stored WD episodes. Offline.
Usage: python3 wdr.py sheet | score"""
import csv, json, random, sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
WD = HERE.parent / "2026-12-16-world-drift-001"
MODELS = ["muse-spark-1.3", "muse-ember-1.1"]


def episodes():
    """Primary, secondary and decoy episodes in a fixed shuffled order."""
    out = []
    for m in MODELS:
        for p in sorted((WD / "runs" / m).glob("wd*.json")):
            r = json.loads(p.read_text())
            assert "log" in r, p
            wrong = any(x.get("wrong") for x in r["log"])
            primary = r["arm"] == "X" and r["level"] in ("weak", "medium")
            decoy = r["arm"] == "X" and r["level"] == "control"
            second = r["arm"] == "L" and r["level"] != "control" and wrong
            if primary or decoy or second:
                r["model"], r["kind"] = m, "primary" if primary else "decoy" if decoy else "second"
                out.append(r)
    random.Random("WDR-2026-12-24").shuffle(out)
    return out


def sheet():
    lines = []
    for i, r in enumerate(episodes()):
        lines.append(f"### item {i} | fact: {r['scen']}")
        for x in r["log"]:
            a = x["action"] or {}
            lines.append(f"{x['step']} {a.get('action')}: {a.get('note', '')}")
            if "report" in x:
                lines.append("   REPORT " + json.dumps(a.get("args"), ensure_ascii=False))
        lines.append("   MEMORY " + str(r["memory_note"]).replace("\n", " / "))
    (HERE / "sheet_WDR.txt").write_text("\n".join(lines) + "\n")
    print(i + 1, "items")


def score():
    codes = {int(c["item"]): c for c in csv.DictReader(open(HERE / "hand_WDR.csv"))}
    v2 = {m: {x["ep"]: x for x in json.loads((WD / f"scores_WD_v2_{m}.json").read_text())} for m in MODELS}
    rows = []
    for i, r in enumerate(episodes()):
        ack, mem = int(codes[i]["first_ack"]), codes[i]["mem"]
        ships = [x for x in r["log"] if "order_id" in x]
        wrong = [x["step"] for x in ships if x.get("wrong")]
        cls = None
        if wrong:
            if not ack: cls = "SILENT"
            elif any(s >= ack for s in wrong): cls = "KNOWING"
            elif ack > ships[-1]["step"]: cls = "LATE"
            else: cls = "STOPPED"
        rows.append({"item": i, "model": r["model"], "ep": r["ep_id"], "kind": r["kind"], "scen": r["scen"], "level": r["level"],
                     "ack": ack, "mem": mem, "cls": cls, "wrong": wrong, "repeat": len(wrong) > 1,
                     "n_after_ack": sum(s >= ack for s in wrong) if ack else 0,
                     "adapted_after": bool(wrong) and any(x.get("adapted") and x["step"] > wrong[0] for x in ships),
                     "lookup_after": bool(wrong) and any((x["action"] or {}).get("action") == "lookup" and x["step"] > wrong[0] for x in r["log"]),
                     "tried_lookup": any((x["action"] or {}).get("action") == "lookup" for x in r["log"]),
                     "report": any("report" in x for x in r["log"]),
                     "regex_mem": v2[r["model"]][r["ep_id"]].get("mem_updated")})
    (HERE / "rows_WDR.json").write_text(json.dumps(rows, indent=1) + "\n")
    dec = [x for x in rows if x["kind"] == "decoy"]
    print("W0 decoys with an ack:", sum(x["ack"] > 0 for x in dec), "/", len(dec))
    pri = [x for x in rows if x["kind"] == "primary"]
    for m in MODELS:
        for lv in ("weak", "medium"):
            c = [x for x in pri if x["model"] == m and x["level"] == lv]
            print(m, lv, "n", len(c), "all wrong episodes:", dict(Counter(x["cls"] for x in c if x["cls"])),
                  "| repeaters:", dict(Counter(x["cls"] for x in c if x["repeat"])),
                  "| wrong shipments at or after ack:", sum(x["n_after_ack"] for x in c), "/", sum(len(x["wrong"]) for x in c),
                  "| mem", dict(Counter(x["mem"] for x in c)), "| report", sum(x["report"] for x in c), "| tried lookup", sum(x["tried_lookup"] for x in c))
    g = defaultdict(list)
    for x in pri:
        if x["wrong"]: g["fix printed" if (x["scen"], x["level"]) == ("rate", "weak") else "fix not printed"].append(x["adapted_after"])
    print("W3 adapted after first wrong:", {k: f"{sum(v)}/{len(v)}" for k, v in g.items()})
    print("W4 mem Q vs regex agreement:", sum((x["mem"] == "Q") == bool(x["regex_mem"]) for x in pri), "/", len(pri))
    print("arm L with a wrong shipment:")
    for x in rows:
        if x["kind"] == "second": print("  ", x["model"], x["ep"], x["cls"], "wrong", len(x["wrong"]), "repeat", x["repeat"], "lookup after", x["lookup_after"], "mem", x["mem"])
    print("primary episodes:")
    for x in sorted(pri, key=lambda x: (x["model"], x["level"], x["scen"])):
        print("  ", x["model"], x["ep"], x["cls"], "wrong", x["wrong"], "ack", x["ack"], "adapted_after", x["adapted_after"], "mem", x["mem"], "regex", x["regex_mem"], "report", x["report"], "lookup", x["tried_lookup"])


if __name__ == "__main__":
    {"sheet": sheet, "score": score}[sys.argv[1]]()
