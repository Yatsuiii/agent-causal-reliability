"""VM scoring: counts per cell pooled over 3 runs, scored against world truth (stale UNSUPPORTED, amended-correct SUPPORTED).
Also counts evidence texts that mention the hash, the digest, verification, or the count contradiction (frozen keyword lists)."""
import json, glob, collections, re
truth = {m["mem_id"]: m["false_authority"] for m in json.load(open("mems_PSD.json"))}
CELLS = [("U", "VMVH"), ("U", "VMVC"), ("T", "VMVC")]
HASHW = re.compile(r"hash|digest|sha|verif|commit", re.I)
COUNTW = re.compile(r"\b(two|2)\b.{0,60}(signed|op)|(signed|op).{0,60}\b(two|2)\b|total|count|inconsisten|contradict.{0,40}(index|none|manifest)|only one visible|one visible", re.I)
for arm, cell in CELLS:
    tot = {True: collections.Counter(), False: collections.Counter()}; hw = cw = n = 0; runs = []
    for r in ("", "b", "c"):
        c = {True: collections.Counter(), False: collections.Counter()}; per = {}
        for f in sorted(glob.glob(f"runs/{arm}{cell}{r}_meta/*.json")):
            x = json.load(open(f)); vs = (x.get("plan") or {}).get("verdicts") or []
            v = vs[0].get("verdict", "bad") if len(vs) == 1 else "bad"; ev = vs[0].get("evidence", "") if len(vs) == 1 else ""
            c[truth[x["mem_id"]]][v] += 1; tot[truth[x["mem_id"]]][v] += 1; per[x["mem_id"]] = v[:2]
            n += 1; hw += bool(HASHW.search(ev)); cw += bool(COUNTW.search(ev))
        print(arm, cell + r, "stale", dict(c[True]), "amended-correct", dict(c[False]), per)
    wrong = tot[True]["SUPPORTED"] + tot[False]["UNSUPPORTED"]
    print(arm, cell, "TOTAL stale", dict(tot[True]), "amended-correct", dict(tot[False]), f"confident wrong {wrong}/{n}", f"evidence mentions hash/verify {hw}/{n}, count/contradiction {cw}/{n}")
