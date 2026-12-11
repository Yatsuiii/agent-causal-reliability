"""One-call Meta key probe: prints only the HTTP status (never the key); logs the call's tracked cost to meta_spend.jsonl."""
import json, os, time, urllib.request, urllib.error
from pathlib import Path
L = Path(__file__).resolve().parent / "meta_spend.jsonl"
req = urllib.request.Request("https://api.meta.ai/v1/chat/completions", json.dumps({"model": "muse-spark-1.3", "messages": [{"role": "user", "content": "Reply OK."}], "max_tokens": 50}).encode(),
                             {"Authorization": "Bearer " + os.environ["META_API_KEY"], "Content-Type": "application/json"})
try:
    r = json.load(urllib.request.urlopen(req, timeout=120)); u = r.get("usage") or {}
    with L.open("a") as f: f.write(json.dumps({"t": time.time(), "in": u.get("prompt_tokens"), "out": u.get("completion_tokens"), "usd": u.get("prompt_tokens", 0) * 1.25e-6 + u.get("completion_tokens", 0) * 4.25e-6}) + "\n")
    print("status 200")
except urllib.error.HTTPError as e:
    print("status", e.code)
