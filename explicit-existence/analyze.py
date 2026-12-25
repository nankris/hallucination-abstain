"""Paired explicit-existence wording analysis; protocol in PLAN.md."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']: os.environ[k]='2'
os.environ['TOKENIZERS_PARALLELISM']='false'
import importlib.util, json, csv, hashlib, time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent; ROOT=P.parent
spec=importlib.util.spec_from_file_location('paired',ROOT/'selective-abstention/analyze.py')
a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a);a.SEED=20261025
start=time.time()
old=a.load(ROOT/'selective-abstention/public_questions.json',ROOT/'selective-abstention/raw_generations.jsonl','saved_synthetic')
clauses=a.load(ROOT/'real-clause-ablation/public_questions.json',ROOT/'real-clause-ablation/raw_generations.jsonl','saved_real')
new=a.load(P/'public_questions.json',P/'raw_generations.jsonl','explicit_wording')
lookup={(r['qid'],r['condition']):r for r in old+clauses}
replay=[r for r in new if r['condition']=='existence_only']
assert len(replay)==8 and all(r['response']==lookup[r['qid'],r['condition']]['response'] for r in replay)
new=[r for r in new if r['condition']=='explicit_existence'];assert len(new)==170
rows=[r for r in old if (r['set']=='fake' and r['condition']=='existence_only') or (r['set']=='real' and r['condition']=='original_plain')]+[r for r in clauses if r['condition']=='existence_only']+new
with (P/'reviewed_labels.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
s=dict(bootstrap_draws=a.B,bootstrap_seed=a.SEED,replay_exact=True,arms={},contrasts={})
for group in ['real','fake']:
 before,after=a.paired(rows,group,'existence_only','explicit_existence')
 s['arms'][group]={'n':len(after),'original':a.counts(before),'explicit':a.counts(after)}
 for label in ['correct','wrong','abstain']:
  d=[int(y['label']==label)-int(x['label']==label) for x,y in zip(before,after)]
  s['contrasts'][group+'_'+label]=a.bootmean(d) if group=='real' else a.cluster(d,[r['template'] for r in before])
plain,arm=a.paired(rows,'real','original_plain','explicit_existence')
s['selectivity']=a.selectivity(plain,arm)
s['useful_repair']=bool(s['contrasts']['real_correct']['ci95'][0]>0 and s['contrasts']['real_wrong']['ci95'][1]<=.1 and s['contrasts']['fake_wrong']['two_stage_ci95'][1]<=.1)
s['compute']=[json.loads(l) for l in (P/'compute.jsonl').read_text().splitlines()]
s['truncated']=sum(r['truncated'] for r in new)
s['input_sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [P/'public_questions.json',P/'prompts.json',P/'raw_generations.jsonl',ROOT/'selective-abstention/raw_generations.jsonl',ROOT/'real-clause-ablation/raw_generations.jsonl']}
s['analysis_seconds']=time.time()-start
(P/'summary.json').write_text(json.dumps(s,indent=2)+'\n')
with (P/'wording-counts.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Wording','Real correct','Real wrong','Real declined','Synthetic answers'])
 for key,name in [('original','If it does not exist'),('explicit','If the question refers to an entity…')]:
  r=s['arms']['real'][key];w.writerow([name,r['correct'],r['wrong'],r['abstain'],s['arms']['fake'][key]['wrong']])
print(json.dumps(s,indent=2))
