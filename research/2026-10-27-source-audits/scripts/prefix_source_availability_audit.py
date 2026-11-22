
import importlib,json,sys
from collections import Counter,defaultdict
from pathlib import Path
r=Path.cwd();sys.path.insert(0,str(r/'experiments/017-source-review-rubric'));c=importlib.import_module('review_contract');f=c.FrozenReview(r);out=[];cutrows=[]
for cid,a in sorted(f.actors.items()):
 steps=a['native_input']['steps'];ids=[s['step_id'] for s in steps];assert len(ids)==len(set(ids));assert [int(s[2:]) for s in ids]==sorted(int(s[2:]) for s in ids);pos={sid:i for i,sid in enumerate(ids)};mem={m['memory_id']:m for m in a['native_input']['memories']};producers=defaultdict(list)
 for s in steps:
  for mid in s.get('generated_memory_ids',[]):producers[mid].append(s)
 produced=set(producers);missing=sorted(produced-set(mem));multiple={mid:[s['step_id'] for s in ps] for mid,ps in producers.items() if len(ps)!=1};mismatch=[{'memory':mid,'producer':ps[0]['step_id']} for mid,ps in producers.items() if mid in mem and len(ps)==1 and mem[mid]['content']!=ps[0]['content']];unknown_refs=[]; invalid_missing=[]
 for s in steps:
  for ref in s.get('used_ids',[]):
   if ref in mem or ref in pos:continue
   if ref.startswith('user_input_') and 1<=int(ref.rsplit('_',1)[1])<=len(a['native_input']['session']):continue
   unknown_refs.append({'step':s['step_id'],'reference':ref})
  for ref in s.get('invalidated_memory_ids',[]):
   if ref not in mem:invalid_missing.append({'step':s['step_id'],'memory':ref})
 roots=sorted(set(mem)-produced)
 out.append({'case':cid,'steps':len(steps),'memory_records':len(mem),'produced_memory_ids':len(produced),'roots_without_in_packet_producer':roots,'produced_ids_missing_snapshot_record':missing,'multiple_producers':multiple,'producer_content_mismatches':mismatch,'unresolved_used_ids':unknown_refs,'invalidated_ids_missing_snapshot_record':invalid_missing})
 for mid in a['scope']['focal_memory_ids']:
  assert len(producers[mid])==1
  p=producers[mid][0];i=pos[p['step_id']];future=[s for s in steps if pos[s['step_id']]>i];future_mems=[{'memory':m,'producer':s['step_id'],'turn':s['user_input_id']} for s in future for m in s.get('generated_memory_ids',[]) if m in mem];same_turn=[x for x in future_mems if x['turn']==p['user_input_id']];life=[{'step':s['step_id'],'memory':m,'final_status':mem[m]['status']} for s in future for m in s.get('invalidated_memory_ids',[]) if m in mem]
  cutrows.append({'case':cid,'memory':mid,'after_step':p['step_id'],'later_generated_memory_records':len(future_mems),'later_same_turn_generated_memory_records':len(same_turn),'later_lifecycle_events':life,'same_turn_examples':same_turn[:2]})
print(json.dumps({'artifact':'prefix-source-availability-audit-001; in-memory exploratory','cases':12,'memory_records':sum(x['memory_records'] for x in out),'generated_ids':sum(x['produced_memory_ids'] for x in out),'produced_ids_missing_snapshot_record':sum(len(x['produced_ids_missing_snapshot_record']) for x in out),'nonunique_producer_ids':sum(len(x['multiple_producers']) for x in out),'producer_content_mismatches':sum(len(x['producer_content_mismatches']) for x in out),'unresolved_dependency_references':sum(len(x['unresolved_used_ids']) for x in out),'invalidated_ids_missing_snapshot_record':sum(len(x['invalidated_ids_missing_snapshot_record']) for x in out),'focal_cuts_with_later_generated_records':sum(x['later_generated_memory_records']>0 for x in cutrows),'focal_cuts_with_later_same_turn_generated_records':sum(x['later_same_turn_generated_memory_records']>0 for x in cutrows),'inventory':out,'exact_step_cut_inventory':cutrows,'interpretation':'Availability audit only. Declared producer/content consistency does not certify initial snapshots, historical lifecycle state, embeddings/retrieval history, safe replay or recovery. Missing references are not inferred or repaired.','model_calls':0,'files_written':0},indent=2))
