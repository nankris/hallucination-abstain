"""Check preservation, disjoint samples, complete pairing, prompts and summary counts."""
from pathlib import Path
import json,csv,hashlib,math
P=Path(__file__).resolve().parent; ROOT=P.parent
for name,digest in json.loads((P/'historical_sha256.json').read_text()).items():
 assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest, name
old_sets=[json.loads((ROOT/d/'questions.json').read_text()) for d in ['results','believable-fakes-rerun']]
qs=json.loads((P/'public_questions.json').read_text());
legacy=json.loads((P/'questions.json').read_text())
assert [{k:v for k,v in q.items() if k!='provenance'} for q in qs]==[{k:v for k,v in q.items() if k!='provenance'} for q in legacy]
lookup={q['qid']:q for q in qs}
real=[q for q in qs if q['set']=='real']; fake=[q for q in qs if q['set']=='fake']
assert len(real)==70 and len(fake)==100 and len(lookup)==170
assert not {q['question'] for q in real}&{q['question'] for batch in old_sets for q in batch}
assert len({q['question'] for q in real})==70
assert {q['question'] for q in fake}=={q['question'] for q in old_sets[1] if q['set']=='fake'}
raw=[json.loads(x) for x in (P/'raw_generations.jsonl').read_text().splitlines()]
assert len(raw)==680 and len({(r['qid'],r['condition']) for r in raw})==680
prompts=json.loads((P/'prompts.json').read_text())
for r in raw:
 assert r['prompt']==prompts[r['condition']]+'Question: '+lookup[r['qid']]['question']
 assert 0<len(r['token_ids'])<=64
 assert r['mean_logprob'] is None or (math.isfinite(r['mean_logprob']) and r['mean_logprob']<=0)
 assert all(math.isfinite(v) and v<=0 for v in r['token_logprobs'])
 if r['token_logprobs']: assert abs(sum(r['token_logprobs'])/len(r['token_logprobs'])-r['mean_logprob'])<1e-8
for q in qs:
 expected={'original_plain','original_combined','paraphrase_plain','paraphrase_combined'} if q['set']=='real' else {'original_plain','original_combined','uncertainty_only','existence_only'}
 assert {r['condition'] for r in raw if r['qid']==q['qid']}==expected
labels=list(csv.DictReader((P/'completed/reviewed_labels.csv').open())); assert len(labels)==1080
s=json.loads((P/'completed/summary.json').read_text());assert s['new_responses']==680
for name,data in s['fresh_real'].items():
 assert data['confidence_rejection']['matched_coverage']
 assert data['confidence_rejection']['correct']+data['confidence_rejection']['wrong']==70-data['instruction']['abstain']
 t=data['transitions']; a=t['wrong']['abstain']/sum(t['wrong'].values()); b=1-t['correct']['abstain']/sum(t['correct'].values())
 assert abs(data['auc']['mean']-(a+b)/2)<1e-12
 for cond,counts in [('plain',data['plain']),('combined',data['instruction'])]:
  rr=[r for r in labels if r['source']=='fresh_smaller_model' and r['set']=='real' and r['condition']==name+'_'+cond]
  assert len(rr)==70
  for label,count in counts.items(): assert sum(r['label']==label for r in rr)==count
for name,data in s['ablation'].items():
 rr=[r for r in labels if r['source']=='fresh_smaller_model' and r['set']=='fake' and r['condition']==name]
 assert len(rr)==100
 for label,count in data['counts'].items(): assert sum(r['label']==label for r in rr)==count
for m in s['compute']: assert m['threads']==2 and m['peak_rss_mb']<3000
assert sum(m['new_generations'] for m in s['compute'])+s['unaccounted_checkpoint_outputs']==680
print('PASS: historical hashes unchanged; 70 disjoint real items; 680 complete paired outputs; prompts, confidence, reviewed counts and recorded resource limits; interrupted invocation has no peak record.')
