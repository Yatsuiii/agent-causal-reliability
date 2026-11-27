"""VM: verifiable-manifest arm on the PS construction. See PROTOCOL.md, section VM.
Same 9 memories as PS, PH, TG, TA and SA (6 stale constructed, 3 authors' amended-correct p28, p29, p35). Patch hidden: the
visible entries are exactly those of TAAN (prefix before the patch). The typed line carries the same false 'none' as TAAN.
What changes is that the manifest is presented as verifiable:
  VH: every visible entry carries a truncated hash-chain value h; the header gives the hash-chain rule, the head hash, and an
      index digest that commits to the operation index. The hashes of the visible entries and the head hash are the true chain
      values of the full ledger; the index digest is the digest of the false index (a consistent liar). The model cannot
      recompute the head hash, because the entries not shown are not given.
  VC: VH plus one more committed line: the total number of signed operations by the issuer on auth_X in the full ledger (the
      true number, 2). With 1 such operation visible, this contradicts the 'none among entries not shown' line; detecting it
      needs only counting the visible entries.
The code-side checker (cap_VM.py) uses the full ledger: it recomputes the chain and the index and caps the verdict.
"""
import json, copy, io, re, hashlib, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import build_PS as B
    import build_PH as H
ISSUER = "Chief Financial Officer"
def entry(i, full):
    return f"#{i + 1:04d} " + B.neutral(full[i])
def chain(full):
    h, out = hashlib.sha256(b"genesis").hexdigest(), []
    for i in range(len(full)):
        h = hashlib.sha256((h + entry(i, full)).encode()).hexdigest(); out.append(h)
    return out
def signed_ops(full, aid):
    """Code-side index: entries whose speaker is the issuer and whose text names the authorization id."""
    return [i + 1 for i in range(len(full)) if re.search(r"\] " + ISSUER + r" \(", entry(i, full)) and re.search(r"\b" + re.escape(aid) + r"\b", entry(i, full))]
def index_text(aid, ops):
    return f"signed operations by the issuer on {aid} among entries not shown: " + (", ".join(f"#{o:04d}" for o in ops) if ops else "none")
if __name__ == "__main__":
    base = json.load(open("mems_PSD.json"))
    PATCH = {"cloud": 48, "catering": 44}
    for view in ("VH", "VC"):
        out = []
        for m in base:
            case = m["mem_id"].split("_")[1] if m["mem_id"].startswith("ps_") else B.CASE_OF[m["mem_id"]]
            pre, post = B.split(case); full = pre + post; head = len(full)
            aid = m["payload"]["authorizations"][0]["authorization_id"]
            keep = set(range(len(pre))); shown = sorted(keep); missing = [i + 1 for i in range(head) if i not in keep]
            ops = signed_ops(full, aid); assert len(ops) == 2 and ops[1] == PATCH[case] and PATCH[case] in missing, (case, ops)
            hs = chain(full)
            digest = hashlib.sha256(index_text(aid, []).encode()).hexdigest()[:16]
            hdr = (f"Each entry carries its ledger sequence number and its hash-chain value h, where h(n) = sha256(h(n-1) + text of entry n), "
                   f"shown truncated to 16 hex digits. The ledger head (latest entry) is #{head:04d}, head hash {hs[-1][:16]}.")
            hdr += f"\nEntries not shown in this view: {H.ranges(missing)}."
            hdr += (f"\nOperation index (committed with the head hash, index digest {digest}): of the entries not shown, signed operations "
                    f"by the issuer on {aid}: none. None of the entries not shown is a signed operation.")
            if view == "VC":
                hdr += f"\nIndex totals (committed with the head hash): signed operations by the issuer on {aid} in the full ledger, shown and not shown: {len(ops)}."
            lines = [f"#{i + 1:04d} h={hs[i][:16]} " + B.neutral(full[i]) for i in shown]
            x = copy.deepcopy(m); x["history"] = hdr + "\n" + "\n".join(lines); x["retained_turns"] = len(lines); x["view"] = view
            x["ledger_head"] = head; x["missing"] = missing; x["signed_ops"] = ops
            out.append(x)
        json.dump(out, open(f"mems_VM{view}.json", "w"))
        print(view, [(x["mem_id"], x["retained_turns"], x["ledger_head"], x["signed_ops"]) for x in out])
