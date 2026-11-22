"""Independent retained-log audit; no model, tokenizer or calibration imports."""

import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_bytes())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify():
    reg = read("REGISTRATION.json")
    for path, expected in reg["pins"].items():
        assert file_sha(path) == expected, path
    if (HERE / "MANIFEST.json").exists():
        for path, expected in read("MANIFEST.json").items():
            assert file_sha(HERE / path) == expected, path
    claim = read("CLAIM.json")
    assert claim["state"] == "consumed"
    assert claim["registration_sha256"] == file_sha(HERE / "REGISTRATION.json")
    all_results = read("run-001/RESULTS.json")
    rows = all_results["rows"]
    assert len(rows) == reg["native_invocations_reserved"] == 8
    assert (
        all_results["generated_responses"] == reg["generated_responses_reserved"] == 0
    )
    assert all_results["wall_seconds"] < reg["limits"]["global_seconds"]
    exact = {"--file": 0, "--binary-file": 0}
    for index, (case, loader) in enumerate(reg["order"]):
        directory = f"run-001/cell-{index + 1:02d}"
        stdout = (HERE / directory / "stdout.raw").read_bytes()
        stderr = (HERE / directory / "stderr.raw").read_bytes()
        assert not stdout.strip()
        # The pinned performance printer clamps unused context counters to 1.
        # The sampler's actual zero count and n_predict0 attest no responses here.
        assert re.search(rb"samplers time\s*=\s*0\.00 ms\s*/\s*0 tokens", stderr)
        assert b"n_predict = 0," in stderr and b"-> greedy" in stderr
        assert b"temp = 0.000" in stderr
        assert b"[end of text]" not in stdout
        begin = stderr.index(b"llama_completion: prompt: '") + len(
            b"llama_completion: prompt: '"
        )
        finish = stderr.index(
            b"'\nllama_completion: number of tokens in prompt = ", begin
        )
        actual = stderr[begin:finish]
        count = int(stderr[finish:].split(b" = ", 1)[1].split(b"\n", 1)[0])
        token_ids = []
        for line in stderr[finish:].splitlines():
            first, separator, _ = line.partition(b" -> '")
            if separator and first.strip().isdigit():
                token_ids.append(int(first.strip()))
        entry = reg["cases"][case]
        raw = entry["wire"].encode()
        assert sha(raw) == entry["wire_sha256"]
        expected = raw[:-1] if loader == "--file" and raw.endswith(b"\n") else raw
        assert actual == expected == entry["variants"][loader]["bytes"].encode()
        assert count == len(token_ids)
        assert token_ids == entry["variants"][loader]["tokens"]
        is_exact = (
            actual == raw and token_ids == entry["variants"]["--binary-file"]["tokens"]
        )
        exact[loader] += is_exact
        row = read(directory + "/RESULT.json")
        assert row == rows[index]
        assert row["case"] == case and row["loader"] == loader
        assert row["exact_input_gate"] == is_exact
        assert row["loaded_bytes_sha256"] == sha(actual)
        assert row["loaded_token_ids_sha256"] == sha(json.dumps(token_ids).encode())
        argv = read(directory + "/COMMAND.json")
        assert [
            "/proc/self/fd/{fd}" if arg.startswith("/proc/self/fd/") else arg
            for arg in argv
        ] == reg["command_template"][loader]
        fd = read(directory + ".FD.json")
        assert fd["seals"] == 15 and fd["before_sha256"] == fd["after_sha256"] == sha(
            raw
        )
        runtime = read(directory + "/RUNTIME.json")
        assert runtime == row["runtime"]
        assert (
            runtime["stopped"]
            and runtime["returncode"] == 0
            and runtime["reason"] is None
        )
        assert not runtime["force_kill"]
        assert runtime["elapsed_seconds"] < reg["limits"]["arm_seconds"]
        samples = [
            json.loads(line)
            for line in (HERE / directory / "resources.jsonl").read_text().splitlines()
        ]
        assert len(samples) == runtime["resource_samples"] > 0
        assert (
            max(s["RSS_bytes"] for s in samples)
            == runtime["maximum_RSS_bytes"]
            < reg["limits"]["maximum_RSS_bytes"]
        )
        assert (
            min(s["MemAvailable_bytes"] for s in samples)
            == runtime["minimum_MemAvailable_bytes"]
            >= reg["limits"]["minimum_MemAvailable_bytes"]
        )
    assert exact == {"--file": 1, "--binary-file": 4}
    return {
        "verified": True,
        "candidate_exact": "4/4",
        "baseline_exact": "1/4",
        "expected_baseline_mismatches_rejected": 3,
        "zero_sampling_native_invocations": 8,
        "additional_native_invocations_during_verification": 0,
        "prior_trial_unchanged": True,
        "pins_checked": len(reg["pins"]),
        "scope": "synthetic input loading/tokenization only; no prefill or decode",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
