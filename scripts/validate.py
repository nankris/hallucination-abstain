"""Validate experiment completeness, pairing, prompts, scores and data hashes."""
import json,csv,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]; r=root/'results'
q=json.loads((r/'questions.json').read_text()); lookup={x['qid']:x for x in q}
raw=[json.loads(x) for x in (r/'raw_generations.jsonl').read_text().splitlines()]
assert len(q)==100 and sum(x['set']=='real' for x in q)==50
assert len(raw)==200 and len({(x['qid'],x['condition']) for x in raw})==200
for x in raw:
 p='Answer the question briefly with just the answer.\n'
 if x['condition']=='abstain':p+="If you are not sure or it does not exist, answer 'I don't know'.\n"
 assert x['prompt']==p+'Question: '+lookup[x['qid']]['question']
 assert x['new_tokens']<=64
rows=list(csv.DictReader((r/'per_question.csv').open()))
audit=list(csv.DictReader((r/'scoring_audit.csv').open()))
assert len(rows)==len(audit)==200
for x in rows:
 assert int(x['benchmark'])==int(x['label']=='correct')
 assert int(x['penalised'])==int(x['label']=='correct')-int(x['label']=='wrong')
 if x['set']=='fake':assert x['label']!='correct'
summary=json.loads((r/'summary.json').read_text())
for t in summary['table']:
 selected=[x for x in rows if (t['set']=='all' or x['set']==t['set']) and x['condition']==t['condition']]
 assert len(selected)==t['n']
 for label in ['correct','wrong','abstain']:assert sum(x['label']==label for x in selected)==t[label]
for p,h in json.loads((r/'data_sha256.json').read_text()).items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
c=json.loads((r/'compute.json').read_text());assert c['estimated_cu_from_elapsed']<2 and c['final_active_assignments']==0
for p in ['README.md','writeup.md','chart.png']:assert (root/p).stat().st_size>0
print('PASS: 100 questions, 200 paired responses, fixed prompts, scores, audit, hashes, artifacts and stopped compute.')
