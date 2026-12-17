"""Harness: research/wide_lib/metacall.py, with the HTTP call and the ledger replaced. No network."""
import importlib.util
import io
import json
import urllib.error

import pytest
from conftest import ROOT


@pytest.fixture
def mc(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("metacall", ROOT / "research/wide_lib/metacall.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    ledger = tmp_path / "spend.jsonl"
    ledger.write_text("")
    monkeypatch.setattr(mod, "LEDGER", ledger)
    monkeypatch.setattr(mod, "CAP", 1.0)
    monkeypatch.setattr(mod.time, "sleep", lambda s: None)
    monkeypatch.setenv("META_API_KEY", "test-key")
    return mod


def reply(content, tin=1000, tout=2000):
    body = {"choices": [{"message": {"content": content}}],
            "usage": {"prompt_tokens": tin, "completion_tokens": tout}}
    return io.BytesIO(json.dumps(body).encode())


def test_parse_json(mc):
    assert mc.parse_json('note {"a": 1} end') == {"a": 1}
    assert mc.parse_json('{"a": {"b": 2}} and {"c": 3}') == {"a": {"b": 2}}
    assert mc.parse_json("no object") is None
    assert mc.parse_json("") is None
    assert mc.parse_json(None) is None
    assert mc.parse_json("{not json}") is None


def test_chat_returns_content_and_logs_cost(mc, monkeypatch):
    sent = []

    def fake_urlopen(req, timeout):
        sent.append(json.loads(req.data))
        return reply("hello")

    monkeypatch.setattr(mc.urllib.request, "urlopen", fake_urlopen)
    assert mc.chat("muse-spark-1.3", [{"role": "user", "content": "hi"}], tag="t1") == "hello"
    assert sent[0]["model"] == "muse-spark-1.3"
    assert sent[0]["reasoning_effort"] == mc.EFFORT
    row = json.loads(mc.LEDGER.read_text())
    assert row["tag"] == "t1" and (row["in"], row["out"]) == (1000, 2000)
    assert row["usd"] == pytest.approx(1000 * 1.25 / 1e6 + 2000 * 4.25 / 1e6)
    assert mc.spent() == pytest.approx(row["usd"])


def test_chat_stops_at_cap(mc, monkeypatch):
    mc.LEDGER.write_text(json.dumps({"usd": 1.5}) + "\n")

    def no_call(req, timeout):
        raise AssertionError("must not call the API over the cap")

    monkeypatch.setattr(mc.urllib.request, "urlopen", no_call)
    with pytest.raises(SystemExit, match="META_CAP"):
        mc.chat("muse-ember-1.1", [])


def test_chat_stops_on_402(mc, monkeypatch):
    def pay(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 402, "Payment Required", {}, None)

    monkeypatch.setattr(mc.urllib.request, "urlopen", pay)
    with pytest.raises(SystemExit, match="402"):
        mc.chat("muse-ember-1.1", [])
    assert mc.LEDGER.read_text() == ""


def test_chat_retries_then_gives_up(mc, monkeypatch):
    calls = []

    def flaky(req, timeout):
        calls.append(1)
        raise urllib.error.HTTPError(req.full_url, 500, "err", {}, None)

    monkeypatch.setattr(mc.urllib.request, "urlopen", flaky)
    assert mc.chat("muse-ember-1.1", []) is None
    assert len(calls) == 5


def test_chat_needs_key(mc, monkeypatch):
    monkeypatch.delenv("META_API_KEY")
    with pytest.raises(SystemExit, match="META_API_KEY"):
        mc.chat("muse-ember-1.1", [])


def test_shared_ledger_is_valid():
    ledger = ROOT / "research/2026-11-07-eal-repair-001/meta_spend.jsonl"
    rows = [json.loads(line) for line in ledger.read_text().splitlines() if line.strip()]
    assert rows and all(isinstance(r["usd"], (int, float)) and r["usd"] >= 0 for r in rows)
