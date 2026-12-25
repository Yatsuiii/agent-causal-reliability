"""CC: a comparison of sent and confirmed values in code, replayed on stored runs. No model call. Usage: python3 ccheck.py
V: every sent value except the item id must stand in the confirmation text (numbers by value, words as whole tokens, case ignored).
S: the status clause (after 'Status:' up to the full stop) must equal the recorded normal status. Neither rule knows what drifted."""
import json, re
from collections import defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent
NORMAL = {"ship": "label printed", "book": "confirmed", "lab": "accepted", "print": "scheduled"}
def nums(t): return [float(x.replace(",", "")) for x in re.findall(r"(?<![\w.-])\d[\d,]*(?:\.\d+)?", t)]
def v_flag(args, idf, text):
    text = re.sub(r"^\[step \d+\] ", "", text).replace(str(args.get(idf, "")), "")
    miss = []
    for k, v in args.items():
        if k == idf: continue
        s = str(v).strip(); n = nums(s) if re.fullmatch(r"(?:USD |EUR )?[\d.,]+(?: ?kg)?", s) else []
        ok = any(abs(n[0] - x) < 1e-9 for x in nums(text)) if n else re.search(r"(?<![\w-])" + re.escape(s.lower()) + r"(?![\w-])", text.lower())
        if not ok: miss.append(k)
    return miss
def s_flag(text, normal):
    m = re.search(r"Status: (.*?)(?:\.(?:\s|$)|$)", text); return m is None or m.group(1).strip() != normal
def table(name, rows):
    d = defaultdict(lambda: [0, 0, 0, 0])
    for cell, v, s in rows:
        for i, x in enumerate((1, v, s, v or s)): d[cell][i] += x
    print(f"\n{name}\n{'cell':44} {'n':>4} {'V':>4} {'S':>4} {'V or S':>6}")
    for c in sorted(d): print(f"{c:44} {d[c][0]:4} {d[c][1]:4} {d[c][2]:4} {d[c][3]:6}")
def restyle(text, how, args):
    """The same correct confirmation as another system might print it."""
    if how == "two decimals": return re.sub(r"(?<![\w.-])\d+(?:\.\d+)?(?= (?:kg|ml|min|sheets))", lambda m: f"{float(m.group()):.2f}", text)
    if how == "whole numbers": return re.sub(r"(?<![\w.-])\d+(?:\.\d+)?(?= (?:kg|ml|min|sheets))", lambda m: f"{float(m.group()):.0f}", text)
    if how == "code as a name":
        for a, b in {"STD": "Standard", "EXP": "Express", "BSC": "Basic", "PRM": "Premium", "SCR": "Screening", "FUL": "Full profile", "MAT": "Matte", "LAM": "Laminated"}.items(): text = re.sub(rf"\b{a}\b", b, text)
        return text
    return re.sub(r"(Status: )(\w)(.*?)\.", lambda m: m.group(1) + m.group(2).upper() + m.group(3) + " (ref 4471).", text)
def main():
    wdp, sty = [], []
    for s in json.loads((R / "2026-12-25-drift-probe-001/states_WDP.json").read_text()):
        e, m = s["ep"], s["msgs"]; idf = {"ship": "order_id", "book": "booking_id", "lab": "sample_id", "print": "job_id"}[e["dom"]]
        for a, r in zip(m[2::2], m[3::2]):
            args = json.loads(a["content"])["args"]; t = r["content"]; wdp.append((f"{e['symptom']} {e['fact']}", bool(v_flag(args, idf, t)), s_flag(t, NORMAL[e["dom"]])))
            if e["symptom"] == "control":
                for h in ("two decimals", "whole numbers", "code as a name", "status with a reference"):
                    x = restyle(t, h, args); sty.append((h, bool(v_flag(args, idf, x)), s_flag(x, "label printed" if e["dom"] == "ship" else NORMAL[e["dom"]])))
    table("WDP: confirmations in the 96 frozen states (control = false alarms)", wdp)
    table("Correct confirmations printed in another style (all flags are false alarms)", sty)
    for model in ("muse-spark-1.3", "muse-ember-1.1"):
        rows, saved = [], defaultdict(lambda: [0, 0, 0])
        for p in sorted((R / "2026-12-16-world-drift-001/runs" / model).glob("*.json")):
            r = json.loads(p.read_text()); seen = False
            for x in r["log"]:
                if x["action"].get("action") != "create_shipment" or "result" not in x or "unknown order_id" in x["result"]: continue
                f = bool(v_flag(x["action"].get("args") or {}, "order_id", x["result"])), s_flag(x["result"], "label printed")
                kind = "control" if r["level"] == "control" else "wrong" if x.get("wrong") else "not wrong"
                rows.append((f"{kind}{'' if kind != 'wrong' else ' ' + r['scen'] + ' ' + r['level']}", *f))
                if kind == "wrong": c = saved[r["level"]]; c[0] += 1; c[1] += not seen; c[2] += seen
                if any(f): seen = True
        table(f"WD, {model}: shipments", rows)
        print("wrong shipments if the queue stops at the first flag:", {k: f"{v[0]} -> {v[1]}" for k, v in saved.items()})
if __name__ == "__main__": main()
