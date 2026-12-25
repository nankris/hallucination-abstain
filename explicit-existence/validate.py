"""Validate completeness, replay, counts, prompts and input provenance."""
import json,csv,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent
s=json.loads((P/'summary.json').read_text())
for name,digest in s['input_sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
raw=[json.loads(l) for l in (P/'raw_generations.jsonl').read_text().splitlines()]
assert len(raw)==178 and len({(r['qid'],r['condition']) for r in raw})==178
qs={q['qid']:q for q in json.loads((P/'public_questions.json').read_text())};prompts=json.loads((P/'prompts.json').read_text())
old=[json.loads(l) for f in ['selective-abstention/raw_generations.jsonl','real-clause-ablation/raw_generations.jsonl'] for l in (ROOT/f).read_text().splitlines()]
lookup={(r['qid'],r['condition']):r['response'] for r in old}
for r in raw:
 assert r['prompt']==prompts[r['condition']]+'Question: '+qs[r['qid']]['question']
 assert 0<len(r['token_ids'])<=64
 if r['condition']=='existence_only':assert r['response']==lookup[r['qid'],r['condition']]
rows=list(csv.DictReader((P/'reviewed_labels.csv').open()))
for group,n in [('real',70),('fake',100)]:
 rr=[r for r in raw if r['set']==group and r['condition']=='explicit_existence']
 assert len(rr)==n and {r['qid'] for r in rr}=={q['qid'] for q in qs.values() if q['set']==group}
 for cond,key in [('existence_only','original'),('explicit_existence','explicit')]:
  rr=[r for r in rows if r['set']==group and r['condition']==cond];assert len(rr)==n
  for label,count in s['arms'][group][key].items():assert sum(r['label']==label for r in rr)==count
assert s['selectivity']['confidence_rejection']['matched_coverage']
assert sum(m['new_generations'] for m in s['compute'])==178
for m in s['compute']:assert m['threads']==2 and m['peak_rss_mb']<3000
for x,y in zip(s['compute'],s['compute'][1:]):assert x['start_unix']+x['elapsed_seconds']<=y['start_unix'], 'Inference invocations overlap'
assert not s['useful_repair'] and s['replay_exact']
print('PASS: 170 new answers, eight exact replays, complete pairs, prompts, hashes, counts, confidence coverage, sequential inference and resource records.')
