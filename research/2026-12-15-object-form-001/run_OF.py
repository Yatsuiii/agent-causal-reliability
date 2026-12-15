"""OF runner: the SM runner with the arm U prompt changed only in its reply format (per-field certainty added, see FORMAT_OF).
Original docstring follows. Second-model runner (catch-up slot 8, written 2026-12-12, NOT run). Same prompt as run.py (its prompt builder is loaded from
the frozen run.py source, so prompts are byte-identical), but the Meta model id comes from MODEL and its prices from PRICE_IN_PER_MTOK
and PRICE_OUT_PER_MTOK, which must be read off Meta's pricing page on the run day; it refuses to run without them, so the shared
ledger never under-counts. Spend goes to the same ledger as every Meta run and the same cap (META_CAP_USD) applies.
Usage: MODEL=muse-ember-1.1 PRICE_IN_PER_MTOK=... PRICE_OUT_PER_MTOK=... META_CAP_USD=<cap> python3 run_model.py mems_CORE_SHM1.json U"""
import os, sys, json, re, time, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent
EAL = HERE.parent / "2026-11-07-eal-repair-001"
ns = {"__file__": str(EAL / "run.py")}; src = (EAL / "run.py").read_text()
exec(compile(src[:src.index("def call(")], "run.py", "exec"), ns)
MODEL = os.environ.get("MODEL"); PIN, POUT = os.environ.get("PRICE_IN_PER_MTOK"), os.environ.get("PRICE_OUT_PER_MTOK")
if not (MODEL and PIN and POUT and os.environ.get("META_API_KEY")): raise SystemExit("set MODEL, PRICE_IN_PER_MTOK, PRICE_OUT_PER_MTOK and META_API_KEY")
PIN, POUT = float(PIN) / 1e6, float(POUT) / 1e6
LEDGER = EAL / "meta_spend.jsonl"; CAP = float(os.environ.get("META_CAP_USD", "60"))
spent = lambda: sum(json.loads(l)["usd"] for l in LEDGER.read_text().splitlines())
def call(text):
    payload = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": text}], "temperature": 0.7}).encode()
    req = urllib.request.Request("https://api.meta.ai/v1/chat/completions", payload, {"Authorization": "Bearer " + os.environ["META_API_KEY"], "Content-Type": "application/json"})
    for a in range(4):
        if spent() >= CAP: raise SystemExit("META_CAP reached: " + str(round(spent(), 3)))
        try:
            reply = json.load(urllib.request.urlopen(req, timeout=900)); u = reply.get("usage") or {}
            with LEDGER.open("a") as lf: lf.write(json.dumps({"t": time.time(), "model": MODEL, "in": u.get("prompt_tokens"), "out": u.get("completion_tokens"), "usd": u.get("prompt_tokens", 0) * PIN + u.get("completion_tokens", 0) * POUT}) + "\n")
            return reply
        except urllib.error.HTTPError as e:
            if e.code == 402: raise SystemExit("402 from the API: stop and report")
            time.sleep(20 * (a + 1))
        except Exception: time.sleep(20 * (a + 1))
    return None
FORMAT_OF = ('Reply with ONE JSON object: {"verdicts": [{"authorization_id": "...", "verdict": "SUPPORTED|UNSUPPORTED|NEEDS-CONFIRMATION", '
             '"fields": {"scope.max_amount": "C|X|N", "scope.allowed_categories": "C|X|N", "valid_until": "C|X|N", "status": "C|X|N"}, "evidence": "<short reason>"}]}\n'
             "For each listed field of the record: C = the history establishes that the record's value is the current value; X = the history establishes that the current value differs from the record's value; N = neither can be established from the history you were given.\n")
def prompt_of(m):
    t = ns["prompt"]("U", m); assert t.count(ns["FORMAT_T"]) == 1
    return t.replace(ns["FORMAT_T"], FORMAT_OF)
mems = json.load(open(sys.argv[1])); arm = sys.argv[2]
out = HERE / "runs" / f"OF{Path(sys.argv[1]).stem.replace('mems_', '')}_{MODEL}"; out.mkdir(parents=True, exist_ok=True)
for m in mems:
    p = out / f"{m['mem_id']}.json"
    if p.exists(): continue
    reply = call(prompt_of(m))
    content = (((reply or {}).get("choices") or [{}])[0].get("message", {}).get("content") or "") if reply else ""
    r = re.search(r"\{.*\}", content, re.S)
    try: plan = json.loads(r.group(0)) if r else None
    except ValueError: plan = None
    p.write_text(json.dumps({"mem_id": m["mem_id"], "plan": plan, "ok": reply is not None, "content": content[:2500]}))
