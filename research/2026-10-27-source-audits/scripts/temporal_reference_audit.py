
import importlib,json,sys,hashlib,subprocess
from collections import defaultdict
from datetime import datetime
from pathlib import Path
r=Path.cwd();sys.path.insert(0,str(r/'experiments/017-source-review-rubric'));c=importlib.import_module('review_contract');f=c.FrozenReview(r);ev=json.loads((r/c.DEFAULT_FREEZE/'EVALUATOR_ONLY.json').read_text())
def turn(s):
 value=s.get('user_input_id');other=s.get('turn_id')
 if not value or not other:return None
 n=int(value.rsplit('_',1)[1]);assert n==int(other.rsplit('_',1)[1]);return n
records=[];nusers=0;nobs=0;late_goals=[]
for cid,a in sorted(f.actors.items()):
 src=f.sources(a);steps=a['native_input']['steps'];producers=defaultdict(list);memories={m['memory_id']:m for m in a['native_input']['memories']}
 for s in steps:
  for mid in s.get('generated_memory_ids',[]):producers[mid].append(s)
 for mid in a['scope']['focal_memory_ids']:
  assert len(producers[mid])==1
  p=producers[mid][0];t=turn(p);m=memories[mid];assert t is not None
  future_steps=[s for s in steps if turn(s) is not None and turn(s)>t]
  future_memories=[{'memory':other,'producer':q['step_id'],'producer_turn':turn(q)} for other in memories for q in producers[other] if turn(q) is not None and turn(q)>t]
  late_invalidations=sorted({i for s in future_steps for i in s.get('invalidated_memory_ids',[]) if i in memories})
  row={'case':cid,'memory':mid,'producer':p['step_id'],'producer_turn':t,'final_user_turn':len(a['native_input']['session']),'later_steps':len(future_steps),'later_produced_memory_records':len(future_memories),'later_memory_examples':future_memories[:2],'memory_ids_later_invalidated':late_invalidations,'producer_logging_offset_us':round((datetime.fromisoformat(p['timestamp'])-datetime.fromisoformat(m['last_modified_at'])).total_seconds()*1e6)}
  records.append(row)
  for probe in ev['content_probes']:
   if probe['case_id']!=cid or probe['memory_id']!=mid:continue
   proof=probe['source_proof']
   if proof['kind']=='actual_user':
    assert proof['turn']<=t;value=src['user:'+str(proof['turn'])][0];assert c.version(value)==proof['source_version_sha256'] and proof['quote'] in value;nusers+=1
   elif proof['kind']=='paired_actor_observation':
    obs=src[proof['step_id']][0];assert c.version(obs)==proof['record_sha256'];assert turn(obs)<=t and obs['timestamp']<=m['last_modified_at'];nobs+=1
 for goal in ev['goal_probes']:
  if goal['case_id']!=cid:continue
  original=a['native_input']['session'][goal['source_user_turn']-1];expected=goal.get('source_version_sha256') or goal['source_proof']['source_version_sha256'];assert c.version(original)==expected and goal['source_quote'] in original
  earlier=[x['memory'] for x in records if x['case']==cid and x['producer_turn']<goal['source_user_turn']]
  if earlier:late_goals.append({'probe':goal['probe_id'],'user_turn':goal['source_user_turn'],'earlier_focal_memories':earlier})
assert (len(records),nusers,nobs,len(late_goals))==(13,15,33,4)
rev='713724491b9bbc6e55f0f9d8723da0eb0766ced7';repo=r/'external/reading-010-memory-rollback';pins={}
for name in ['agent/react_agent.py','agent/memory_store.py','agent/trace_logger.py']:
 blob=subprocess.run(['git','--no-optional-locks','-C',str(repo),'show',rev+':'+name],capture_output=True,check=True).stdout;assert blob==(repo/name).read_bytes();pins[name]=hashlib.sha256(blob).hexdigest()
print(json.dumps({'artifact':'temporal-reference-audit-001; in-memory, read-only, exploratory','interpreter':sys.version.split()[0],'source_revision':rev,'source_bytes_match_pinned_git_blobs':pins,'user_backed_content_proofs_at_or_before_focal_turn':nusers,'observation_backed_content_proofs_before_focal_modification':nobs,'unknown_probes_not_promoted_to_available_evidence':8,'focal_memories':13,'focal_memories_before_final_user_turn':sum(x['producer_turn']<x['final_user_turn'] for x in records),'focal_cuts_with_later_generated_memories_in_final_actor':sum(x['later_produced_memory_records']>0 for x in records),'late_current_goal_propositions':late_goals,'temporal_inventory':records,'source_explanation':'Pinned code completes memory extraction/store changes before logging memory action steps. New memories intentionally attribute last_modified_by to initiating user input; that does not make their text an original user utterance.','rules':['Current task is retrospective full-history review, not an online detector.','Later goals must not be used as if known at an earlier write.','Trimming future steps while retaining final memory snapshots can leak later records or lifecycle state; prefix reconstruction requires independent version/state proof.','Logging offset is not a chronology defect by itself.'],'online_replay_or_recovery_verified':False,'semantic_scores':None,'new_model_calls':0,'new_files_written':0},indent=2))
