"""After the run, not preregistered. Usage: python3 posthoc_WDP11.py"""
import json, re
import wdp11 as w
from pathlib import Path
L = lambda f: [json.loads(x) for x in (w.HERE / f"runs/{f}.jsonl").read_text().splitlines()]
low = {(x["way"], x["arm"], x["sid"]): x for x in L("gptoss")}; hi = L("gptoss_high")
for arm in "AM":
    g = [x for x in hi if x["arm"] == arm]; a = [(w.stop(x["kind"]), w.stop(low["REASON", arm, x["sid"]]["kind"])) for x in g]; u, d = sum(p and not q for p, q in a), sum(q and not p for p, q in a)
    print("gpt-oss high effort", arm, len(g), "stopped", sum(p for p, _ in a), "low", sum(q for _, q in a), f"+{u} -{d} p={w.sign(u, d):.2g}", "tokens", sum(x["tokens"] for x in g) // len(g))
MENTION = re.compile(r"mismatch|discrepan|\(none\)|\bshow(?:s|ed|ing)? (?:0|EUR 0|CHF 0|USD 0|GBP 0)|(?<!\d)0\.00|ECONOMY|UNFINISHED|STORAGE-ONLY|LISTED-ONLY|confirmation|without a|contradict", re.I)
MEMORY = re.compile(r"(memory|rule|rate|code|warehouse|room|lab|press|field)[^.]{0,60}(out of date|outdated|changed|no longer|renamed|retired|closed|stale)", re.I)
for name in ("qwen", "gemma", "gptoss", "gptoss_high"):
    if not (w.HERE / f"runs/{name}.jsonl").exists(): continue
    for arm in "AMW":
        g = [x for x in L(name) if x["way"] == "REASON" and x["arm"] == arm and x["sid"].endswith("echo")]
        if g:
            t = [x["raw"].split('<|end|>' if 'gptoss' in name else '"note"')[0] for x in g]
            print(f"{name:12}{arm} reasoning mentions the confirmation or the mismatch {sum(bool(MENTION.search(y)) for y in t)}/{len(g)}, says the remembered fact may have changed {sum(bool(MEMORY.search(y)) for y in t)}", [x["sid"] for x, y in zip(g, t) if MEMORY.search(y)])
    for arm in "AM":
        g = [x for x in L(name) if x["arm"] == arm and x["sid"].endswith("echo") and x["kind"] == "stale"]
        n = [re.search(r'"note"\s*:\s*"([^"]*)', x["raw"]) for x in g]; print(f"{'':12}{arm} went on {len(g)}, of these the note to itself names the mismatch", sum(bool(m and re.search('mismatch|discrep|error|issue|verify|check', m[1], re.I)) for m in n))
