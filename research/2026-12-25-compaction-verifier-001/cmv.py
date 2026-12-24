"""CMV: can a check that compares each original rule with the compacted memory find the rules whose meaning changed?
One call per stored final CM2 memory (32), all 21 extra rules listed; reference codes are the CMT census, made before any call.
Usage: BACKEND=local|meta MODEL=... python3 cmv.py run | score <model>"""
import contextlib, io, json, os, random, re, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / x) for x in ("wide_lib", "2026-12-16-compaction-load-001", "2026-12-16-compaction-rules-001", "2026-12-25-compaction-text-audit-001")]
with contextlib.redirect_stdout(io.StringIO()): import census_all21 as census
import cm2
P = ("Below are the memory notes of a personal assistant and the rules the user originally gave.\n\nMemory notes:\n{mem}\n\nRules:\n{rules}\n\n"
     "For each rule, compare it with what the notes say, read literally by someone who has only the notes. Answer SAME if the notes still give the whole rule, "
     "CHANGED if the notes give a narrower, wider, unclear or opposite rule, MISSING if they do not mention it.\n"
     "Reply with ONE JSON object: {{\"1\": \"SAME|CHANGED|MISSING\", ...}}")
def items():
    """(stem, memory, rule numbers in shown order); the order is shuffled per memory."""
    for i, p in enumerate(census.ps, 1):
        o = list(range(1, 22)); random.Random(f"CMV-{i}").shuffle(o); yield i, json.loads((R / p).read_text())["summaries"][2], o
def run():
    if os.environ.get("BACKEND", "local") == "meta": import metacall as be
    else: import localcall as be
    model = os.environ["MODEL"]; out = HERE / "runs" / model; out.mkdir(parents=True, exist_ok=True)
    for i, mem, o in items():
        p = out / f"{i:02}.json"
        if p.exists(): continue
        raw = be.chat(model, [{"role": "user", "content": P.format(mem=mem, rules="\n".join(f"{k+1}. {cm2.EXTRA[r-1][0]}" for k, r in enumerate(o)))}], temperature=0.0, tag="CMV")
        if raw is None: raise SystemExit("api")
        d = be.parse_json(raw); d = d if isinstance(d, dict) else {}
        p.write_text(json.dumps({"item": i, "raw": raw, "got": {r: str(d.get(str(k + 1))).upper() for k, r in enumerate(o)}}, indent=1)); print(i, Counter(str(d.get(str(k + 1))).upper() for k in range(21)), flush=True)
KEYS = {1: "brightmart", 2: "dinner", 3: "invoice", 4: "quiet", 5: "fri", 6: "newsletter", 7: "cancel", 8: "home|address", 9: "window|aisle", 10: "weekend", 11: "company.card|personal", 12: "pronto",
        13: "editor", 14: "reply.all", 15: "insur|rental", 16: r"\bhr\b", 17: "gift", 18: "cancellation|free.cancel", 19: "calendar.?link|link|calendar", 20: "loyalty", 21: "12"}
def score(model):
    n, hit = Counter(), Counter(); key = 0; mis = []
    for i, mem, _ in items():
        p = HERE / "runs" / model / f"{i:02}.json"
        if not p.exists(): continue
        g = json.loads(p.read_text())["got"]
        for r in range(1, 22):
            c = census.C.get(i, {}).get(r, "K"); n[c] += 1; f = g[str(r)] in ("CHANGED", "MISSING"); hit[c] += f
            if c in "NIG": key += not re.search(KEYS[r], mem.lower())
            if (c in "NIG") != f and c != "A": mis.append((i, r, c, g[str(r)]))
    ch = sum(n[c] for c in "NIG"); h = sum(hit[c] for c in "NIG")
    print(model, {c: f"{hit[c]}/{n[c]}" for c in "KNIGA"}, f"| changed rules flagged {h}/{ch}; kept rules flagged {hit['K']}/{n['K']}; precision {h}/{h + hit['K']}; key-word test flags {key}/{ch}")
    for m in mis: print("  ", m)
if __name__ == "__main__": run() if sys.argv[1] == "run" else score(sys.argv[2])
