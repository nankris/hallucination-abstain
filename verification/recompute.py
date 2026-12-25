"""Recompute published metrics from preserved raw responses without overwriting results."""
import importlib.util,json,time,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('a',R/'selective-abstention/analyze.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
t=time.time()
old=a.load(R/'believable-fakes-rerun/questions.json',R/'believable-fakes-rerun/raw_generations.jsonl','historical')
new=a.load(R/'selective-abstention/public_questions.json',R/'selective-abstention/raw_generations.jsonl','smaller')
clauses=a.load(R/'real-clause-ablation/public_questions.json',R/'real-clause-ablation/raw_generations.jsonl','clauses')
saved=json.loads((R/'selective-abstention/completed/summary.json').read_text());checks=[]
def check(name,x,y):
 assert x==y,(name,x,y)
 checks.append({'claim':name,'recomputed':x,'status':'OK'})
x,y=a.paired(old,'fake','plain','abstain')
check('historical fake counts',{'plain':a.counts(x),'instruction':a.counts(y)},{k:saved['historical']['fake'][k] for k in ['plain','instruction']})
for lab in ['auto_label','label']:
 d=[int(v[lab]=='wrong')-int(u[lab]=='wrong') for u,v in zip(x,y)]
 check('historical fake '+lab,a.cluster(d,[r['template'] for r in x]),saved['historical']['fake'][lab+'_change'])
x,y=a.paired(old,'real','plain','abstain');check('historical real metrics',a.selectivity(x,y),saved['historical']['real'])
for pair in ['original','paraphrase']:
 x,y=a.paired(new,'real',pair+'_plain',pair+'_combined');check('fresh '+pair,a.selectivity(x,y),saved['fresh_real'][pair])
for cond in ['original_plain','original_combined','uncertainty_only','existence_only']:
 x,y=a.paired(new,'fake','original_plain',cond);check('synthetic '+cond,a.counts(y),saved['ablation'][cond]['counts'])
c=json.loads((R/'real-clause-ablation/summary.json').read_text())
rows=[r for r in new if r['set']=='real' and r['condition'] in ['original_plain','original_combined']]+[r for r in clauses if r['condition'] in ['uncertainty_only','existence_only']]
for cond in c['arms']:
 x,y=a.paired(rows,'real','original_plain',cond);check('clause '+cond,a.selectivity(x,y),c['arms'][cond])
 x,y=a.paired(rows,'real','original_combined',cond)
 for label,key in [('correct','correct_rate_change'),('wrong','wrong_rate_change')]:
  check(cond+' '+key,a.bootmean([int(v['label']==label)-int(u['label']==label) for u,v in zip(x,y)]),c['contrasts'][cond][key])
e=a.load(R/'explicit-existence/public_questions.json',R/'explicit-existence/raw_generations.jsonl','explicit')
es=json.loads((R/'explicit-existence/summary.json').read_text())
for group in ['real','fake']:
 rr=[r for r in e if r['set']==group and r['condition']=='explicit_existence'];check('explicit '+group,a.counts(rr),es['arms'][group]['explicit'])
check('explicit replays',sum(r['condition']=='existence_only' for r in e),8)
ss=json.loads((R/'real-clause-ablation/statement_sensitivity.json').read_text());rr=[r.copy() for r in clauses if r['condition']=='uncertainty_only']
for change in ss['changes']:
 r=next(r for r in rr if r['qid']==change['qid']);assert r['response']==change['response'];r['label']=change['after']
check('statement sensitivity',a.counts(rr),ss['uncertainty_only'])
out={'checks':checks,'elapsed_seconds':time.time()-t,'raw_response_count':len(old)+len(new)+len(clauses)+len(e)}
(R/'verification/recomputed_metrics.json').write_text(json.dumps(out,indent=2)+'\n')
print('All',len(checks),'metric groups reproduce; raw responses',out['raw_response_count'],'seconds',round(out['elapsed_seconds'],2))
