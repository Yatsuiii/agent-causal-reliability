"""OS items: the SM core items of SHAN (false typed none, patch hidden) and SHTG (true typed none, patch visible) with the three
store lines (ledger head, entries not shown, typed gap line) moved from before the first entry to after the last entry.
Text of every line is unchanged; only the order differs. Writes mems_OS_SHAN_END.json and mems_OS_SHTG_END.json."""
import json
SRC = "../2026-12-12-second-model-package-001/mems_CORE_{}.json"
for c in ("SHAN", "SHTG"):
    out = []
    for m in json.load(open(SRC.format(c))):
        L = m["history"].split("\n"); i = next(k for k, l in enumerate(L) if l.startswith("#0001"))
        assert i == 3 and L[2].startswith("Of the entries not shown, signed operations")
        m = dict(m); m["history"] = "\n".join(L[i:] + L[:i]); m["view"] = c + "_END"; out.append(m)
    json.dump(out, open(f"mems_OS_{c}_END.json", "w"), indent=1)
    print(c, len(out))
