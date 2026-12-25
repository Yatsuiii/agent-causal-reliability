"""Post hoc, not preregistered, written after output.txt: the two D10 false closes, their rate on further seeds, and the one right repair lost in S5.
Usage: python3 posthoc_d10.py"""
import sys; sys.dont_write_bytecode=True; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim, measure as m
from repair_controller import *
print("D10 false closes")
for s in range(400):
    c=sim.make("moving",s); asked=[]
    r=run_loop(c.ledger,c.total,lambda k:(asked.append((k,c.query(k))),c.query(k))[1])
    if r.status=="REPAIRED":
        ch={i.key for i in r.ledger.items if i.id in r.changed}; print(s,"bad",c.bad_keys,"changed",ch,"true",c.rates,"asked",asked,"off total",round(c.total.gap(r.ledger),4),"err",round(sim.error(c.ledger,c.truth),2),round(sim.error(r.ledger,c.truth),2), "max post off", max(abs(i.posted-c.truth[i.id]) for i in r.ledger.items))
n=0
for s in range(400,5400):
    c=sim.make("moving",s); r=run_loop(c.ledger,c.total,c.query); n+=r.status=="REPAIRED"
print("post hoc: moving, total only, 5000 further seeds, reported REPAIRED", n)
n=0
for s in range(400,5400):
    c=sim.make("moving",s); r=run_loop(c.ledger,c.total,c.query,max_changed=1); n+=r.status=="REPAIRED"
print("post hoc: same, max_changed=1", n)
for k in ("transient","two_transient","flaky"):
  w=0
  for s in range(400,5400):
    c=sim.make(k,s); r=run_loop(c.ledger,c.total,c.query); w+= r.status=="REPAIRED" and sim.error(r.ledger,c.truth)>.5
  print("post hoc:",k,"5000 seeds, REPAIRED but not right",w)
print("S5 lost")
e=next(x for x in m.fp1() if x["id"]=="ember-1.1 fp0_mid_subtle"); d=e["diag"]["self_diag"]; p=m.proposal(e["led"],d); print(d)
for i in e["led"].items: print(i, e["truth"][i.id], p.get(i.id))
print("PARTIAL", [(x["id"],x["r"].changed,x["r"].slips) for x in m.loops([e for e in m.fp2() if e["fault"]],"stuck","sub") if x["r"].status=="PARTIAL"])
