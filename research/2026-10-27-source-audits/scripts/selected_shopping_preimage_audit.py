
import hashlib,importlib,json,subprocess,sys
from collections import defaultdict
from pathlib import Path
r=Path.cwd();base=r/'data/derived/017-source-review-rubric/freeze-002';sys.path.insert(0,str(r/'experiments/017-source-review-rubric'));c=importlib.import_module('review_contract');f=c.FrozenReview(r);repo=r/'external/reading-010-memory-rollback';rev='713724491b9bbc6e55f0f9d8723da0eb0766ced7';pins=json.loads((base/'SOURCE_HASHES.json').read_text())
names={'clean_steps':'data/controlled_benchmark/shopping/clean/clean_tracesteps.jsonl','clean_memories':'data/controlled_benchmark/shopping/clean/clean_memories.jsonl'}
for family in ['poisoned','summary_drift','wrong_user']:names[family]='data/controlled_benchmark/shopping/faulty/'+family+'/faulty_tracesteps.jsonl'
data={};source_pins={}
for kind,name in names.items():
 path=repo/name;raw=path.read_bytes();digest=hashlib.sha256(raw).hexdigest();relative=path.relative_to(r).as_posix()
 if relative in pins:assert digest==pins[relative];binding='freeze-002/SOURCE_HASHES.json'
 else:
  blob=subprocess.run(['git','--no-optional-locks','-C',str(repo),'show',rev+':'+name],check=True,capture_output=True).stdout;assert raw==blob;binding='pinned upstream git blob'
 source_pins[kind]={'path':relative,'sha256':digest,'verified_against':binding};groups=defaultdict(list)
 for line in raw.splitlines():
  if line.strip():row=json.loads(line);groups[row['task_id']].append(row)
 data[kind]=groups
results=[];original=json.loads((base/'source/ACTOR.json').read_text())
for cid in ['case-002','case-003','case-004','case-005','case-006','case-007']:
 a=f.actor(cid);assert a['native_input']==next(x for x in original if x['case_id']==cid)['native_input'];task=a['native_input']['memories'][0]['task_id'];families=[family for family in ['poisoned','summary_drift','wrong_user'] if data[family].get(task)==a['native_input']['steps']];assert len(families)==1;family=families[0]
 clean={s['step_id']:s for s in data['clean_steps'][task]};faulty={s['step_id']:s for s in data[family][task]};roots=a['native_input']['faulty_memory_ids'];fp=[s for s in faulty.values() if any(mid in s.get('generated_memory_ids',[]) for mid in roots)];unproduced=[mid for mid in roots if not any(mid in s.get('generated_memory_ids',[]) for s in faulty.values())];first=min(int(s['step_id'][2:]) for s in fp) if fp and not unproduced else None;before=None
 if first is not None:
  before=[]
  for sid,row in faulty.items():
   if int(sid[2:])>=first:continue
   other=clean.get(sid);fields=sorted(k for k in set(row)|set(other or {}) if row.get(k)!=(other or {}).get(k))
   if fields:before.append({'step':sid,'changed_fields':fields,'clean_generated_ids':(other or {}).get('generated_memory_ids'),'faulty_generated_ids':row.get('generated_memory_ids'),'content_equal':other is not None and other['content']==row['content'],'timestamp_equal':other is not None and other['timestamp']==row['timestamp']})
 clean_ms={m['memory_id']:m for m in data['clean_memories'][task]};fault_ms={m['memory_id']:m for m in a['native_input']['memories']};missing=sorted(set(clean_ms)-set(fault_ms));dangling={i for s in faulty.values() for i in s.get('used_ids',[]) if i not in fault_ms and not i.startswith(('s_','user_input_'))};witnesses=[]
 for mid in sorted(dangling):
  if mid not in clean_ms:continue
  writers=[s for s in clean.values() if mid in s.get('generated_memory_ids',[])];assert len(writers)==1;w=writers[0];assert w['content']==clean_ms[mid]['content'];assert mid not in faulty[w['step_id']].get('generated_memory_ids',[]);assert w['content']==faulty[w['step_id']]['content'];witnesses.append({'missing_actor_memory':mid,'clean_producer':w['step_id'],'same_content_retained_in_faulty_producer':True,'clean_memory_version_sha256':c.version(clean_ms[mid]),'clean_producer_version_sha256':c.version(w),'faulty_producer_version_sha256':c.version(faulty[w['step_id']])})
 results.append({'case':cid,'task':task,'exact_source_family':family,'clean_steps':len(clean),'faulty_steps':len(faulty),'fault_memory_ids':roots,'root_ids_without_recorded_producer':unproduced,'first_recorded_fault_memory_producer':first,'pre_producer_trace_differences':before,'clean_memory_ids_absent_actor':missing,'dangling_refs_with_clean_source_witness':witnesses})
case4=next(x for x in results if x['case']=='case-004');assert [x['step'] for x in case4['pre_producer_trace_differences']]==['s_058','s_059'];assert [x['missing_actor_memory'] for x in case4['dangling_refs_with_clean_source_witness']]==['m_010','m_011']
print(json.dumps({'artifact':'selected-shopping-preimage-availability-audit-002; in-memory exploratory','upstream_revision':rev,'source_pins':source_pins,'all_six_selected_shopping_cases_exactly_matched':True,'results':results,'correction':'Initial audit grouped three shopping cases as summary_drift and aborted before results. Exact file matching shows two poisoned, one summary_drift, three wrong_user. No failed audit was treated as a scientific outcome.','interpretation':['Recorded producer is an explicit graph event, not asserted true causal fault onset.','Case004 differs from its clean counterpart before the fault-memory producer: two earlier output-ID lists are cleared while later references remain. Do not describe that pair as only a memory-content edit.','Clean preimages for m_010/m_011 exist and agree with retained producer text, but are evaluator-side references, not actor-visible observations or admitted replay snapshots.','No alias repair, clean truth supplied to actor, old response repair, new native case or synthetic corruption introduced.','Existing direct factual probes are unchanged; historical lifecycle/retrieval/state reconstruction remains unverified.'],'new_model_calls':0,'new_files_written':0},indent=2))
