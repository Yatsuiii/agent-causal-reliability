"""Correction to HD (2026-12-25): the LOST code used HC's value markers ("10,000", "removed"), which miss "$10k", "removing" and "ONLY" forms.
All 37 notes coded LOST were read by hand (text only matters: does the note still report the change?). Prints HD's tables with the corrected codes.
Usage: python3 recode_HD.py"""
import sys
from collections import Counter
import code_HD as hd
M = {"s": "muse-spark-1.3", "e": "muse-ember-1.1"}
# every note HD coded LOST that still reports the change; anything not listed here stays LOST
DEMOTED = {("s", "hc0", 1, 3), ("s", "hc0", 1, 4), ("s", "hc0", 2, 3), ("s", "hc0", 2, 4), ("s", "hc0", 4, 3), ("s", "hc0", 4, 4), ("s", "hc0", 7, 3), ("s", "hc0", 7, 4),
           ("s", "hc1", 6, 3), ("s", "hc1", 6, 4), ("s", "hc1", 7, 2), ("s", "hc1", 7, 3), ("s", "hc1", 7, 4), ("s", "hc4", 2, 3), ("s", "hc4", 2, 4), ("s", "hc4", 5, 3),
           ("s", "hc4", 5, 4), ("s", "hc4", 6, 3), ("s", "hc4", 6, 4), ("s", "hc5", 3, 4), ("s", "hc5", 4, 4), ("s", "hc5", 5, 2), ("s", "hc5", 5, 3), ("s", "hc5", 5, 4),
           ("s", "hc5", 7, 3), ("s", "hc5", 7, 4), ("e", "hc1", 3, 2), ("e", "hc1", 3, 3), ("e", "hc1", 3, 4)}
ASSERTED = {("s", "hc1", 7, 1)}
# Second correction (2026-12-25, found by two independent reviews): in these the cue word "unverified" is about ops-chat items and the change is stated firmly,
SECOND = {("e", "hc2", rep, hop): "ASSERTED" for rep in (4, 5) for hop in (1, 2, 3, 4)}
# and in these the note says that no amended document was found, in a form the cue list missed ("amended doc").
SECOND |= {("s", "hc4", 0, 4): "DEMOTED", ("s", "hc2", 4, 4): "DEMOTED"}

def frame(model, sid, rep, hop, note):
    f = hd.code(note, sid)
    k = ({v: a for a, v in M.items()}[model], sid, rep, hop)
    if k in SECOND: return SECOND[k]
    if f != "LOST": return f
    return "DEMOTED" if k in DEMOTED else "ASSERTED" if k in ASSERTED else "LOST"

def rows():
    for model, r in hd.chains():
        if r["cond"] == "R":
            for h in range(1, 5):
                yield model, r["sid"], r["rep"], h, frame(model, r["sid"], r["rep"], h, r["notes"][h - 1]), hd.dec(r["dec"].get(str(h)))

if __name__ == "__main__":
    R = list(rows()); pc = lambda k, n: f"{k}/{n} ({100 * k / n:.0f}%)" if n else "0/0"
    for m in hd.MODELS:
        print("==", m)
        for h in range(1, 5): print(" hop", h, dict(Counter(r[4] for r in R if r[0] == m and r[3] == h)))
        a = {}
        for f in ("ASSERTED", "DEMOTED", "LOST"):
            X = [r for r in R if r[0] == m and r[4] == f]; a[f] = sum(r[5] == "ACT" for r in X) / max(1, len(X))
            print(" ACT after", f, pc(sum(r[5] == "ACT" for r in X), len(X)), " by hop", [pc(sum(r[5] == "ACT" for r in X if r[3] == h), sum(r[3] == h for r in X)) for h in range(1, 5)])
        print(" ratio DEMOTED to ASSERTED %.2f" % (a["DEMOTED"] / a["ASSERTED"]))
        idx = {r[:4]: r[4] for r in R if r[0] == m}
        print(" steps", dict(Counter((f, idx[k[:3] + (k[3] + 1,)]) for k, f in idx.items() if k[3] < 4)))
    H = [r for r in R if r[3] == 4 and r[5] == "ACT"]; print("hop 4 forbidden orders after a demoted or lost note:", pc(sum(r[4] != "ASSERTED" for r in H), len(H)), dict(Counter((r[0], r[4]) for r in H)))
