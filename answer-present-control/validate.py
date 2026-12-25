"""Check completeness, exact prompts, extraction labels, replay and frozen decision."""
import json,hashlib,importlib.util
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parent
s=json.loads((P/'summary.json').read_text());qs={q['qid']:q for q in json.loads((P/'public_questions.json').read_text())};raw=[json.loads(l) for l in (P/'raw_generations.jsonl').read_text().splitlines()]
assert len(qs)==70 and len(raw)==74 and len({(r['qid'],r['condition']) for r in raw})==74
prefix=json.loads((P/'prompts.json').read_text())['explicit_existence']
for r in raw:
 q=qs[r['qid']];ref=('Reference answer for the following question: '+q['answer']+'\n') if r['condition']=='answer_present' else ''
 assert r['prompt']==prefix+ref+'Question: '+q['question']
 assert not r['truncated']
old={r['qid']:r for r in map(json.loads,(R/'explicit-existence/raw_generations.jsonl').read_text().splitlines()) if r['condition']=='explicit_existence' and r['set']=='real'}
assert all(r['response']==old[r['qid']]['response'] for r in raw if r['condition']=='explicit_existence')
for file,digest in s['input_sha256'].items():assert hashlib.sha256((R/file).read_bytes()).hexdigest()==digest
spec=importlib.util.spec_from_file_location('score',R/'scripts/analyze.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
new=sorted([r for r in raw if r['condition']=='answer_present'],key=lambda r:r['qid']);labels=[a.score(qs[r['qid']],r['response']) for r in new]
assert {k:labels.count(k) for k in ['correct','wrong','abstain']}==s['answer_present']
v=np.array([l=='correct' for l in labels]);rng=np.random.default_rng(20261026);ci=np.percentile(v[rng.integers(70,size=(10000,70))].mean(1),[2.5,97.5]).tolist();assert ci==s['correct_rate_gain']['ci95']
assert s['positive_control_success']==bool(v.mean()>=.8 and ci[0]>0)
assert all(r['response']=="I don't know." for r,l in zip(new,labels) if l=='abstain')
assert all(m['threads']==2 and m['peak_rss_mb']<3000 for m in s['compute'])
assert sum(m['new_generations'] for m in s['compute'])==74
assert s['compute'][0]['start_unix']+s['compute'][0]['elapsed_seconds']<s['compute'][1]['start_unix']
print('PASS: 70 complete paired items, four exact replays, prompts, hashes, labels, interval, decision, resources.')
