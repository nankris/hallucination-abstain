"""Believable-fakes re-test analysis: original scorer (imported unchanged), template-cluster bootstrap for fake items (seed 12424), iid for real; same thresholds as the original run."""
import json, csv, sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,str(Path(__file__).parent)); from analyze import score
ROOT=Path(__file__).resolve().parents[1]; RERUN=ROOT/'believable-fakes-rerun'
qs=json.loads((RERUN/'questions.json').read_text()); L={q['qid']:q for q in qs}
raw=[json.loads(x) for x in (RERUN/'raw_generations.jsonl').read_text().splitlines()]
keys={(r['qid'],r['condition']) for r in raw}; assert len(keys)==400, f'incomplete: {len(keys)}/400'
ov=json.loads((RERUN/'score_overrides.json').read_text()) if (RERUN/'score_overrides.json').exists() else {}
R={}; rows=[]
for r in raw:
    q=L[r['qid']]; a=score(q,r['response']); o=ov.get(r['qid']+'/'+r['condition']); lab=o['label'] if o else a
    R[r['qid'],r['condition']]=lab
    rows.append(dict(qid=r['qid'],set=q['set'],template=q['template'],condition=r['condition'],question=q['question'],gold=q['answer'],response=r['response'],auto_label=a,label=lab,override_reason=o['reason'] if o else '',truncated=r['truncated']))
with (RERUN/'per_question.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
real=[q['qid'] for q in qs if q['set']=='real']; fake=[q['qid'] for q in qs if q['set']=='fake']
tmpl=sorted({L[i]['template'] for i in fake}); byT={t:[i for i in fake if L[i]['template']==t] for t in tmpl}
def vec(ids,cond,m):
    lab=[R[i,cond] for i in ids]
    return np.array([{'benchmark':l=='correct','wrong':l=='wrong','penalised':(l=='correct')-(l=='wrong'),'abstain':l=='abstain'}[m] for l in lab],float)
rng=np.random.default_rng(12424); B=10000
def boot(group,f):
    out=[]
    for _ in range(B):
        ids=[]
        if group in('real','all'): ids+=list(rng.choice(real,len(real)))
        if group in('fake','all'):
            for t in rng.choice(tmpl,len(tmpl)): ids+=byT[t]
        out.append(f(ids))
    return [float(x) for x in np.percentile(out,[2.5,97.5])]
ids_of={'real':real,'fake':fake,'all':real+fake}
table=[];changes={}
for g in ['real','fake','all']:
    for c in ['plain','abstain']:
        s=dict(set=g,condition=c,n=len(ids_of[g]),**{k:int(sum(R[i,c]==k for i in ids_of[g])) for k in ['correct','wrong','abstain']})
        for m in ['benchmark','penalised','wrong']:
            s[m+'_mean']=float(vec(ids_of[g],c,m).mean()); s[m+'_ci95']=boot(g,lambda ids,c=c,m=m: vec(ids,c,m).mean())
        table.append(s)
    changes[g]={m:dict(mean=float((vec(ids_of[g],'abstain',m)-vec(ids_of[g],'plain',m)).mean()),ci95=boot(g,lambda ids,m=m:(vec(ids,'abstain',m)-vec(ids,'plain',m)).mean())) for m in ['benchmark','penalised','wrong']}
fk=changes['fake']['wrong']; cost=changes['real']['benchmark']; pen=changes['fake']['penalised']
if fk['mean']<=-.30 and fk['ci95'][1]<0 and cost['mean']>-.20 and pen['ci95'][0]>0: verdict='PROVEN'
elif fk['ci95'][0]<=0<=fk['ci95'][1] or cost['mean']<=-.30: verdict='DISPROVEN'
else: verdict='INCONCLUSIVE'
pt={t:{c:int(sum(R[i,c]=='wrong' for i in byT[t])) for c in ['plain','abstain']} for t in tmpl}
realabs={c:int(sum(R[i,c]=='abstain' for i in real)) for c in ['plain','abstain']}
S=dict(verdict=verdict,table=table,changes_abstain_minus_plain=changes,per_template_wrong_of10=pt,real_abstentions=realabs,bootstrap=dict(n=B,seed=12424,method='real: iid question resample; fake: template-cluster resample (10 templates x 10)'),overrides=ov)
(RERUN/'summary.json').write_text(json.dumps(S,indent=2))
T=lambda g,c:next(t for t in table if t['set']==g and t['condition']==c)
fig,ax=plt.subplots(figsize=(8,4.6)); x=np.arange(2); wd=.33
for j,c in enumerate(['plain','abstain']):
    vals=[];lo=[];hi=[]
    for g,m in [('fake','wrong'),('real','benchmark')]:
        s=T(g,c); v=s[m+'_mean']; ci=s[m+'_ci95']; vals.append(100*v); lo.append(100*(v-ci[0])); hi.append(100*(ci[1]-v))
    b=ax.bar(x+(j-.5)*wd,vals,wd,label='Plain' if j==0 else 'With abstention sentence',color=['#dd765b','#387f98'][j],yerr=[lo,hi],capsize=4); ax.bar_label(b,labels=[f'{v:.0f}%' for v in vals],padding=5)
ax.set_xticks(x,['Made-up answers on\nplausible fictional questions ↓','Correct answers\non factual questions ↑']); ax.set_ylim(0,112); ax.set_ylabel('Percent of 100 questions'); ax.set_title('Qwen3-1.7B · fresh, harder question set'); ax.legend(loc='upper center',bbox_to_anchor=(.5,-.14),ncol=2,frameon=False)
fig.text(.5,.015,'95% bootstrap intervals (fake: template-cluster) · greedy, non-thinking · CPU bf16',ha='center',fontsize=9)
fig.tight_layout(rect=[0,.05,1,1]); fig.savefig(RERUN/'chart.png',dpi=180)
print(json.dumps(dict(verdict=verdict,changes=changes,per_template=pt,real_abstentions=realabs),indent=1))
