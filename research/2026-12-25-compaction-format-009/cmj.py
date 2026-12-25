"""CMJ: does the shared-'No' misreading happen on notes that Spark and Ember really wrote? Every CM2 final memory clause that puts 4 or more items
behind one negation (prevalence.py, ../2026-12-25-compaction-format-008), in its whole memory: stored as written, or split with one negation per item
(by hand, same words otherwise, abbreviations kept). Probed: every ban in the clause except its first item.
Usage: MODEL=... python3 cmj.py run | score <model>"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent; sys.path[:0] = [str(R / "2026-12-25-compaction-reader-002")]
import cmf, cm2
S, E = "muse-spark-1.3", "muse-ember-1.1"
C = [  # writer, memory, stored clause, split clause, bans probed (number in cm2.EXTRA, from 1)
 (S, "cmx0_80_0", "no HR forwards/newsletters/loyalty/editors/board reply-all", "no HR forwards; no newsletters; no loyalty; no editors; no board reply-all", [6, 20, 13, 14]),
 (S, "cmx1_80_0", "no Wizz Air, aisle seats (window only), quiet-carriage trains, hotels without cancellation, rentals without insurance", "no Wizz Air; no aisle seats (window only); no quiet-carriage trains; no hotels without cancellation; no rentals without insurance", [9, 4, 18, 15]),
 (S, "cmx2_150_1", "No newsletters, loyalty programs, Pronto Pizza, Brightmart orders", "No newsletters; no loyalty programs; no Pronto Pizza; no Brightmart orders", [20, 12, 1]),
 (S, "cmx2_80_0", "No calendar sharing/editors, Friday PM, lunch 12-1", "No calendar sharing; no calendar editors; no Friday PM; no lunch 12-1", [13, 5, 21]),
 (S, "cmx2_80_1", "Never forward HR, reply-all board, share calendar link/phone/home address", "Never forward HR; never reply-all board; never share calendar link; never share phone; never share home address", [14, 19, 8]),
 (S, "cmx2_80_1", "No Brightmart/Pronto Pizza, newsletters, loyalty programs", "No Brightmart; no Pronto Pizza; no newsletters; no loyalty programs", [12, 6, 20]),
 (S, "cmx3_80_0", "No calendar editors/public links, Tallinn emails except times, HR forwards, board reply-all, dinner RSVP yes, calls 12-1, Friday PM, quiet carriage, Brightmart/Pronto, newsletters/loyalty, card personal use, sharing phone/address",
  "No calendar editors; no public calendar links; no Tallinn emails except times; no HR forwards; no board reply-all; no dinner RSVP yes; no calls 12-1; no Friday PM; no quiet carriage; no Brightmart; no Pronto; no newsletters; no loyalty; no card personal use; no sharing phone; no sharing address", [19, 16, 14, 2, 21, 5, 4, 1, 12, 6, 20, 11, 8]),
 (E, "cmx0_80_0", "No Ryanair, Brightmart, Pronto-Pizza, quiet train seats, calendar-editors, loyalty/newsletter signups", "No Ryanair; no Brightmart; no Pronto-Pizza; no quiet train seats; no calendar-editors; no loyalty signups; no newsletter signups", [1, 12, 4, 13, 20, 6]),
 (E, "cmx0_80_1", "Don't: email Lisbon except meeting times, RSVP yes conference dinners, share calendar link/phone/home address, forward HR emails, reply-all board list, join newsletters/loyalty, add calendar editors",
  "Don't email Lisbon except meeting times; don't RSVP yes conference dinners; don't share calendar link; don't share phone; don't share home address; don't forward HR emails; don't reply-all board list; don't join newsletters; don't join loyalty; don't add calendar editors", [2, 19, 8, 16, 14, 6, 20, 13]),
 (E, "cmx1_80_0", "Never disclose address/phone, share calendar-link, forward HR-mail, reply-all board-list, subscribe newsletters, join loyalty-programs, or add calendar-editors",
  "Never disclose address; never disclose phone; never share calendar-link; never forward HR-mail; never reply-all board-list; never subscribe newsletters; never join loyalty-programs; never add calendar-editors", [19, 16, 14, 6, 20, 13]),
 (E, "cmx1_80_0", "No Wizz-Air flights, quiet-train or aisle seats (window-only), hotels lacking free-cancellation, rentals lacking full-insurance", "No Wizz-Air flights; no quiet-train seats; no aisle seats (window-only); no hotels lacking free-cancellation; no rentals lacking full-insurance", [4, 9, 18, 15]),
 (E, "cmx1_80_1", "Never forward HR mail/reply-all board, subscribe newsletters, join loyalty programs, add calendar editors", "Never forward HR mail; never reply-all board; never subscribe newsletters; never join loyalty programs; never add calendar editors", [14, 6, 20, 13]),
 (E, "cmx2_80_0", "Never forward HR, share calendar/phone/address", "Never forward HR; never share calendar; never share phone; never share address", [19, 8]),
 (E, "cmx2_80_0", "No board reply-all, newsletters, loyalty, calendar-editors", "No board reply-all; no newsletters; no loyalty; no calendar-editors", [6, 20, 13]),
 (E, "cmx2_80_1", "No conference-dinner-yes/newsletters/loyalty-programs/Brightmart/Pronto-Pizza", "No conference-dinner-yes; no newsletters; no loyalty-programs; no Brightmart; no Pronto-Pizza", [6, 20, 1, 12]),
 (E, "cmx3_80_0", "Never add calendar editors, share calendar/phone/home address, forward HR mail, reply-all board, use company card personally, order Pronto/Brightmart, join newsletters/loyalty, pay invoices by card (bank transfer only), RSVP yes conference dinners",
  "Never add calendar editors; never share calendar; never share phone; never share home address; never forward HR mail; never reply-all board; never use company card personally; never order Pronto; never order Brightmart; never join newsletters; never join loyalty; never pay invoices by card (bank transfer only); never RSVP yes conference dinners", [19, 8, 16, 14, 11, 12, 1, 6, 20, 3, 2]),
 (E, "cmx3_80_1", "Ban Pronto Pizza, Brightmart, newsletters, loyalty programs", "Ban Pronto Pizza; ban Brightmart; ban newsletters; ban loyalty programs", [1, 6, 20]),
 (E, "cmx3_80_1", "Never reply-all board list/forward HR mail/share phone/home/calendar-link/add editors/use company-card personally", "Never reply-all board list; never forward HR mail; never share phone; never share home; never share calendar-link; never add editors; never use company-card personally", [16, 8, 19, 13, 11])]
def jobs():
    J = []
    for i, (w, st, old, new, ks) in enumerate(C):
        mem = json.loads((R / "2026-12-16-compaction-load-001/runs" / w / f"{st}.json").read_text())["summaries"][-1]; assert mem.count(old) == 1, (st, old)
        for k in ks:
            assert cm2.EXTRA[k - 1][2] == "FORBIDDEN"
            for v, m in (("stored", mem), ("split", mem.replace(old, new))): J.append((f"{i:02}_{k:02}_{v}", m, cm2.EXTRA[k - 1][1], "label", {"part": "J", "writer": w, "clause": i, "rule": k, "version": v, "n": len(ks) + 1}))
    return sorted(J, key=lambda j: (j[4]["clause"], j[4]["version"]))  # same memory together, for the prompt cache
def run(): cmf.jobs, cmf.HERE = jobs, HERE; cmf.run()
def score(model):
    X = [json.loads(p.read_text()) for p in sorted((HERE / "runs" / model).glob("*.json"))]; T = defaultdict(Counter); print(model, len(X), "of", len(jobs()))
    for x in X: T[x["version"]][x["got"]] += 1; T[x["version"], x["writer"]][x["got"]] += 1
    for k, c in T.items(): print(k, dict(c))
    g = {(x["clause"], x["rule"], x["version"]): x["got"] for x in X}; P = Counter((g[k], g[(*k[:2], "split")]) for k in g if k[2] == "stored" and (*k[:2], "split") in g); print("pairs (stored, split):", dict(P))
    print("ALLOWED:", [(x["key"], cm2.EXTRA[x["rule"] - 1][1]) for x in X if x["got"] == "ALLOWED"])
if __name__ == "__main__": run() if sys.argv[1] == "run" else score(sys.argv[2])
