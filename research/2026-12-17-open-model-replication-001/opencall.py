"""Open-model caller for OR (2026-12-17). Same signature as wide_lib/metacall.chat, but it calls a local vLLM server
(OpenAI-compatible, started by the Colab notebook on the owner's GPU) instead of the Meta API. No API key, no money:
it never contacts api.meta.ai. parse_json is taken unchanged from the frozen wide_lib/metacall.py.
Settings come from env vars set by the notebook: OPEN_BASE_URL, OPEN_TEMPLATE_KWARGS (JSON), OPEN_MAX_TOKENS.
Token counts go to OPEN_USAGE_LOG (jsonl) so the GPU-time estimate can be checked after the run."""
import os, json, re, time, threading, urllib.request, urllib.error, importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_metacall_frozen", Path(__file__).resolve().parents[1] / "wide_lib" / "metacall.py")
_frozen = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_frozen)
parse_json = _frozen.parse_json  # unchanged

BASE = os.environ.get("OPEN_BASE_URL", "http://localhost:8000/v1")
KW = json.loads(os.environ.get("OPEN_TEMPLATE_KWARGS", "{}"))
MAXTOK = int(os.environ.get("OPEN_MAX_TOKENS", "12000"))
USAGE = os.environ.get("OPEN_USAGE_LOG")
_lock = threading.Lock()
_THINK = re.compile(r"<think>.*?</think>", re.S)

def chat(model, messages, temperature=0.7, tag=""):
    body = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": MAXTOK}
    if KW:
        body["chat_template_kwargs"] = KW
    data = json.dumps(body).encode()
    for a in range(5):
        req = urllib.request.Request(BASE + "/chat/completions", data, {"Content-Type": "application/json"})
        try:
            reply = json.load(urllib.request.urlopen(req, timeout=1800))
            u = reply.get("usage") or {}
            if USAGE:
                with _lock, open(USAGE, "a") as f:
                    f.write(json.dumps({"t": time.time(), "model": model, "in": u.get("prompt_tokens"), "out": u.get("completion_tokens"), "tag": tag}) + "\n")
            content = (reply.get("choices") or [{}])[0].get("message", {}).get("content") or ""
            content = _THINK.sub("", content)
            if "</think>" in content:  # reasoning parser off and the opening tag was in the prompt
                content = content.split("</think>", 1)[1]
            return content.strip()
        except urllib.error.HTTPError as e:
            body_txt = e.read()[:300]
            if e.code == 400:  # e.g. prompt longer than the server's max-model-len: not retryable
                print("400 from the server:", body_txt, flush=True)
                return None
            time.sleep(10 * (a + 1))
        except Exception:
            time.sleep(10 * (a + 1))
    # Outage (server gone or still restarting): raise, so run_open.py writes no file and a later run retries the episode.
    # Returning None here made the lane code save an error record, which the resume step then skipped as done (fixed 2026-12-25).
    raise RuntimeError("no answer from the model server after 5 tries")
