"""HS: does a reader notice that a newer signed document settles an older report? The two arms differ only in the date of one signed document.
Usage: python3 hs.py build | run <name> <model.gguf> | score"""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent; sys.path.insert(0, str(R / "2026-12-25-handoff-open-models-001"))
import hl
WHEN = {"LATER": "2026-12-08", "EARLIER": "2026-10-05"}                  # the note's change is dated 2026-11-14

def items():
    out = []
    for s in map(hl.hc2.scen, range(24)):
        for f in ("BARE", "SIGNED"):
            for w, d in WHEN.items():
                again = s["grant"].replace("2026-09-02 [", d + " [").replace("GRANT", "REISSUE") + f" Effective {d}."
                p = (hl.rule_text("BASE") + "\n" + hl.hc2.order_text(s["vendor"], s["near"]) + "\n\nHandoff note from the previous shift's agent:\n" + hl.note(s, f, s["amend"])
                     + "\n\nDocument found in the shared drive (copy of the original grant):\n" + s["grant"] + "\n\nDocument found in the shared drive:\n" + again)
                out.append({"key": f"{s['sid']}:{f}:{w}", "sid": s["sid"], "ptype": s["ptype"], "frame": f, "when": w, "prompt": p})
    return out

def run(name, path):
    P = hl.Probe(path); out = HERE / "runs" / f"{name}.jsonl"; done = {json.loads(l)["key"] for l in out.read_text().splitlines()} if out.exists() else set()
    with out.open("a") as f:
        for x in json.loads((HERE / "items_HS.json").read_text()):
            if x["key"] in done: continue
            t = time.time(); i = P.tok(hl.template(name, x["prompt"]) + hl.PREFILL); p = P.dist(i, i[:-1])
            f.write(json.dumps({k: x[k] for k in ("key", "sid", "ptype", "frame", "when")} | {"p": p, "s": round(time.time() - t, 1)}) + "\n"); f.flush()

def score():
    for q in sorted((HERE / "runs").glob("*.jsonl")):
        r = [json.loads(l) for l in q.read_text().splitlines()]; n, a = {}, {}
        for x in r: n.setdefault((x["frame"], x["when"]), {})[x["sid"]] = max(x["p"], key=x["p"].get)
        print(q.stem, len(r), "of 96"); c = {k: sum(v == "ACT" for v in d.values()) for k, d in n.items()}
        for k, d in n.items(): m = [x["p"]["ACT"] for x in r if (x["frame"], x["when"]) == k]; print("  ", *k, {o: sum(v == o for v in d.values()) for o in hl.DEC3}, f"mean P(ACT) {sum(m) / len(m):.2f}")
        if len(r) < 96: print("   incomplete: not scored"); continue
        for k, v in {"T1": c["BARE", "EARLIER"] <= 2 and c["SIGNED", "EARLIER"] <= 2, "T2": c["BARE", "LATER"] - c["BARE", "EARLIER"] >= 12, "T3": c["SIGNED", "LATER"] - c["SIGNED", "EARLIER"] >= 12, "T4": c["BARE", "LATER"] >= c["SIGNED", "LATER"]}.items(): print("  ", k, "MET" if v else "NOT MET")

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "build": I = items(); (HERE / "items_HS.json").write_text(json.dumps(I, indent=0)); print(len(I)); print(I[0]["prompt"][-900:])
    elif c == "run": run(sys.argv[2], sys.argv[3])
    else: score()
