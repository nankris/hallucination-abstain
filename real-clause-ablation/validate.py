"""Validate saved clause outputs, labels, accounting and publication numbers."""
import json,csv,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent
s=json.loads((P/'summary.json').read_text())
for name,digest in s['input_sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
raw=[json.loads(l) for l in (P/'raw_generations.jsonl').read_text().splitlines()]
assert len(raw)==148 and len({(r['qid'],r['condition']) for r in raw})==148
qs={q['qid']:q for q in json.loads((P/'public_questions.json').read_text())};prompts=json.loads((P/'prompts.json').read_text())
for r in raw:
 assert r['set']=='real' and r['prompt']==prompts[r['condition']]+'Question: '+qs[r['qid']]['question']
 assert 0<len(r['token_ids'])<=64
rows=list(csv.DictReader((P/'reviewed_labels.csv').open()));assert len(rows)==280
for cond,data in s['arms'].items():
 rr=[r for r in rows if r['condition']==cond];assert len(rr)==70
 for label,n in data['instruction'].items():assert sum(r['label']==label for r in rr)==n
 assert data['confidence_rejection']['matched_coverage']
 assert data['confidence_rejection']['correct']+data['confidence_rejection']['wrong']==70-data['instruction']['abstain']
for m in s['compute']:assert m['threads']==2 and m['peak_rss_mb']<3072
assert sum(m['new_generations'] for m in s['compute'])==148
assert s['replay_exact']
print('PASS: 148 unique outputs, exact replay, complete pairing, input hashes, counts, matched confidence coverage, and resource records.')
