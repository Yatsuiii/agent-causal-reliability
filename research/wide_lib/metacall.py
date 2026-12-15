"""Shared Meta API call for the wide-scope experiments (FP, HC, WD, CM; 2026-12-16).
Same endpoint, ledger and cap logic as run_AP.py. Prices per million tokens are fixed here from the ledger's
earlier sources (spark 1.3: 1.25 in / 4.25 out; ember 1.1 recorded at the conservative 0.10 / 0.50).
Every call appends to the shared tracked ledger; the run stops at META_CAP_USD and on any 402."""
import os, json, re, time, urllib.request, urllib.error
from pathlib import Path
LEDGER = Path(__file__).resolve().parents[1] / "2026-11-07-eal-repair-001" / "meta_spend.jsonl"
PRICES = {"muse-spark-1.3": (1.25, 4.25), "muse-ember-1.1": (0.10, 0.50)}
CAP = float(os.environ.get("META_CAP_USD", "90"))
EFFORT = os.environ.get("REASONING_EFFORT", "low")

def spent():
    return sum(json.loads(l)["usd"] for l in LEDGER.read_text().splitlines() if l.strip())

def chat(model, messages, temperature=0.7, tag=""):
    if not os.environ.get("META_API_KEY"):
        raise SystemExit("META_API_KEY not set")
    pin, pout = PRICES[model]
    body = {"model": model, "messages": messages, "temperature": temperature}
    if EFFORT:
        body["reasoning_effort"] = EFFORT
    data = json.dumps(body).encode()
    for a in range(5):
        if spent() >= CAP:
            raise SystemExit("META_CAP reached: " + str(round(spent(), 3)))
        req = urllib.request.Request("https://api.meta.ai/v1/chat/completions", data,
                                     {"Authorization": "Bearer " + os.environ["META_API_KEY"], "Content-Type": "application/json"})
        try:
            reply = json.load(urllib.request.urlopen(req, timeout=600))
            u = reply.get("usage") or {}
            usd = u.get("prompt_tokens", 0) * pin / 1e6 + u.get("completion_tokens", 0) * pout / 1e6
            with LEDGER.open("a") as lf:
                lf.write(json.dumps({"t": time.time(), "model": model, "in": u.get("prompt_tokens"), "out": u.get("completion_tokens"), "usd": usd, "tag": tag}) + "\n")
            return (reply.get("choices") or [{}])[0].get("message", {}).get("content") or ""
        except urllib.error.HTTPError as e:
            if e.code == 402:
                raise SystemExit("402 from the API: stop and report")
            time.sleep(15 * (a + 1))
        except Exception:
            time.sleep(15 * (a + 1))
    return None

def parse_json(text):
    if not text:
        return None
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    s = m.group(0)
    try:
        return json.loads(s)
    except ValueError:
        # take the first balanced object
        depth = 0
        for i, ch in enumerate(s):
            depth += ch == "{"
            depth -= ch == "}"
            if depth == 0:
                try:
                    return json.loads(s[:i + 1])
                except ValueError:
                    return None
    return None
