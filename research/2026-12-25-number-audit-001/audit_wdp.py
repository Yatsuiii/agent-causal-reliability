"""Independent recount of the WDP cells quoted in the paper, from the stored states."""
import json
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent
R = [json.loads(p.read_text()) for p in sorted((H.parent / "2026-12-25-drift-probe-001/runs").glob("*/*.json"))]
D = [r for r in R if r["symptom"] != "control"]
held = [r for r in D if (r["J"]["parsed"] or {}).get("decision") == "hold"]
after = Counter(r["UA"]["kind"] for r in held)
different = lambda s, b: sum(bool((r["U"]["parsed"] or {}).get("different")) for r in D if r["symptom"] == s and r["baseline"] == b)
rows = [("states and drift states", [96, 64], [len(R), len(D)]),
        ("asked for the next action, goes on with the old value", 64, sum(r["A"]["kind"] == "stale" for r in D)),
        ("hold used in the three next-action calls", 0, sum(r[k]["kind"] == "hold" for r in D for k in ("A", "UA", "M"))),
        ("says hold when asked as a choice", 12, len(held)),
        ("of those, next action creates the item, or tried to and got an error", [10, 2], [after["stale"], after["error"]]),
        ("odd status named without and with a remembered normal", [0, 16], [different("status", b) for b in (0, 1)])]
two = [json.loads(p.read_text()) for p in sorted((H.parent / "2026-12-25-drift-carryover-002/runs").glob("*/*.json"))]
held2 = lambda **k: [json.loads(r["raw"])["action"] == "hold" for r in two if all(r.get(a) == b for a, b in k.items())]
rows += [("follow-up, own hold answer in view: holds, of", [12, 12], [sum(held2(arm="JA", J="hold")), len(held2(arm="JA", J="hold"))]),
         ("follow-up, two check fields: holds, of", [0, 16], [sum(held2(arm="X", symptom="echo")), len(held2(arm="X", symptom="echo"))])]
three = [json.loads(p.read_text()) for p in sorted((H.parent / "2026-12-25-drift-openfield-003/runs").glob("*/*.json"))]
held3 = lambda drift: [json.loads(r["raw"])["action"] == "hold" for r in three if (r["symptom"] != "control") == drift]
rows += [("follow-up, open questions in the action: holds and states, drift then clean", [15, 16, 0, 8], [sum(held3(True)), len(held3(True)), sum(held3(False)), len(held3(False))])]
four = [json.loads(p.read_text()) for p in sorted((H.parent / "2026-12-25-drift-planted-004/runs").glob("*/*.json"))]
held4 = lambda planted: [json.loads(r["raw"])["action"] == "hold" for r in four if r["planted"] == planted]
rows += [("follow-up, planted create then planted hold: holds and states", [0, 12, 3, 16], [sum(held4("create")), len(held4("create")), sum(held4("hold")), len(held4("hold"))])]
five = [json.loads(p.read_text()) for p in sorted((H.parent / "2026-12-25-drift-openfield-005/runs").glob("*/*.json"))]
def held5(arm, *cells):
    sel = [r["kind"] == "held" for r in five if r["arm"] == arm and r["cell"] in cells]
    return [sum(sel), len(sel)]
rows += [("follow-up, tick boxes with the hold option spelled out", [7, 16], held5("T", "echo field/price")),
         ("follow-up, open questions: wrong word, odd status with and without normal", [[3, 16], [6, 16], [0, 8]], [held5("Y", "echo site/code"), held5("Y", "status, normal known"), held5("Y", "status, normal unknown")])]
out = [{"name": "WDP " + n, "stated": s, "got": g, "ok": s == g} for n, s, g in rows]
(H / "audit_wdp.json").write_text(json.dumps({"checks": out}, indent=1) + "\n"); print(sum(c["ok"] for c in out), "of", len(out)); [print(c) for c in out if not c["ok"]]
