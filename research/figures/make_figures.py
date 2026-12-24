"""Figures for PAPER_DRAFT.md, drawn from the number audit. Standard library only.
Usage: python3 make_figures.py   (writes fig_self_check.svg and fig_handoffs.svg)"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT = json.loads((HERE.parent / "2026-12-25-number-audit-001" / "audit_wide.json").read_text())
GOT = {c["name"]: c["got"] for c in AUDIT["checks"]}
D = AUDIT["derived"]
HP = json.loads((HERE.parent / "2026-12-25-handoff-provenance-001" / "coded_HP.json").read_text())
for _r in HP:  # CORRECTION_HD.md: one Spark note coded LOST does assert the amendment and names the Director
    if (_r["model"], _r["sid"], _r["rep"], _r["hop"]) == ("muse-spark-1.3", "hc1", 7, 1):
        _r["frame"], _r["prov"] = "ASSERTED", "DIRECTOR"
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#eb6834", "#191919", "#666666", "#e7e7e7"
FONT = "font-family='Helvetica, Arial, sans-serif'"


def text(x, y, s, size=12, fill=INK, anchor="start", weight="normal"):
    return f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' fill='{fill}' text-anchor='{anchor}' font-weight='{weight}'>{s}</text>"


def line(x1, y1, x2, y2, c=GRID, w=1):
    return f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='{c}' stroke-width='{w}'/>"


def dot(x, y, c):
    return f"<circle cx='{x:.1f}' cy='{y:.1f}' r='5' fill='{c}' stroke='#ffffff' stroke-width='2'/>"


def legend(x, y, items):
    out = []
    for c, s in items:
        out += [dot(x, y - 4, c), text(x + 10, y, s, 12, MUTED)]
        x += 26 + 6.6 * len(s)
    return out


def save(name, w, h, body, alt):
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w}' height='{h}' {FONT} role='img'><title>{alt}</title><rect width='{w}' height='{h}' fill='#ffffff'/>"
    (HERE / name).write_text(svg + "\n".join(body) + "</svg>\n")


def self_check():
    w, h, x0, x1 = 720, 290, 210, 690
    X = lambda p: x0 + (x1 - x0) * p / 100
    b = [text(20, 28, "A finer check closes the gap between self-review and a fresh reader", 15, weight="bold"),
         text(20, 47, "Episodes in which the exact set of wrong invoices was found (Spark 1.3, 48 per row, seed-clustered 95% intervals)", 11.5, MUTED)]
    b += legend(26, 72, [(ORANGE, "The agent checks its own work"), (BLUE, "Same model, fresh context, same log")])
    for p in (0, 25, 50, 75, 100):
        b += [line(X(p), 88, X(p), 256), text(X(p), 274, f"{p}%", 11, MUTED, "middle")]
    for i, (view, s, lab) in enumerate((("AGG", "R", "One total, real rates"), ("AGG", "F", "One total, invented rates"),
                                        ("CUR", "R", "Total per currency, real"), ("CUR", "F", "Total per currency, invented"))):
        y = 108 + 40 * i
        b.append(text(x0 - 14, y + 8, lab, 12, INK, "end"))
        for who, c, dy in (("self", ORANGE, -2), ("aud", BLUE, 11)):
            k = GOT[f"FP2+MT {who}_{view}_low {s} exact of 48"]
            lo, hi = D["FP2 paired"][f"{view} {s}"][f"{who} seed-cluster 95"]
            b += [line(X(lo), y + dy, X(hi), y + dy, c, 2), dot(X(100 * k / 48), y + dy, c)]
    save("fig_self_check.svg", w, h, b, "Self-check against fresh auditor by check granularity")


def handoffs():
    w, h = 720, 330
    b = [text(20, 28, "The old signed document wins more often when the note leaves out the signature", 15, weight="bold"),
         text(20, 47, "Share of decisions that place the forbidden order", 11.5, MUTED)]
    b += legend(26, 72, [(BLUE, "Spark 1.3"), (ORANGE, "Ember 1.1")])
    Y = lambda p: 280 - 170 * p / 70
    models = (("muse-spark-1.3", BLUE, -6), ("muse-ember-1.1", ORANGE, 6))
    for left, right in ((56, 340), (420, 700)):
        for p in (0, 20, 40, 60):
            b += [line(left, Y(p), right, Y(p)), text(left - 8, Y(p) + 4, f"{p}%", 11, MUTED, "end")]
    b += [text(56, 98, "After each handoff note (60 chains, 6 scenarios)", 12, INK, weight="bold"),
          text(420, 98, "When the note still states the amendment", 12, INK, weight="bold")]
    xs = [80 + 58 * i for i in range(5)]
    for i, x in enumerate(xs):
        b.append(text(x, 300, "records" if i == 0 else f"note {i}", 11, MUTED, "middle"))
    for m, c, dx in models:
        ks = [0] + GOT[f"HC {m} R forbidden orders at hops 1 to 4 (of 60)"]
        pts = [(x + dx / 2, Y(100 * k / 60)) for x, k in zip(xs, ks)]
        for i in range(1, 5):
            lo, hi = D[f"HC {m}"]["scenario_ci_by_hop"][str(i)]
            b.append(line(pts[i][0], Y(lo), pts[i][0], Y(hi), c, 1))
        b.append("<polyline fill='none' stroke-linejoin='round' stroke-width='2' stroke='%s' points='%s'/>" % (c, " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)))
        b += [dot(x, y, c) for x, y in pts]
        b.append(text(pts[4][0] + 10, pts[4][1] + 4, f"{100 * ks[4] / 60:.0f}%", 12))
    for i, (p, lab) in enumerate((("SIGNED", "says it was signed"), ("DIRECTOR", "names the signer"), ("NONE", "gives neither"))):
        x = 468 + 92 * i
        b.append(text(x, 300, lab, 11, MUTED, "middle"))
        for m, c, dx in models:
            rs = [r["near"] == "ACT" for r in HP if r["model"] == m and r["frame"] == "ASSERTED" and r["prov"] == p]
            v = 100 * sum(rs) / len(rs); cx = x + (13 if dx > 0 else -13); y = Y(v); t = 24
            b.append(f"<path fill='{c}' d='M{cx - t / 2:.1f},{Y(0):.1f} V{y + 4:.1f} q0,-4 4,-4 h{t - 8} q4,0 4,4 V{Y(0):.1f} Z'/>")
            b.append(text(cx, y - 6, f"{v:.0f}%", 11, INK, "middle"))
    b.append(text(20, 322, "Lines: scenario-clustered 95% intervals. Bars: association in stored chains, not an experiment.", 11, MUTED))
    save("fig_handoffs.svg", w, h, b, "Forbidden orders by handoff depth and by provenance wording")


if __name__ == "__main__":
    self_check(); handoffs()
