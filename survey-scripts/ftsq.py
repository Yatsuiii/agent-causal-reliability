import sqlite3,json,sys
cov=set()
for l in open('/home/Yatsuiii/.plans/research-preservation/2026-11-06-literature-survey-001/COVERAGE.jsonl'):
    try: cov.add(json.loads(l).get('id','').replace('arXiv:',''))
    except: pass
q,minid,n,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
c=sqlite3.connect('file:papers_fts.sqlite?mode=ro',uri=True,timeout=60)
rows=c.execute("select title,id,abstract from docs where docs match ? order by rank limit 400",(q,)).fetchall()
rows=[r for r in rows if r[1] not in cov and r[1][:4]>=minid]
print(len(rows),'unseen')
for t,i,a in rows[:n]: print(i,'|',t[:110]); print('   ',a[:w].replace('\n',' ')); print()
