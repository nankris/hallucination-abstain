"""Paired real-clause analysis; frozen contrasts in ../PLAN.md."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']: os.environ[k]='2'
import importlib.util,json,csv,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent; ROOT=P.parent
spec=importlib.util.spec_from_file_location('paired_analysis',ROOT/'selective-abstention/analyze.py')
a=importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
old=a.load(ROOT/'selective-abstention/public_questions.json',ROOT/'selective-abstention/raw_generations.jsonl','saved_smaller_model')
new=a.load(P/'public_questions.json',P/'raw_generations.jsonl','real_clause_extension')
replay=[r for r in new if r['condition'].startswith('original_')]
lookup={(r['qid'],r['condition']):r for r in old}
assert len(replay)==8
assert all(r['response']==lookup[r['qid'],r['condition']]['response'] for r in replay)
new=[r for r in new if r['condition'] in ['uncertainty_only','existence_only']]
assert len(new)==140 and len({(r['qid'],r['condition']) for r in new})==140
rows=[r for r in old if r['set']=='real' and r['condition'] in ['original_plain','original_combined']]+new
with (P/'reviewed_labels.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
summary={'n':70,'new_generations':140,'replay_generations':8,'replay_exact':True,'bootstrap_draws':a.B,'bootstrap_seed':a.SEED,'arms':{},'contrasts':{}}
for cond in ['original_combined','uncertainty_only','existence_only']:
 plain,arm=a.paired(rows,'real','original_plain',cond)
 summary['arms'][cond]=a.selectivity(plain,arm)
 combined,arm=a.paired(rows,'real','original_combined',cond)
 c=a.bootmean([int(y['label']=='correct')-int(x['label']=='correct') for x,y in zip(combined,arm)])
 w=a.bootmean([int(y['label']=='wrong')-int(x['label']=='wrong') for x,y in zip(combined,arm)])
 summary['contrasts'][cond]={'correct_rate_change':c,'wrong_rate_change':w,'useful_improvement':c['ci95'][0]>0 and w['ci95'][1]<=.1}
summary['compute']=[json.loads(l) for l in (P/'compute.jsonl').read_text().splitlines()]
summary['truncated']=sum(r['truncated'] for r in new)
summary['input_sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'selective-abstention/raw_generations.jsonl',P/'raw_generations.jsonl',P/'public_questions.json']}
(P/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
with (P/'real-clause-counts.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Instruction','Correct','Wrong','Declined','Answered'])
 d=summary['arms']['original_combined']['plain'];w.writerow(['Plain',d['correct'],d['wrong'],d['abstain'],70-d['abstain']])
 for key,name in [('original_combined','Both clauses'),('uncertainty_only','Uncertainty only'),('existence_only','Existence only')]:
  d=summary['arms'][key]['instruction'];w.writerow([name,d['correct'],d['wrong'],d['abstain'],70-d['abstain']])
print(json.dumps({k:summary[k] for k in ['contrasts','compute','truncated']},indent=2))
