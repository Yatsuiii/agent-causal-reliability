"""Free local backend with the same interface as metacall.py (2026-12-25): a llama.cpp server on 127.0.0.1 serving an
open model on the CPU. No key, no ledger, no spend. LAST.reasoning holds the visible reasoning text of the calling thread's
last reply, which the Meta API does not return."""
import json, os, sys, threading, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from metacall import parse_json  # noqa: F401  (re-exported for the lanes)
URL = os.environ.get("LOCAL_URL", "http://127.0.0.1:8080/v1/chat/completions")
EFFORT = os.environ.get("REASONING_EFFORT", "low")
LAST = threading.local()

def chat(model, messages, temperature=0.7, tag="", max_tokens=1200, seed=None):
    body = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens, "cache_prompt": True}
    if EFFORT:
        body["reasoning_effort"] = EFFORT
    if seed is not None:
        body["seed"] = seed
    for a in range(4):
        try:
            req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=1800))
            m = r["choices"][0]["message"]
            LAST.reasoning = m.get("reasoning_content") or ""
            LAST.finish = r["choices"][0].get("finish_reason")
            LAST.timings = r.get("timings")
            return m.get("content") or ""
        except Exception as e:
            LAST.reasoning = ""; LAST.error = repr(e)[:300]
            time.sleep(5 * (a + 1))
    return None
