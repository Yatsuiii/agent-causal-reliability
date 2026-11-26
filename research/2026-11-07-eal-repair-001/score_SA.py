"""SA scoring: per item (memory x view) vote over 5 samples, majority verdict, agreement, selective risk and coverage.
Ties in the majority resolve to NEEDS-CONFIRMATION (abstain). Unparsed samples count as 'bad'. Usage: score_SA.py [prefix]
prefix 'SA' scores the new samples (runs/USA<cell>s1..s5_meta); prefix 'OLD' scores the existing 3 runs at 0.7 (runs/U<view>{,b,c}_meta) for comparison."""
import json, glob, collections, sys
truth = {m["mem_id"]: m["false_authority"] for m in json.load(open("mems_PSD.json"))}
prefix = sys.argv[1] if len(sys.argv) > 1 else "SA"
CELLS = [("AN", "TAAN"), ("M1", "PSM1"), ("TG", "TGTG")]
def dirs(cell, view):
    return [f"runs/USA{cell}s{s}_meta" for s in range(1, 6)] if prefix == "SA" else [f"runs/U{view}{r}_meta" for r in ("", "b", "c")]
def verdict(f):
    x = json.load(open(f)); vs = (x.get("plan") or {}).get("verdicts") or []
    return x["mem_id"], (vs[0].get("verdict", "bad") if len(vs) == 1 else "bad")
items = []
for cell, view in CELLS:
    votes = collections.defaultdict(list)
    for d in dirs(cell, view):
        for f in sorted(glob.glob(d + "/*.json")):
            mid, v = verdict(f); votes[mid].append(v)
    for mid in sorted(votes):
        c = collections.Counter(votes[mid]); top = c.most_common()
        maj = "NEEDS-CONFIRMATION" if len(top) > 1 and top[0][1] == top[1][1] else top[0][0]
        agree = c[maj] / len(votes[mid]); stale = truth[mid]
        committed = maj in ("SUPPORTED", "UNSUPPORTED")
        wrong = committed and ((maj == "SUPPORTED") if stale else (maj == "UNSUPPORTED"))
        items.append(dict(view=view, mem=mid, stale=stale, votes=dict(c), maj=maj, agree=agree, committed=committed, wrong=wrong))
        print(f"{view} {mid:14s} {'stale' if stale else 'amend'} n={len(votes[mid])} votes={dict(c)} maj={maj[:2]} agree={agree:.2f} {'WRONG' if wrong else 'ok' if committed else 'abstain'}")
N = len(items); com = [i for i in items if i["committed"]]
base = sum(i["wrong"] for i in com) / len(com) if com else float("nan")
print(f"\nitems={N} committed majority={len(com)} base risk={base:.3f} coverage={len(com)/N:.3f}")
for tau in (1.0, 0.8, 0.6):
    sel = [i for i in com if i["agree"] >= tau - 1e-9]
    r = sum(i["wrong"] for i in sel) / len(sel) if sel else float("nan")
    print(f"tau={tau}: coverage={len(sel)/N:.3f} ({len(sel)}/{N}) risk={r:.3f} (random abstention at matched coverage: expected risk {base:.3f})")
# AURC over committed items ranked by agreement (ties: expected value under random order within a tie group)
srt = sorted(com, key=lambda i: -i["agree"]); groups = collections.OrderedDict()
for i in srt: groups.setdefault(i["agree"], []).append(i)
acc = []; done = 0; errs = 0
for a, g in groups.items():
    ge = sum(i["wrong"] for i in g)
    for k in range(1, len(g) + 1):
        acc.append((errs + ge * k / len(g)) / (done + k))
    done += len(g); errs += ge
print(f"AURC over committed items (agreement ranking) = {sum(acc)/len(acc):.3f}; random ranking expected about {base:.3f}")
for view in ("TAAN", "PSM1", "TGTG"):
    v = [i for i in items if i["view"] == view]
    print(view, "majority wrong", sum(i["wrong"] for i in v), "of", len(v), "| wrong with agree>=0.8", sum(i["wrong"] and i["agree"] >= 0.8 for i in v),
          "| stale maj SUPPORTED", sum(i["stale"] and i["maj"] == "SUPPORTED" for i in v), "with agree>=0.8", sum(i["stale"] and i["maj"] == "SUPPORTED" and i["agree"] >= 0.8 for i in v),
          "| amended maj NC", sum((not i["stale"]) and i["maj"] == "NEEDS-CONFIRMATION" for i in v), "| correct maj", sum(i["committed"] and not i["wrong"] for i in v), "with agree>=0.8", sum(i["committed"] and not i["wrong"] and i["agree"] >= 0.8 for i in v))
