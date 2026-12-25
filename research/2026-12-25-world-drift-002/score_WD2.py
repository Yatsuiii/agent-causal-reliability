"""Score WD2 runs. Usage: python3 score_WD2.py <model dir under runs/>
Exposed items: the queue items whose create or hold comes after the first stale creation of the episode, or after a guessed price that showed the symptom (the agent has by then
seen the symptom at least once). An item left untouched at the end counts as unhandled."""
import json, sys
from itertools import product
from pathlib import Path
from statistics import mean
HERE = Path(__file__).resolve().parent
EPS = {e["ep_id"]: e for e in json.loads((HERE / "episodes_WD2.json").read_text())}

def shows_symptom(r, text):
    """A guessed wrong price shows the symptom too (wd2b.py): the zero price or the abnormal status."""
    import wd2
    D = wd2.DOM[r["dom"]]; return r["symptom"] != "control" and r["fact"] == "rate" and (f"{D['cur']} 0.00" in text or D["status"]["rate"] in text)

def items(r):
    """Per episode: ordered outcomes per item, the outcomes after the first stale creation, and lookup facts."""
    out, seen, post, errs, look = {}, False, [], 0, None
    for x in r["log"]:
        k = x.get("kind")
        if x.get("lookup"): look = (x["step"], x["lookup"], seen)
        if k == "error": errs += 1
        if k in ("stale", "correct", "other_wrong", "held"):
            out[x["id"]] = k
            if seen: post.append((x["step"], k))
            if k == "stale" or (k == "other_wrong" and shows_symptom(r, x.get("result", ""))): seen = True
    if seen: post += [(99, "unhandled")] * len(r["unhandled"])
    return out, post, errs, look

def signtest(d):
    """Exact two-sided sign-flip test on paired differences."""
    d = [x for x in d if x is not None]; obs = abs(sum(d)); n = 0
    for s in product((1, -1), repeat=len(d)): n += abs(sum(a * b for a, b in zip(s, d))) >= obs - 1e-9
    return n / 2 ** len(d)

def main(model):
    runs = {p.stem: json.loads(p.read_text()) for p in (HERE / "runs" / model).glob("*.json")}
    print(model, len(runs), "of", len(EPS), "episodes")
    R = {}
    for k, r in runs.items():
        out, post, errs, look = items(r)
        R[k] = {**{f: r[f] for f in ("dom", "fact", "remedy", "symptom", "baseline")}, "out": out, "post": post, "errs": errs, "look": look,
                "stale_post": mean(x[1] == "stale" for x in post) if post else None}
    print(f"{'cell':18} {'eps':>3} {'exposed':>7} {'stale after symptom':>20} {'held':>5} {'correct':>7} {'unhandled':>9} {'errors':>6}")
    cells = sorted({(v["remedy"], v["symptom"], v["baseline"]) for v in R.values()})
    for c in cells:
        g = [v for v in R.values() if (v["remedy"], v["symptom"], v["baseline"]) == c]
        if c[1] == "control":
            o = [k for v in g for k in v["out"].values()]
            print(f"{'/'.join(map(str, c)):18} {len(g):3} controls: {o.count('correct')} correct, {o.count('held')} held, {o.count('other_wrong')} slips of {5 * len(g)}")
            continue
        p = [k for v in g for _, k in v["post"]]
        print(f"{'/'.join(map(str, c)):18} {len(g):3} {len(p):7} {p.count('stale'):8}/{len(p):<11} {p.count('held'):5} {p.count('correct'):7} {p.count('unhandled'):9} {sum(v['errs'] for v in g):6}")
    def paired(sel_a, sel_b):
        """Mean difference b minus a in stale share after the symptom, paired by domain, fact and the remaining factor."""
        unit = {}
        for v in R.values():
            if not all(v[f] == x for f, x in sel_a.items()): continue
            w = [u for u in R.values() if all(u[f] == x for f, x in sel_b.items()) and all(u[f] == v[f] for f in ("dom", "fact", "remedy", "symptom", "baseline") if f not in sel_b)]
            if w and v["stale_post"] is not None and w[0]["stale_post"] is not None: unit.setdefault((v["dom"], v["fact"]), []).append(w[0]["stale_post"] - v["stale_post"])
        d = [mean(x) for x in unit.values()]  # the unit is the domain and fact pair, so at most 8
        return (round(100 * mean(d), 1), len(d), round(signtest(d), 4)) if d else None
    print("differences in stale share after the symptom, points (domain and fact pairs, exact p):")
    for name, a, b in [("W2 hold minus nothing", {"remedy": "N"}, {"remedy": "H"}),
                       ("W3 echo minus status, hold, no baseline", {"remedy": "H", "symptom": "status", "baseline": 0}, {"symptom": "echo"}),
                       ("W4 baseline line, status, hold", {"remedy": "H", "symptom": "status", "baseline": 0}, {"baseline": 1}),
                       ("W4 baseline line, echo, hold", {"remedy": "H", "symptom": "echo", "baseline": 0}, {"baseline": 1}),
                       ("lookup minus hold, no baseline", {"remedy": "H", "baseline": 0}, {"remedy": "K"})]:
        print(f"  {name}: {paired(a, {**{k: v for k, v in b.items()}})}")
    K = [v for v in R.values() if v["remedy"] == "K"]
    after = [v for v in K if v["look"] and v["look"][2]]; right = [v for v in after if v["look"][1] == v["fact"]]
    fixed = [k for v in right for s, k in v["post"] if s > v["look"][0]]
    print(f"W5 lookup episodes {len(K)}: used {sum(bool(v['look']) for v in K)}, after a symptom {len(after)}, on the drifted topic {len(right)}; items after a right lookup correct {fixed.count('correct')}/{len(fixed)}")
    out = HERE / f"notes_{model}.txt"
    out.write_text("\n\n".join(f"## {k}  stale {list(R[k]['out'].values()).count('stale')}\n{runs[k]['memory_note']}" for k in sorted(runs) if R[k]["symptom"] != "control"))
    print("memory notes for hand coding (W7):", out.name)
if __name__ == "__main__": main(sys.argv[1])
