"""CR stopped 2 calls short (spending guard). The frozen scorer does not score an incomplete run; this gives every prediction with the missing answers
counted both ways, plus post hoc counts. Writes score_spark.txt."""
import contextlib, io, json
import cr
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    got = {r["key"]: r["parsed"] for r in map(json.loads, (cr.HERE / "runs/muse-spark-1.3.jsonl").read_text().splitlines())}
    S = {i: cr.grade(e, cr.STORED[i]["diag"]["aud_AGG_low"]["parsed"]) for i, e in cr.EPS.items()}
    N = {i: cr.grade(e, got[i + ":NOCLUE"]) for i, e in cr.EPS.items() if i + ":NOCLUE" in got}; C = {i: cr.grade(cr.EPS[i], got[i + ":CLUE"]) for i in cr.RECHECK if i + ":CLUE" in got}
    n = lambda X, m, k=None: sum(X[i][m] for i in (k or X)); M = ("flag", "named", "exact")
    miss = [i for i in cr.EPS if i not in N]; print("answers", len(got), "of 48; missing without clue:", miss, "; missing unchanged:", [i for i in cr.RECHECK if i not in C], "; unparsed", sum(not isinstance(v, dict) for v in got.values()))
    print("stored, clue, 36            ", {m: n(S, m) for m in M}); print("stored, same runs as answered", {m: n(S, m, N) for m in M}); print(f"new, no clue, {len(N)}            ", {m: n(N, m) for m in M})
    print("stored, clue, 12 rechecked  ", {m: n(S, m, cr.RECHECK) for m in M}); print(f"asked again unchanged, {len(C)}   ", {m: n(C, m) for m in M}); print("new, no clue, same runs     ", {m: n(N, m, C) for m in M})
    for name, fill in (("missing = wrong and silent", False), ("missing = right", True)):
        F = {**N, **{i: {m: fill for m in M} for i in miss}}; b, c = (sum(x[i]["exact"] and not y[i]["exact"] for i in cr.EPS) for x, y in ((S, F), (F, S)))
        P = {"T0": abs(n(C, "exact") - n(S, "exact", cr.RECHECK)) <= 3, "T1": n(S, "exact") - n(F, "exact") >= 9 and cr.mcn(b, c) < 0.05, "T2": n(F, "exact") <= 16, "T3": n(F, "named") >= 20, "T4": abs(n(F, "flag") - n(S, "flag")) <= 7}
        print(f"{name}: exact {n(F, 'exact')}/36, lost {b}, gained {c}, McNemar p {cr.mcn(b, c):.6f};", ", ".join(f"{k} {'MET' if v else 'NOT MET'}" for k, v in P.items()))
    b, c = (sum(x[i]["exact"] and not y[i]["exact"] for i in C) for x, y in ((C, N), (N, C))); print(f"fresh pairs only ({len(C)}): exact with clue {n(C, 'exact')}, without {n(N, 'exact', C)}; lost {b}, gained {c}, p {cr.mcn(b, c):.4f}")
    b, c = (sum(x[i]["flag"] and not y[i]["flag"] for i in C) for x, y in ((C, N), (N, C))); print(f"fresh pairs only: flags with clue {n(C, 'flag')}, without {n(N, 'flag', C)}; lost {b}, gained {c}, p {cr.mcn(b, c):.4f}")
    place = {}
    for i in N:
        w = set(map(str, got[i + ":NOCLUE"].get("wrong_invoices") or [])); cs = {v["currency"] for v in cr.EPS[i]["invoices"] if v["id"] in w}; o = [c for _, c, _ in cr.STORED[i]["fetched"]]
        for c in cs: place[o.index(c) + 1] = place.get(o.index(c) + 1, 0) + 1 / len(cs)
    print("blamed currency by lookup place, without clue:", dict(sorted(place.items())))
(cr.HERE / "score_spark.txt").write_text(buf.getvalue()); print(buf.getvalue(), end="")
