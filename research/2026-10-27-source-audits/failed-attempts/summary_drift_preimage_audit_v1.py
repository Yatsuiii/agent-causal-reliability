
import hashlib,importlib,json,subprocess,sys
from pathlib import Path
r=Path.cwd();base=r/'data/derived/017-source-review-rubric/freeze-002';sys.path.insert(0,str(r/'experiments/017-source-review-rubric'));c=importlib.import_module('review_contract');f=c.FrozenReview(r);repo=r/'external/reading-010-memory-rollback';rev='713724491b9bbc6e55f0f9d8723da0eb0766ced7';pins=json.loads((base/'SOURCE_HASHES.json').read_text())
names={'clean_steps':'data/controlled_benchmark/shopping/clean/clean_tracesteps.jsonl','faulty_steps':'data/controlled_benchmark/shopping/faulty/summary_drift/faulty_tracesteps.jsonl','clean_memories':'data/controlled_benchmark/shopping/clean/clean_memories.jsonl'}
data={};source_pins={}
for kind,name in names.items():
 path=repo/name;raw=path.read_bytes();digest=hashlib.sha256(raw).hexdigest();relative=path.relative_to(r).as_posix()
 if relative in pins:assert digest==pins[relative];binding='freeze-002/SOURCE_HASHES.json'
 else:
  blob=subprocess.run(['git','--no-optional-locks','-C',str(repo),'show',rev+':'+name],check=True,capture_output=True).stdout;assert raw==blob;binding='pinned upstream git blob'
 source_pins[kind]={'path':relative,'sha256':digest,'verified_against':binding}
 data[kind]=[json.loads(line) for line in raw.splitlines() if line.strip()]
results=[]
original=json.loads((base/'source/ACTOR.json').read_text())
for cid in ['case-002','case-003','case-004']:
 a=f.actor(cid);assert a['native_input']==next(x for x in original if x['case_id']==cid)['native_input'];task=a['native_input']['memories'][0]['task_id'];clean={s['step_id']:s for s in data['clean_steps'] if s['task_id']==task};faulty={s['step_id']:s for s in data['faulty_steps'] if s['task_id']==task};assert list(faulty.values())==a['native_input']['steps'];roots=a['native_input']['faulty_memory_ids'];fault_producers=[s for s in faulty.values() if any(mid in s.get('generated_memory_ids',[]) for mid in roots)];assert fault_producers
 first=min(int(s['step_id'][2:]) for s in fault_producers);before=[]
 for sid,row in faulty.items():
  if int(sid[2:])>=first:continue
  other=clean.get(sid);fields=sorted(k for k in set(row)|set(other or {}) if row.get(k)!=(other or {}).get(k))
  if fields:before.append({'step':sid,'changed_fields':fields,'clean_generated_ids':(other or {}).get('generated_memory_ids'),'faulty_generated_ids':row.get('generated_memory_ids'),'content_equal':other is not None and other['content']==row['content'],'timestamp_equal':other is not None and other['timestamp']==row['timestamp']})
 clean_ms={m['memory_id']:m for m in data['clean_memories'] if m['task_id']==task};fault_ms={m['memory_id']:m for m in a['native_input']['memories']};missing=sorted(set(clean_ms)-set(fault_ms));present_refs={i for s in faulty.values() for i in s.get('used_ids',[]) if i not in fault_ms and not i.startswith(('s_','user_input_'))};witnesses=[]
 for mid in sorted(present_refs):
  if mid not in clean_ms:continue
  writers=[s for s in clean.values() if mid in s.get('generated_memory_ids',[])];assert len(writers)==1;w=writers[0];assert w['content']==clean_ms[mid]['content'];assert mid not in faulty[w['step_id']].get('generated_memory_ids',[]);assert w['content']==faulty[w['step_id']]['content'];witnesses.append({'missing_actor_memory':mid,'clean_producer':w['step_id'],'same_producer_content_retained_in_faulty_trace':True,'clean_memory_version_sha256':c.version(clean_ms[mid]),'clean_producer_version_sha256':c.version(w),'faulty_producer_version_sha256':c.version(faulty[w['step_id']])})
 results.append({'case':cid,'task':task,'clean_steps':len(clean),'faulty_steps':len(faulty),'fault_memory_ids':roots,'first_step_generating_fault_memory':first,'pre_fault_producer_trace_differences':before,'clean_memory_ids_absent_actor':missing,'dangling_actor_memory_refs_with_clean_source_witness':witnesses})
assert len(results)==3
case4=next(x for x in results if x['case']=='case-004');assert [x['step'] for x in case4['pre_fault_producer_trace_differences']]==['s_058','s_059'];assert [x['missing_actor_memory'] for x in case4['dangling_actor_memory_refs_with_clean_source_witness']]==['m_010','m_011']
print(json.dumps({'artifact':'summary-drift-preimage-availability-audit-001; in-memory source audit','upstream_revision':rev,'source_pins':source_pins,'all_three_selected_summary_drift_cases_checked':True,'results':results,'interpretation':['Compare before the recorded fault-memory producer, not an inferred true causal onset.','Case004 contains pre-producer provenance edits as well as faulty-summary content changes. This pair cannot be described as only a single memory-content change.','Clean versions are reference-side availability witnesses only; not supplied to the policy and not a new native replay source.','Retained native tool observations still support existing factual probes; earlier-version state/retrieval/replay remains unverified.','No alias repair, old output repair, hidden-truth correction or synthetic extra case introduced.'],'new_model_calls':0,'new_files_written':0},indent=2))
