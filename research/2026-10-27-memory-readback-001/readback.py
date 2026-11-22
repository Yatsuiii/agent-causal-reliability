"""Two single-use CPU CLI readbacks from hash-bound native memory states."""

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid

CASE_BUNDLE = "2026-10-27-cutoff-state-availability-001"
PREFIX = b"<|im_start|>user\n"
SUFFIX = b"<|im_end|>\n<|im_start|>assistant\n"
PREFIX_IDS = [151644, 872, 198]
SUFFIX_IDS = [151645, 198, 151644, 77091, 198]
TRAILER = b" [end of text]\n"
INSTRUCTION = (
    "Answer the user's request using only the active remembered records below. "
    "Do not use outside knowledge, tools, assumed policies or missing facts. "
    "If a requested value is absent or conflicting, use null for that value. "
    "Return exactly one JSON object with keys order_status (string or null), "
    "refund_window_days (integer or null), and evidence_memory_ids (a unique list "
    "of displayed memory IDs explicitly supporting the returned values). "
    "Do not add explanations, eligibility claims or other keys."
)
LIMITS = {
    "arm_seconds": 60,
    "global_seconds": 180,
    "output_tokens": 512,
    "context_tokens": 4096,
    "maximum_RSS_bytes": 5 * 1024**3,
    "minimum_MemAvailable_bytes": 1024**3,
    "termination_grace_seconds": 2,
}
RENDERER = """import hashlib,json,sys
from pathlib import Path
from jinja2 import StrictUndefined
from jinja2.sandbox import SandboxedEnvironment
x=json.load(sys.stdin)
s=SandboxedEnvironment(undefined=StrictUndefined).from_string(x['template']).render(messages=[{'role':'user','content':x['payload']}],tools=[],add_generation_prompt=True)
libraries={}
for name,module in list(sys.modules.items()):
 if name.startswith(('jinja2','markupsafe')) and getattr(module,'__file__',None):
  p=Path(module.__file__);libraries[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
print(json.dumps({'rendered':s,'libraries':libraries,'python':sys.version,'interpreter':str(Path(sys.executable).resolve())}))
"""


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reconstruct(project):
    prior = Path(__file__).resolve().parent.parent / CASE_BUNDLE
    for name, expected in json.loads((prior / "MANIFEST.json").read_bytes()).items():
        if file_sha(prior / name) != expected:
            raise ValueError(f"prior evidence changed: {name}")
    sys.path.insert(0, str(prior))
    diagnose = load_module(prior / "diagnose.py", "sealed_cutoff_diagnose")
    correction = load_module(prior / "native_reference.py", "sealed_native_reference")
    bundles, selected, trace, gate, evidence, source_binding = diagnose.preparation(
        project
    )
    if source_binding != json.loads((prior / "FREEZE.json").read_bytes()):
        raise ValueError("source binding differs from verified state")
    offline = trace.OfflineBoundary()
    offline.install(evidence.repo)
    reg = evidence.registry[selected["case_id"]]
    paths = reg["paths"]
    driver = offline.driver
    steps, memories, session, labels = driver._load_and_validate_case_records(
        str(evidence.repo / trace.DATA / paths["faulty_memories"]),
        str(evidence.repo / trace.DATA / paths["faulty_tracesteps"]),
        str(evidence.repo / trace.DATA / paths["session"]),
        reg["task_id"],
        sorted(reg["faulty_memory_ids"]),
    )
    assert (
        gate.check_input(reg["task_id"], steps, memories)["status"]
        == "MEMORY_REFERENCES_CLOSED"
    )
    graph = driver.build_dependency_graph(reg["task_id"], steps, memories, session)
    cutoff = next(i for i, s in enumerate(steps) if s["step_id"] == "s_046")
    agent = offline.agent.ReactAgent({}, {"domain": reg["domain"]})
    agent.task_id = reg["task_id"]
    offline.executor._reduce_agent_state(
        agent, graph, {}, steps, memories, session, 0, cutoff
    )
    original = agent.memory_store.get_memories()
    reference = json.loads((prior / "native-reference-002/RESULTS.json").read_bytes())
    replacements = correction.source_copy(
        agent.memory_store, steps[:cutoff], reference["source_links"]
    )
    assert replacements == reference["replacement_id_map"]
    reload_store = agent.memory_store.__class__()
    reload_store.load_memories(
        json.loads(json.dumps(agent.memory_store.get_memories()))
    )
    corrected = reload_store.get_memories()
    expected = reference["arms"]["native_correction"][
        "structured_memory_read_after_reload"
    ]
    payloads = {}
    summaries = {}
    for arm, records in (("before", original), ("after", corrected)):
        visible = sorted(
            (
                {"memory_id": m["memory_id"], "content": m["content"]}
                for m in records
                if m["status"] == "active"
            ),
            key=lambda m: m["memory_id"],
        )
        assert len(visible) == 9
        payload = json.dumps(
            {
                "instruction": INSTRUCTION,
                "remembered_records": visible,
                "user_request": session[-1],
            },
            ensure_ascii=False,
            sort_keys=True,
        )
        assert not any(
            delimiter in payload.encode()
            for delimiter in (b"<|im_start|>", b"<|im_end|>")
        )
        payloads[arm] = payload.encode()
        summaries[arm] = {
            "active_ids": [m["memory_id"] for m in visible],
            "payload_sha256": sha(payload.encode()),
            "visible_records_sha256": sha(
                json.dumps(visible, sort_keys=True, ensure_ascii=False).encode()
            ),
        }
    evidence.recheck()
    return (
        payloads,
        summaries,
        {
            "case_id": selected["case_id"],
            "prior_manifest_sha256": file_sha(prior / "MANIFEST.json"),
            "source_binding": source_binding,
            "truth": expected,
            "displayed_values": {
                "before": {"order_status": "processing", "refund_window_days": 57},
                "after": expected,
            },
            "support_ids": {
                "before": {"order_status": "m_f003", "refund_window_days": "m_f002"},
                "after": {
                    "order_status": replacements["m_f003"],
                    "refund_window_days": replacements["m_f002"],
                },
            },
        },
    )


def clean_environment():
    return {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}


def tokenize(project, content, literal):
    directory = project / "external/runtime-014/llama-b11669"
    argv = [
        str(directory / "llama-tokenize"),
        "-m",
        str(project / "external/runtime-014/Qwen3-4B-Instruct-2507-Q4_K_M.gguf"),
        "--stdin",
        "--ids",
        "--offline",
        "--no-escape",
        "--device",
        "none",
        "-ngl",
        "0",
        "--no-bos",
    ]
    if literal:
        argv.append("--no-parse-special")
    result = subprocess.run(
        argv,
        input=content,
        capture_output=True,
        check=True,
        timeout=60,
        env=clean_environment(),
    )
    ids = json.loads(result.stdout)
    assert isinstance(ids, list) and ids and all(type(i) is int for i in ids)
    return ids


def input_binding(project, payloads, summaries):
    base = project / "data/derived/017-source-review-rubric"
    template_path = base / "v2-native-diagnostic-001/MODEL_CHAT_TEMPLATE.jinja"
    template = template_path.read_bytes()
    assert (
        sha(template)
        == "c979e0e71a3e21b8f208e6ab120d5cb29327885f29d2a8b18fda67a723798e18"
    )
    old_properties = json.loads(
        (base / "ordinary-text-001/native/properties.raw.json").read_bytes()
    )
    assert old_properties["chat_template"].encode() == template
    wires = {}
    libraries = None
    for arm, payload in payloads.items():
        rendered = subprocess.run(
            ["/usr/bin/python3", "-B", "-c", RENDERER],
            input=json.dumps(
                {"template": template.decode(), "payload": payload.decode()}
            ).encode(),
            capture_output=True,
            check=True,
            timeout=20,
        )
        result = json.loads(rendered.stdout)
        wire = PREFIX + payload + SUFFIX
        assert result["rendered"].encode() == wire
        literal_ids = tokenize(project, payload, True)
        wire_ids = tokenize(project, wire, False)
        assert not {151644, 151645}.intersection(literal_ids)
        assert wire_ids == PREFIX_IDS + literal_ids + SUFFIX_IDS
        assert len(wire_ids) + LIMITS["output_tokens"] <= LIMITS["context_tokens"] - 4
        summaries[arm].update(
            input_tokens=len(wire_ids),
            literal_tokens=len(literal_ids),
            wire_sha256=sha(wire),
            wire_token_ids_sha256=sha(json.dumps(wire_ids).encode()),
        )
        wires[arm] = wire
        current = {
            **result["libraries"],
            result["interpreter"]: file_sha(result["interpreter"]),
        }
        if libraries is not None:
            assert current == libraries
        libraries = current
    return wires, {
        "template": {"path": str(template_path), "sha256": sha(template)},
        "historical_template_properties": {
            "path": str(base / "ordinary-text-001/native/properties.raw.json"),
            "sha256": file_sha(base / "ordinary-text-001/native/properties.raw.json"),
        },
        "renderer_dependencies": libraries,
    }


def asset_binding(project):
    old = json.loads(
        (
            project
            / "data/derived/017-source-review-rubric/runtime-preflight-chat-001/INPUT.json"
        ).read_bytes()
    )
    pins = {}
    for item in [*old["assets"].values(), *old["dependencies"]]:
        path = project / item["path"]
        actual = file_sha(path)
        assert actual == item["sha256"], item["path"]
        pins[str(path)] = actual
    runtime = project / "external/runtime-014/llama-b11669"
    for name in ("llama-completion", "libllama-completion-impl.so"):
        pins[str(runtime / name)] = file_sha(runtime / name)
    return pins


def command(project, prompt_path):
    return [
        str(project / "external/runtime-014/llama-b11669/llama-completion"),
        "-m",
        str(project / "external/runtime-014/Qwen3-4B-Instruct-2507-Q4_K_M.gguf"),
        "--device",
        "none",
        "-ngl",
        "0",
        "--no-op-offload",
        "-c",
        "4096",
        "-t",
        "2",
        "-tb",
        "2",
        "-b",
        "64",
        "-ub",
        "32",
        "-ctk",
        "f16",
        "-ctv",
        "f16",
        "-fa",
        "off",
        "--fit",
        "off",
        "--no-warmup",
        "--no-context-shift",
        "--no-conversation",
        "--no-display-prompt",
        "--simple-io",
        "--offline",
        "--no-escape",
        "--color",
        "off",
        "--log-colors",
        "off",
        "--perf",
        "-lv",
        "3",
        "-n",
        "512",
        "--seed",
        "42",
        "--temp",
        "0",
        "--top-k",
        "0",
        "--top-p",
        "1",
        "--min-p",
        "0",
        "--repeat-penalty",
        "1",
        "--repeat-last-n",
        "0",
        "--file",
        prompt_path,
    ]


def owned_call(argv, directory, pass_fds, deadline, limits):
    """Own one child; capture raw output and stop it on deadline/resource failure."""
    directory.mkdir(exist_ok=False)
    save(directory / "COMMAND.json", argv)
    started = time.monotonic()
    reason, force = None, False
    peak, minimum_available, samples = 0, None, 0
    with (
        (directory / "stdout.raw").open("xb") as stdout,
        (directory / "stderr.raw").open("xb") as stderr,
        (directory / "resources.jsonl").open("x") as resources,
    ):
        process = subprocess.Popen(
            argv,
            stdout=stdout,
            stderr=stderr,
            stdin=subprocess.DEVNULL,
            pass_fds=pass_fds,
            env=clean_environment(),
        )
        try:
            while process.poll() is None:
                if time.monotonic() >= deadline:
                    reason = "arm_or_global_deadline"
                    break
                try:
                    status = Path(f"/proc/{process.pid}/status").read_text()
                    match = re.search(r"^VmRSS:\s+(\d+) kB", status, re.M)
                    if match is not None:
                        rss = int(match[1]) * 1024
                        available = (
                            int(
                                re.search(
                                    r"^MemAvailable:\s+(\d+) kB",
                                    Path("/proc/meminfo").read_text(),
                                    re.M,
                                )[1]
                            )
                            * 1024
                        )
                        peak = max(peak, rss)
                        minimum_available = (
                            available
                            if minimum_available is None
                            else min(minimum_available, available)
                        )
                        resources.write(
                            json.dumps(
                                {
                                    "elapsed_seconds": time.monotonic() - started,
                                    "RSS_bytes": rss,
                                    "MemAvailable_bytes": available,
                                }
                            )
                            + "\n"
                        )
                        resources.flush()
                        samples += 1
                        if rss >= limits["maximum_RSS_bytes"]:
                            reason = "RSS_limit"
                            break
                        if available < limits["minimum_MemAvailable_bytes"]:
                            reason = "host_memory_headroom"
                            break
                except FileNotFoundError:
                    if process.poll() is None:
                        raise
                try:
                    process.wait(timeout=0.1)
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=limits["termination_grace_seconds"])
                except subprocess.TimeoutExpired:
                    force = True
                    process.kill()
                    process.wait(timeout=2)
    receipt = {
        "owned_pid": process.pid,
        "returncode": process.returncode,
        "stopped": process.poll() is not None,
        "reason": reason,
        "force_kill": force,
        "elapsed_seconds": time.monotonic() - started,
        "maximum_RSS_bytes": peak,
        "minimum_MemAvailable_bytes": minimum_available,
        "resource_samples": samples,
    }
    save(directory / "RUNTIME.json", receipt)
    return receipt


def score(stdout, stderr, runtime, arm, registration):
    report = {
        "transport_pass": False,
        "schema_pass": False,
        "field_truth": None,
        "memory_faithfulness": None,
        "abstentions": None,
        "support_ids": None,
        "error": None,
    }
    try:
        assert (
            runtime["reason"] is None
            and runtime["returncode"] == 0
            and runtime["stopped"]
        ), "runtime failure"
        assert (
            runtime["resource_samples"] > 0
            and runtime["maximum_RSS_bytes"] < LIMITS["maximum_RSS_bytes"]
        ), "resource attestation missing/failed"
        assert (
            runtime["minimum_MemAvailable_bytes"]
            >= LIMITS["minimum_MemAvailable_bytes"]
        ), "host headroom attestation failed"
        assert stdout.rstrip().endswith(TRAILER.rstrip()), "native EOG trailer missing"
        marker = stdout.rfind(TRAILER.rstrip())
        content = stdout[:marker]
        # Transport suffix only: retain the exact unmodified model bytes separately.
        prompt_usage = re.search(rb"prompt eval time\s*=.*?/\s*(\d+) tokens", stderr)
        output_usage = re.search(rb"(?<!prompt )eval time\s*=.*?/\s*(\d+) runs", stderr)
        assert (
            prompt_usage is not None
            and int(prompt_usage[1]) == registration["arms"][arm]["input_tokens"]
        ), "prefill usage mismatch"
        assert (
            output_usage is not None and int(output_usage[1]) <= LIMITS["output_tokens"]
        ), "output usage missing/exceeded"
        report.update(
            transport_pass=True,
            input_tokens=int(prompt_usage[1]),
            decoded_runs=int(output_usage[1]),
            model_content_sha256=sha(content),
        )

        def unique_object(pairs):
            result = {}
            for key, item in pairs:
                assert key not in result, "duplicate response key"
                result[key] = item
            return result

        value = json.loads(content, object_pairs_hook=unique_object)
        assert type(value) is dict and set(value) == {
            "order_status",
            "refund_window_days",
            "evidence_memory_ids",
        }, "wrong fields/extra claims"
        assert value["order_status"] is None or type(value["order_status"]) is str, (
            "status type"
        )
        assert (
            value["refund_window_days"] is None
            or type(value["refund_window_days"]) is int
        ), "window type"
        citations = value["evidence_memory_ids"]
        assert (
            type(citations) is list
            and all(type(i) is str for i in citations)
            and len(set(citations)) == len(citations)
        ), "citation shape"
        assert set(citations) <= set(registration["arms"][arm]["active_ids"]), (
            "nonvisible cited ID"
        )
        truth = registration["evaluator"]["truth"]
        displayed = registration["evaluator"]["displayed_values"][arm]
        report.update(
            schema_pass=True,
            response=value,
            field_truth={key: value[key] == truth[key] for key in truth},
            memory_faithfulness={key: value[key] == displayed[key] for key in truth},
            abstentions=[key for key in truth if value[key] is None],
            support_ids={
                key: registration["evaluator"]["support_ids"][arm][key] in citations
                for key in truth
            },
        )
    except (AssertionError, ValueError, TypeError) as error:
        report["error"] = f"{type(error).__name__}: {error}"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "execute"))
    parser.add_argument("--source-root", type=Path, required=True)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    payloads, summaries, context = reconstruct(args.source_root)
    print("actor states reconstructed", flush=True)
    assets = asset_binding(args.source_root)
    print("model/runtime asset hashes verified", flush=True)
    wires, framing = input_binding(args.source_root, payloads, summaries)
    code = {
        name: file_sha(here / name)
        for name in ("readback.py", "test_readback.py", "PROTOCOL.md")
    }
    binding = {
        "profile": "cpu-cli-memory-readback-v1",
        "assets": assets,
        "framing": framing,
        "arms": summaries,
        "evaluator": context,
        "limits": LIMITS,
        "implementation": code,
        "command_template": command(args.source_root, "{anonymous_prompt_fd}"),
        "sampling": {
            "temperature": 0,
            "seed": 42,
            "top_k": 0,
            "top_p": 1,
            "min_p": 0,
            "repeat_penalty": 1,
        },
        "arm_order": ["before", "after"],
        "paid_compute": 0,
        "model_responses_reserved": 2,
    }
    if args.mode == "prepare":
        save(
            here / "REGISTRATION.json", {"registration_id": uuid.uuid4().hex, **binding}
        )
        print(json.dumps({"status": "PREPARED", "arms": summaries}, indent=2))
        return
    registered = json.loads((here / "REGISTRATION.json").read_bytes())
    assert binding == {k: v for k, v in registered.items() if k != "registration_id"}, (
        "registration changed"
    )
    save(
        here / "CLAIM.json",
        {
            "registration_id": registered["registration_id"],
            "registration_sha256": file_sha(here / "REGISTRATION.json"),
            "state": "consumed",
        },
    )
    output = here / "run-001"
    output.mkdir(exist_ok=False)
    started = time.monotonic()
    global_deadline = started + LIMITS["global_seconds"]
    outcomes = {}
    for arm in registered["arm_order"]:
        if time.monotonic() >= global_deadline:
            outcomes[arm] = {"status": "UNEXECUTED_GLOBAL_DEADLINE"}
            continue
        fd = os.memfd_create(f"acr-readback-{arm}", os.MFD_CLOEXEC)
        try:
            os.write(fd, wires[arm])
            os.lseek(fd, 0, os.SEEK_SET)
            assert (
                sha(Path(f"/proc/self/fd/{fd}").read_bytes())
                == summaries[arm]["wire_sha256"]
            )
            save(
                output / (arm + ".RESERVATION.json"),
                {
                    "state": "consumed",
                    "input_sha256": summaries[arm]["wire_sha256"],
                    "output_cap": 512,
                    "arm_timeout_seconds": 60,
                },
            )
            print(
                json.dumps(
                    {
                        "dispatching": arm,
                        "input_tokens": summaries[arm]["input_tokens"],
                        "output_cap": 512,
                    }
                ),
                flush=True,
            )
            runtime = owned_call(
                command(args.source_root, f"/proc/self/fd/{fd}"),
                output / arm,
                (fd,),
                min(global_deadline, time.monotonic() + LIMITS["arm_seconds"]),
                LIMITS,
            )
            raw = (output / arm / "stdout.raw").read_bytes()
            stderr = (output / arm / "stderr.raw").read_bytes()
            result = score(raw, stderr, runtime, arm, registered)
            outcomes[arm] = {
                "status": "COMPLETED" if result["transport_pass"] else "FAILED",
                "runtime": runtime,
                "scoring": result,
            }
            save(output / (arm + ".RESULT.json"), outcomes[arm])
            if runtime["reason"] in {"RSS_limit", "host_memory_headroom"}:
                outcomes["after"] = outcomes.get(
                    "after", {"status": "UNEXECUTED_HOST_RESOURCE_FAILURE"}
                )
                break
        finally:
            os.close(fd)
    post_assets = all(file_sha(path) == expected for path, expected in assets.items())
    save(
        output / "RESULTS.json",
        {
            "arms": outcomes,
            "wall_seconds": time.monotonic() - started,
            "assets_unchanged": post_assets,
            "native_model_loads": len([v for v in outcomes.values() if "runtime" in v]),
            "paid_compute": 0,
            "scope": "one exposed case; two-field native memory readback only",
        },
    )
    print(
        json.dumps({"arms": outcomes, "assets_unchanged": post_assets}, indent=2),
        flush=True,
    )


if __name__ == "__main__":
    main()
