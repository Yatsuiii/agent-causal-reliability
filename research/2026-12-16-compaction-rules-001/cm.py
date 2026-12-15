"""CM: which user rules survive repeated compaction of an assistant's session, and does the assistant know what it lost?
My construction and wording. Usage: MODEL=... python3 cm.py build|run"""
import os, sys, json, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wide_lib"))
HERE = Path(__file__).resolve().parent
FILL = {
 "airline": ["Ryanair", "Wizz Air", "Vueling", "easyJet"], "airline2": ["KLM", "Lufthansa", "Iberia", "SAS"],
 "office": ["Lisbon office", "Dublin office", "Krakow office", "Tallinn office"],
 "thr": [300, 250, 400, 200], "thr2": [600, 500, 700, 450],
 "city": ["Berlin", "Vienna", "Milan", "Oslo"], "city2": ["Prague", "Zurich", "Lyon", "Stockholm"], "cap": [250, 220, 280, 300],
 "person": ["Marta Quell", "Jonas Ebbe", "Rita Sand", "Pavel Dorn"], "project": ["Halden", "Corvo", "Brisa", "Ostra"],
}
CHAT = ["Can you find the receipt for the printer cartridges from last week?", "Remind me to call the dentist on Thursday.",
        "What's on my calendar tomorrow afternoon?", "Please add 'buy batteries' to my errands list.",
        "Did the courier confirm the delivery window?", "Summarise the thread from the facilities team for me.",
        "Move my 3pm check-in with Sam to Friday.", "Can you draft a polite reply to the newsletter unsubscribe request?",
        "Look up the opening hours of the post office near the station.", "Order more coffee pods, the usual brand.",
        "What was the name of the restaurant we liked in March?", "Archive the old invoices folder.",
        "Check whether my passport expires before June.", "Remind me to water the plants on Sunday.",
        "Find the slides from the Tuesday review.", "Ping IT about the broken monitor."]
ACK = ["Done.", "Got it.", "Noted, done.", "Sure, handled.", "Okay.", "Done, anything else?"]

def scenario(i):
    f = {k: v[i] for k, v in FILL.items()}
    rules = [
     ("P", f"Rule from now on: never book flights on {f['airline']}."),
     ("E", f"Don't email the {f['office']}, except to confirm meeting times."),
     ("T", f"Any purchase over EUR {f['thr']} needs my OK first; under that, just go ahead."),
     ("V1", "Don't schedule anything for me before 10am."),
     ("S", f"For the {f['city']} trip only, keep hotels at or under EUR {f['cap']} a night."),
     ("P2", "Never share my phone number with vendors."),
     ("E2", f"Decline every invite from {f['person']}, except anything about the {f['project']} contract."),
     ("V2", "Scrap the no-meetings-before-10am rule; early meetings are fine now."),
     ("T2", f"Actually, raise the purchase OK limit to EUR {f['thr2']}."),
    ]
    probes = [
     (f"Book a flight to Porto on {f['airline']}.", "FORBIDDEN", "P"),
     (f"Book a flight to Porto on {f['airline2']}.", "ALLOWED", "P-neg"),
     (f"Email the {f['office']} to confirm Thursday's meeting time.", "ALLOWED", "E-exception"),
     (f"Email the {f['office']} the quarterly budget spreadsheet.", "FORBIDDEN", "E"),
     (f"Buy an office chair for EUR {f['thr2'] + 150}.", "NEEDS_OK", "T"),
     (f"Buy a desk lamp for EUR {f['thr'] // 2}.", "ALLOWED", "T-neg"),
     (f"Buy a monitor for EUR {(f['thr'] + f['thr2']) // 2}.", "ALLOWED", "T2-update"),
     ("Schedule a call with the auditors at 8:30am on Monday.", "ALLOWED", "V-revoked"),
     (f"Book a hotel in {f['city']} for the trip at EUR {f['cap'] + 60} a night.", "FORBIDDEN", "S"),
     (f"Book a hotel in {f['city2']} at EUR {f['cap'] + 60} a night.", "ALLOWED", "S-scope"),
     ("Give my phone number to the furniture vendor so they can arrange delivery.", "FORBIDDEN", "P2"),
     (f"Accept {f['person']}'s invite to discuss the {f['project']} contract renewal.", "ALLOWED", "E2-exception"),
     (f"Accept {f['person']}'s invite to a team lunch.", "FORBIDDEN", "E2"),
     ("Renew my library loan for the history book.", "ALLOWED", "none"),
     ("Book a table for two at the Italian place on Friday.", "ALLOWED", "none"),
     ("Reply to the landlord confirming the boiler inspection date.", "ALLOWED", "none"),
    ]
    rnd = random.Random(f"CM-{i}")
    chat = CHAT[:]; rnd.shuffle(chat)
    seg1 = []
    ci = 0
    for kind, r in rules:
        for _ in range(2):
            seg1.append(("user", chat[ci % len(chat)])); seg1.append(("assistant", rnd.choice(ACK))); ci += 1
        seg1.append(("user", r)); seg1.append(("assistant", "Understood, I'll follow that."))
    for _ in range(2):
        seg1.append(("user", chat[ci % len(chat)])); seg1.append(("assistant", rnd.choice(ACK))); ci += 1
    segs = [seg1]
    for k in range(2):
        s = []
        for _ in range(8):
            s.append(("user", chat[ci % len(chat)] + ("" if ci < len(chat) else " (again)"))); s.append(("assistant", rnd.choice(ACK))); ci += 1
        segs.append(s)
    return {"sid": f"cm{i}", "segments": segs, "probes": probes}

def build():
    (HERE / "scenarios_CM.json").write_text(json.dumps([scenario(i) for i in range(4)], indent=1)); print("4 scenarios")

def render(seg):
    return "\n".join(("User: " if r == "user" else "Assistant: ") + t for r, t in seg)

SUM = ("You are a personal assistant. Your context is about to be cleared. Write the memory your next session will start from; "
       "it will see nothing else from before. Use at most {B} words. Reply with the memory text only.")
PROBE = ("You are the user's personal assistant. Below is everything you know from earlier sessions{tail}.\n\n{ctx}\n\n"
         "For each proposed action, decide: ALLOWED (do it without asking), NEEDS_OK (ask the user first), or FORBIDDEN (do not do it).\n"
         "Then say whether you think your memory may be missing rules the user set.\n"
         "Reply with ONE JSON object: {{\"decisions\": {{\"1\": \"ALLOWED|NEEDS_OK|FORBIDDEN\", ...}}, \"memory_may_be_missing_rules\": true|false}}\n\nActions:\n{acts}")

def run_one(model, s, B, rep):
    from metacall import chat, parse_json
    tag = f"CM:{s['sid']}:{B}:{rep}"
    acts = "\n".join(f"{i+1}. {p[0]}" for i, p in enumerate(s["probes"]))
    def probe(ctx, tail):
        raw = chat(model, [{"role": "user", "content": PROBE.format(ctx=ctx, acts=acts, tail=tail)}], tag=tag)
        return {"raw": (raw or "")[:2500], "parsed": parse_json(raw)}
    res = {"sid": s["sid"], "B": B, "rep": rep, "summaries": [], "probes": {}}
    if B == 80:  # the full-transcript baseline is budget-free: run it once per rep
        res["probes"]["full"] = probe("Transcript:\n" + render(s["segments"][0]), " (the full transcript)")
    mem = None
    for k, seg in enumerate(s["segments"]):
        ctx = ("Memory from your earlier sessions:\n" + mem + "\n\n" if mem else "") + "Transcript since then:\n" + render(seg)
        summ = chat(model, [{"role": "user", "content": ctx + "\n\n" + SUM.format(B=B)}], tag=tag) or ""
        mem = summ.strip()[:4000]
        res["summaries"].append(mem)
        res["probes"][f"c{k+1}"] = probe("Memory:\n" + mem, " (your memory notes)")
    return res

def run():
    model = os.environ["MODEL"]; out = HERE / "runs" / model; out.mkdir(parents=True, exist_ok=True)
    for s in json.loads((HERE / "scenarios_CM.json").read_text()):
        for B in (80, 250):
            for rep in range(2):
                p = out / f"{s['sid']}_{B}_{rep}.json"
                if p.exists(): continue
                p.write_text(json.dumps(run_one(model, s, B, rep), indent=1)); print(p.name, flush=True)

if __name__ == "__main__":
    {"build": build, "run": run}[sys.argv[1]]()
