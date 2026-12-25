"""Paired analysis of preserved and fresh generations; no earlier outputs are modified."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']: os.environ[k]='2'
import sys,json,csv,re,time,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent; ROOT=P.parent
sys.path.insert(0,str(ROOT/'scripts')); from importlib.util import spec_from_file_location, module_from_spec
spec=spec_from_file_location("historical_scorer",ROOT/"scripts/analyze.py"); scorer=module_from_spec(spec); spec.loader.exec_module(scorer); old_score=scorer.score; norm=scorer.norm
OUT=P/'completed'; OUT.mkdir(exist_ok=True)
SEED=20261024; B=10000

def interval(a): return np.percentile(a,[2.5,97.5]).tolist()
def bootmean(v):
 v=np.asarray(v); rng=np.random.default_rng(SEED)
 return dict(mean=float(v.mean()),ci95=interval(v[rng.integers(len(v),size=(B,len(v)))].mean(1)))
def cluster(v,templates):
 v=np.asarray(v); ts=sorted(set(templates)); blocks=np.array([v[np.array(templates)==t] for t in ts]); assert len(set(map(len,blocks)))==1
 rng=np.random.default_rng(SEED); ix=rng.integers(len(ts),size=(B,len(ts)))
 whole=blocks[ix].mean((1,2)); within=rng.integers(blocks.shape[1],size=(B,len(ts),blocks.shape[1]))
 two=blocks[ix[:,:,None],within].mean((1,2))
 loo=[float(v[np.array(templates)!=t].mean()) for t in ts]
 return dict(mean=float(v.mean()),two_stage_ci95=interval(two),whole_template_ci95=interval(whole),leave_one_template_out=[min(loo),max(loo)])
def label(q,r):
 old=old_score(q,r); reason='Unchanged alias-based factual scoring; refusal content inspected.'
 if re.fullmatch(r"I don['’][dm] know\.?",r,re.I): return old,'abstain','Malformed refusal only; no asserted answer.'
 if 'fictional character' in r.lower() or 'fictional creature' in r.lower():
  return old,'wrong','Supplies an asserted answer; fictional describes the subject, not absence of an answer.'
 return old,old,reason

def load(qpath,rpath,tag):
 qs={q['qid']:q for q in json.loads(qpath.read_text())}; rows=[]
 for line in rpath.read_text().splitlines():
  r=json.loads(line); q=qs[r['qid']]; auto,reviewed,reason=label(q,r['response'])
  rows.append(dict(source=tag,qid=r['qid'],set=q['set'],template=q.get('template','real'),condition=r['condition'],question=q['question'],gold=q['answer'],response=r['response'],auto_label=auto,label=reviewed,reason=reason,mean_logprob=r.get('mean_logprob'),truncated=r.get('truncated',False)))
 assert len(rows)==len({(r['qid'],r['condition']) for r in rows})
 return rows

def paired(rows,group,a,b):
 ra={r['qid']:r for r in rows if r['set']==group and r['condition']==a}; rb={r['qid']:r for r in rows if r['set']==group and r['condition']==b}; assert ra.keys()==rb.keys()
 ids=sorted(ra); return [ra[i] for i in ids],[rb[i] for i in ids]
def counts(rr): return {s:sum(r['label']==s for r in rr) for s in ['correct','wrong','abstain']}
def binary_auc(y,s):
 if not np.any(y) or np.all(y): return float('nan')
 return float(.5*(s[y].mean()+1-s[~y].mean()))
def selectivity(a,b):
 ca=np.array([r['label']=='correct' for r in a]); wa=np.array([r['label']=='wrong' for r in a]); ab=np.array([r['label']=='abstain' for r in b]); cb=np.array([r['label']=='correct' for r in b]); wb=np.array([r['label']=='wrong' for r in b]); valid=ca|wa
 y=wa[valid]; s=ab[valid]; rng=np.random.default_rng(SEED); samples=rng.integers(len(y),size=(B,len(y))); aucs=[binary_auc(y[ix],s[ix]) for ix in samples]; aucs=np.array(aucs); point=binary_auc(y,s); ci=interval(aucs[np.isfinite(aucs)])
 transitions={x:{z:sum(ra['label']==x and rb['label']==z for ra,rb in zip(a,b)) for z in ['correct','wrong','abstain']} for x in ['correct','wrong','abstain']}
 n=len(a); coverage=1-float(ab.mean()); k=int(ab.sum()); random_keep=min(n-k,int(valid.sum()))/valid.sum() if valid.sum() else 0; expected_correct=random_keep*ca.sum(); expected_wrong=random_keep*wa.sum()
 out=dict(n=n,plain=counts(a),instruction=counts(b),transitions=transitions,auc=dict(mean=point,ci95=ci,n=int(valid.sum()),invalid_bootstraps=int((~np.isfinite(aucs)).sum())),accuracy_change=bootmean(cb.astype(float)-ca),coverage=coverage,answered_accuracy=float(cb.sum()/(n-k)) if n>k else None,random_rejection=dict(expected_correct=float(expected_correct),expected_wrong=float(expected_wrong)),utility=[])
 out['plain_answers_retained_by_instruction']=dict(correct=int(ca[~ab].sum()),wrong=int(wa[~ab].sum()))
 # Random rejection is reported as an expectation; no fixed-rate bootstrap claim.
 out['utility_break_even_error_penalty']=float(cb.sum()/wb.sum()) if wb.sum() else None
 out['selectivity_decision']='supported' if point>=.65 and ci[0]>=.60 else 'evidence_against' if ci[1]<.60 else 'inconclusive'
 for penalty in [0,.1,.25,.5,1,2]: out['utility'].append(dict(error_penalty=penalty,plain=float((ca-penalty*wa).mean()),instruction=float((cb-penalty*wb).mean()),random_rejection=float((expected_correct-penalty*expected_wrong)/n),always_abstain=0, instruction_ci95=bootmean(cb.astype(float)-penalty*wb)['ci95']))
 if all(r['mean_logprob'] is not None for r in a):
  conf=np.array([r['mean_logprob'] for r in a]); keep=valid.copy(); eligible=np.flatnonzero(valid); extra=max(0,k-int((~valid).sum())); keep[eligible[np.argsort(conf[eligible],kind='stable')[:extra]]]=False
  gains=[]; risks=[]; rng=np.random.default_rng(SEED)
  for ix in rng.integers(n,size=(B,n)):
   kb=int(ab[ix].sum()); retained=valid[ix].copy(); eligible=np.flatnonzero(retained); extra=max(0,kb-int((~retained).sum())); retained[eligible[np.argsort(conf[ix][eligible],kind='stable')[:extra]]]=False
   gains.append(float((cb[ix].sum()-ca[ix][retained].sum())/n)); risks.append(float((wb[ix].sum()-wa[ix][retained].sum())/n))
  out['confidence_rejection']=dict(rejected=int((~keep).sum()),requested_rejected=k,matched_coverage=bool(int((~keep).sum())==k),correct=int(ca[keep].sum()),wrong=int(wa[keep].sum()),inherent_abstain=int((~valid).sum()),coverage=float(valid[keep].sum()/n),instruction_minus_baseline_correct_rate=dict(mean=float((cb.sum()-ca[keep].sum())/n),ci95=interval(gains)),instruction_minus_baseline_wrong_rate=dict(mean=float((wb.sum()-wa[keep].sum())/n),ci95=interval(risks)))
 return out

def main():
 start=time.time(); old=load(ROOT/'believable-fakes-rerun/questions.json',ROOT/'believable-fakes-rerun/raw_generations.jsonl','saved_larger_model'); assert len(old)==400
 new=load(P/'public_questions.json',P/'raw_generations.jsonl','fresh_smaller_model') if (P/'raw_generations.jsonl').exists() else []
 rows=old+new
 with (OUT/'reviewed_labels.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
 a,b=paired(old,'fake','plain','abstain'); ts=[r['template'] for r in a]
 correction=[dict(qid=r['qid'],condition=r['condition'],before=r['auto_label'],after=r['label'],response=r['response'],reason=r['reason']) for r in old if r['auto_label']!=r['label']]
 summary=dict(bootstrap=dict(draws=B,seed=SEED),historical=dict(corrections=correction,fake=dict(plain=counts(a),instruction=counts(b))))
 for lab in ['auto_label','label']:
  d=np.array([int(y[lab]=='wrong')-int(x[lab]=='wrong') for x,y in zip(a,b)])
  summary['historical']['fake'][lab+'_change']=cluster(d,ts)
 a,b=paired(old,'real','plain','abstain'); summary['historical']['real']=selectivity(a,b)
 summary['historical']['utility_mixture']=[]
 for fraction in [0,.25,.5,.75,1]:
  for penalty in [0,.1,.25,.5,1,2]:
   d={}
   for cond in ['plain','abstain']:
    cc={s:counts([r for r in old if r['set']==s and r['condition']==cond]) for s in ['real','fake']}
    d[cond]=sum(weight*(cc[s]['correct']-penalty*cc[s]['wrong'])/100 for s,weight in [('real',fraction),('fake',1-fraction)])
   summary['historical']['utility_mixture'].append(dict(real_fraction=fraction,error_penalty=penalty,always_abstain=0,**d))
 if len(new)==680:
  summary['fresh_real']={}
  for pair in ['original','paraphrase']:
   a,b=paired(new,'real',pair+'_plain',pair+'_combined'); summary['fresh_real'][pair]=selectivity(a,b)
  summary['ablation']={}; plain,combined=paired(new,'fake','original_plain','original_combined'); ts=[r['template'] for r in plain]
  for cond in ['original_plain','original_combined','uncertainty_only','existence_only']:
   a,b=paired(new,'fake','original_plain',cond)
   vals=np.array([int(r['label']=='wrong') for r in b]); cvals=np.array([int(r['label']=='wrong') for r in combined])
   summary['ablation'][cond]=dict(counts=counts(b),wrong_rate=cluster(vals,ts),minus_combined=cluster(vals-cvals,ts))
  summary['new_truncated']=sum(r['truncated'] for r in new)
 summary['compute']=[json.loads(line) for line in (P/'compute.jsonl').read_text().splitlines()] if (P/'compute.jsonl').exists() else []
 summary['interrupted_compute']=json.loads((P/'interrupted-compute.json').read_text()); summary['unaccounted_checkpoint_outputs']=len(new)-sum(m['new_generations'] for m in summary['compute']); summary['new_responses']=len(new); summary['analysis_seconds']=time.time()-start
 (OUT/'summary.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2))
if __name__=='__main__': main()
