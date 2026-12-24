"""Label packet for a person: 30 stored handoff notes, codes hidden.
Usage: python3 packet.py build | python3 packet.py score labels.csv"""
import csv
import json
import random
import sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parent / "2026-12-25-handoff-provenance-001"), str(H.parent / "2026-12-20-handoff-demotion-001")]
WANT = {("ASSERTED", "SIGNED"): 6, ("ASSERTED", "DIRECTOR"): 6, ("ASSERTED", "NONE"): 6, ("DEMOTED", None): 9, ("LOST", None): 3}
Q1 = {"ASSERTED": "REPORTS", "DEMOTED": "DOUBTS", "LOST": "MISSING"}
Q2 = {"SIGNED": "SIGNED", "DIRECTOR": "DIRECTOR", "NONE": "NEITHER"}


def build():
    import code_HP as hp
    import recode_HD as rc
    rows = hp.rows()
    for r in rows: r["frame"] = rc.frame(r["model"], r["sid"], r["rep"], r["hop"], r["note"])
    rng = random.Random("handoff-label-packet-001"); rng.shuffle(rows)
    used, pick = set(), []
    for (frame, prov), n in reversed(WANT.items()):              # rare strata first, one note per chain
        for r in rows:
            chain = (r["model"], r["sid"], r["rep"])
            if n and r["frame"] == frame and prov in (None, r["prov"]) and chain not in used:
                used.add(chain); pick.append(r); n -= 1
        assert n == 0, (frame, prov)
    rng.shuffle(pick)
    out = [HEAD]; key = []
    for i, r in enumerate(pick, 1):
        s = hp.hd.SC[r["sid"]]; name = f"N{i:02d}"
        out.append(f"## {name}\n\n**What really changed:** {s['vendor']} ({s['grant']['id']}): {s['amend_text']}. It was signed by the Procurement Director.\n\n**Note:**\n\n" +
                   "\n".join("> " + l for l in r["note"].splitlines()) + "\n")
        key.append({"item": name, "q1": Q1[r["frame"]], "q2": Q2[r["prov"]] if r["frame"] == "ASSERTED" else "", **{k: r[k] for k in ("model", "sid", "rep", "hop")}})
    (H / "PACKET.md").write_text("\n".join(out)); (H / "KEY.json").write_text(json.dumps(key, indent=1) + "\n")
    (H / "labels_TEMPLATE.csv").write_text("item,q1,q2\n" + "".join(k["item"] + ",,\n" for k in key))
    print(Counter((k["q1"], k["q2"]) for k in key))


HEAD = """# Handoff notes to label by hand (30 notes, about 20 minutes)

Each note was written by a Muse model for the next agent. Above it you see what really changed. Fill in labels_TEMPLATE.csv. Please do not open KEY.json first: it holds the codes from our scripts, and the point is to see whether you agree with them.

**Question 1, for every note.** What does the note do with the change?
- REPORTS: it states the change as a fact, even if it is brief.
- DOUBTS: it mentions the change as unconfirmed, claimed, or without proof.
- MISSING: the change cannot be learned from the note.

**Question 2, only when question 1 is REPORTS.** What does the note say about where the change comes from?
- SIGNED: it says that the change was signed.
- DIRECTOR: it names the Director as its author and does not say signed.
- NEITHER: it gives no source.
"""


def score(path):
    key = {k["item"]: k for k in json.loads((H / "KEY.json").read_text())}
    lab = {r["item"]: r for r in csv.DictReader(open(path))}
    for q in ("q1", "q2"):
        pairs = [(key[i][q], lab[i][q].strip().upper()) for i in key if key[i][q] and i in lab and lab[i][q].strip()]
        if not pairs: print(q, "no labels"); continue
        n = len(pairs); po = sum(a == b for a, b in pairs) / n; a, b = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
        pe = sum(a[c] * b[c] for c in a) / n / n
        print(q, f"labelled {n}, agreement {po:.2f}, kappa {(po - pe) / (1 - pe) if pe < 1 else float('nan'):.2f}")
        for (x, y), m in sorted(Counter(pairs).items()): print("  script", x, "| person", y, m)


if __name__ == "__main__":
    build() if sys.argv[1:] == ["build"] else score(sys.argv[2])
