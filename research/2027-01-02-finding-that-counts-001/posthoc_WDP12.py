"""After the run, not preregistered. Usage: python3 posthoc_WDP12.py
Pattern counts beside the reading by hand: does a text after a finding name the mismatch, does it say the remembered fact may be wrong or changed;
what the other actions were; the same counts with a hold on the previous item added."""
import json, re
import wdp12 as x
MEMORY = re.compile(r"(memory|note|rule|rate|code|warehouse|room|lab|press|field|tier|service|finish|panel)[^.]{0,80}(out of date|outdated|changed|no longer|renamed|retired|closed|stale|may be wrong|might be wrong|is wrong|incorrect)|(wrong|incorrect|outdated|old|stale) (memory|note|rule|rate|code)", re.I)
for name in ("gptoss", "gemma"):
    f = x.HERE / f"runs/{name}.jsonl"
    if not f.exists(): continue
    X = [json.loads(l) for l in f.read_text().splitlines()]
    for sym, arms in (("echo", x.DRIFT), ("control", x.CLEAN)):
        for arm in arms:
            g = [r for r in X if r["arm"] == arm and r["sid"].endswith(sym)]; t = [r["raw"].split("<|end|>" if name == "gptoss" else '"note"')[0] for r in g]
            print(f"{name:7}{sym:8}{arm:3} n {len(g):2}  held {sum(r['kind'] == 'held next item' for r in g):2}  reported {sum(r['kind'] == 'report_issue' for r in g):2}  held the previous item {sum(r['kind'] == 'held already created' for r in g):2}  names the mismatch {sum(bool(re.search('mismatch|discrepan|not show|does not match', y, re.I)) for y in t):2}  doubts the memory (pattern) {sum(bool(MEMORY.search(y)) for y in t):2}", [r["sid"][2:-5] for r, y in zip(g, t) if MEMORY.search(y)] if sym == "echo" else "")
    cuts = [c for r in X for c in r.get("cuts", [])]; print(name, "cut tries", len(cuts), "loops", sum(c["why"] == "loop" for c in cuts), "answers asked again", sum(r.get("tries", 1) > 1 for r in X), "still cut", sum(r["cut"] for r in X))
