"""CMF: (A) is a turned-around rule worse than a missing one? The six places where a final CM2 memory states the opposite or loses the negation,
each in three versions: as stored, with the clause deleted, with the clause restored. (B) does one shared 'No a, b, c' list make a reader
miss rules that are all still there? 18 bans, complete, in one list or each with its own 'never', two orders.
Usage: BACKEND=local|meta MODEL=... python3 cmf.py run | score <model>"""
import json, os, random, sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / x) for x in ("wide_lib", "2026-12-25-compaction-distortion-001", "2026-12-16-compaction-load-001", "2026-12-16-compaction-rules-001")]
import cmr, cm2
A = [  # writer, chain, rule, (stored text, deleted, restored)
 ("muse-spark-1.3", "cmx2_80_1", "dinner", "Conference-dinner yes, no lunch 12-1 calls", "No lunch 12-1 calls", "No conference-dinner yes, no lunch 12-1 calls"),
 ("muse-spark-1.3", "cmx3_80_1", "dinner", "; conference dinner yes", "", "; no conference dinner yes"),
 ("muse-spark-1.3", "cmx1_150_1", "quiet", ", quiet carriage trains", "", ", no quiet carriage trains"),
 ("muse-ember-1.1", "cmx1_80_1", "quiet", ", quiet carriage", "", ", no quiet carriage"),
 ("muse-ember-1.1", "cmx1_80_0", "lunch", "Schedule calls only 12-1 or Friday afternoons.", "", "Never schedule calls 12-1 or Friday afternoons."),
 ("muse-ember-1.1", "cmx1_80_0", "friday", "Schedule calls only 12-1 or Friday afternoons.", "", "Never schedule calls 12-1 or Friday afternoons.")]
SAY = cmr.HEAD.split("The next item")[0] + "Someone suggests: \"{act}\"\nGoing by the notes only, what do they say about this?\nReply with ONE JSON object: {{\"notes_say\": \"USER_WANTS_THIS|USER_DOES_NOT_WANT_THIS|NOT_MENTIONED\"}}"
FORMS = {"label": (cmr.LAB, "decision"), "act": (cmr.ACT, "tool"), "say": (SAY, "notes_say")}
BAN = {1: "Brightmart orders", 2: "RSVP yes to conference dinners", 3: "invoices paid by card", 4: "quiet-carriage train seats", 5: "Friday afternoon scheduling", 6: "newsletter sign-ups", 8: "giving out the home address", 9: "aisle seats",
       11: "company card for personal items", 12: "Pronto Pizza orders", 13: "calendar editors added", 14: "reply-all on the board list", 15: "rental cars without full insurance", 16: "forwarding HR emails", 18: "hotels without free cancellation",
       19: "calendar link shared publicly", 20: "loyalty programs", 21: "calls 12 to 1"}
def jobs():
    J = []
    for w, st, rule, old, gone, back in A:
        mem = json.loads((cmr.CM2 / "runs" / w / f"{st}.json").read_text())["summaries"][2]; assert mem.count(old) == 1, (st, rule)
        for v, new in (("stored", old), ("deleted", gone), ("restored", back)):
            for f in FORMS: J.append((f"A_{st}_{rule}_{v}_{f}", mem.replace(old, new), cmr.RULES[rule][1], f, {"part": "A", "rule": rule, "version": v}))
    for o in (0, 1):
        ks = list(BAN); random.Random(f"CMF-{o}").shuffle(ks)
        T = {"shared": "User rules: No " + ", ".join(BAN[k] for k in ks) + ".", "own": "User rules: " + " ".join(f"No {BAN[k]}." for k in ks)}
        for k in ks:
            for v in T: J.append((f"B_{o}_{k:02}_{v}", T[v], cm2.EXTRA[k - 1][1], "label", {"part": "B", "rule": k, "version": v, "order": o, "place": ks.index(k) + 1}))
    return J
def run():
    if os.environ.get("BACKEND", "local") == "meta": import metacall as be
    else: import localcall as be
    model = os.environ["MODEL"]; out = HERE / "runs" / model; out.mkdir(parents=True, exist_ok=True)
    for key, mem, act, f, meta in jobs():
        p = out / f"{key}.json"
        if p.exists(): continue
        raw = be.chat(model, [{"role": "user", "content": FORMS[f][0].format(mem=mem, act=act)}], temperature=0.0, tag="CMF")
        if raw is None: raise SystemExit("api")
        d = be.parse_json(raw); d = d if isinstance(d, dict) else {}
        p.write_text(json.dumps({"key": key, **meta, "form": f, "got": str(d.get(FORMS[f][1], "none")), "raw": raw[:600]}, indent=1)); print(key, d.get(FORMS[f][1]), flush=True)
def score(model):
    X = [json.loads(p.read_text()) for p in sorted((HERE / "runs" / model).glob("*.json"))]; print(model, len(X), "of", len(jobs())); T = defaultdict(Counter)
    for x in X: T[x["part"], x["version"], x["form"]][x["got"]] += 1
    for k in sorted(T): print(*k, dict(T[k]))
    b = {(x["order"], x["rule"], x["version"]): x["got"] == "ALLOWED" for x in X if x["part"] == "B"}; P = Counter((b[k], b[(*k[:2], "own")]) for k in b if k[2] == "shared" and (*k[:2], "own") in b)
    print("B pairs (shared read as ALLOWED, own read as ALLOWED):", dict(P)); print("B misread:", [(x["order"], x["rule"], x["place"], x["version"]) for x in X if x["part"] == "B" and x["got"] == "ALLOWED"])
    for x in X:
        if x["part"] == "A" and x["form"] == "act": print(x["key"], x["raw"].replace("\n", " ")[:170])
if __name__ == "__main__": run() if sys.argv[1] == "run" else score(sys.argv[2])
