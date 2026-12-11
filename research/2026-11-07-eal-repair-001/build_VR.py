"""VR: build the run-variance subset. Fixed rule, stated before any VR call: the first 8 SH cases (sh00..sh07, two per patch type,
as the generator cycles amount, category, date, revocation), both items per case, from the four SH run cells. Writes mems_<view>_vr.json."""
import json
for v in ("SHM1", "SHTG", "SHAN", "SHVC"):
    ms = [m for m in json.load(open(f"mems_{v}.json")) if int(m["case_id"][2:4]) < 8]
    assert len(ms) == 16 and sorted({m["ptype"] for m in ms}) == ["amount", "category", "date", "revocation"], v
    json.dump(ms, open(f"mems_{v}_vr.json", "w"), indent=1)
    print(v, len(ms), sorted({m["case_id"] for m in ms}))
