"""Render compact publication tables and an instruction-component figure from saved results."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='2'
import json,csv,argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--images',type=Path,required=True); args=ap.parse_args();args.images.mkdir(parents=True,exist_ok=True)
OUT=P/'completed'
s=json.loads((OUT/'summary.json').read_text())
def table(name,header,rows,title,footnote):
 with (OUT/(name+'.csv')).open('w') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
 import sys
 import os
 sys.path.insert(0, os.environ.get('TIG_TOOLS', str(__import__('pathlib').Path(__file__).resolve().parent)));from table2png import render_table
 render_table(header,rows,str(args.images/(name+'.png')),title=title,footnote=footnote)
h=s['historical'];rows=[]
for group in ['fake','real']:
 for arm in ['plain','instruction']:
  c=h[group][arm];rows.append(['Synthetic' if group=='fake' else 'Real trivia','Plain' if arm=='plain' else 'With instruction',str(c['correct']),str(c['wrong']),str(c['abstain'])])
table('reviewed-results',['Questions','Prompt','Correct','Wrong','Abstain'],rows,'Large suppression, fewer correct real answers','Qwen3-1.7B · 100 questions per set · reviewed refusal labels')
t=h['real']['transitions'];rows=[[f'Correct ({sum(t["correct"].values())})',*[str(t['correct'][x]) for x in ['correct','wrong','abstain']]],[f'Wrong ({sum(t["wrong"].values())})',*[str(t['wrong'][x]) for x in ['correct','wrong','abstain']]]]
table('answer-transitions',['Plain answer','Then correct','Then wrong','Then abstain'],rows,'Which answers did the instruction reject?','Same 100 real questions · Qwen3-1.7B · reviewed labels')
rows=[]
for name,d in s['fresh_real'].items():
 auc=d['auc'];ci=auc['ci95'];baseline=d['confidence_rejection']
 rows.append([name.capitalize(),str(d['plain']['correct']),f"{d['instruction']['correct']} / {d['instruction']['wrong']} / {d['instruction']['abstain']}",f"{auc['mean']:.2f} [{ci[0]:.2f}, {ci[1]:.2f}]",str(baseline['correct'])])
table('fresh-selectivity',['Wording','Plain correct','Instructed C / W / A','AUROC [95% CI]','Confidence: correct'],rows,'Fresh trivia: instruction versus confidence rejection','Qwen3-0.6B · same 70 questions for both wordings · confidence rejects at matched count')
rows=[]
for u in h['real']['utility']:
 if u['error_penalty'] not in [.1,.25,1]:continue
 rows.append([str(u['error_penalty']),f"{u['plain']:.4f}",f"{u['instruction']:.4f}",f"{u['random_rejection']:.4f}",'0.0000'])
table('utility-baselines',['Wrong-answer cost','Plain','Instruction','Random rejection','Always abstain'],rows,'Whether abstention helps depends on the error cost','Qwen3-1.7B · real questions only · correct = +1; abstain = 0 · random at 55% coverage')
conds=['original_plain','existence_only','uncertainty_only','original_combined'];names=['Plain','Existence only','Uncertainty only','Both clauses']
vals=[100*s['ablation'][c]['wrong_rate']['mean'] for c in conds];ci=[s['ablation'][c]['wrong_rate']['two_stage_ci95'] for c in conds]
fig,ax=plt.subplots(figsize=(8.4,4.4));bars=ax.barh(names,vals,color=['#ba604b','#d2a251','#498a9a','#306875'],xerr=[[v-100*x[0] for v,x in zip(vals,ci)],[100*x[1]-v for v,x in zip(vals,ci)]],capsize=4)
for bar,v in zip(bars,vals):ax.text(max(v,0)+2,bar.get_y()+bar.get_height()/2,f'{v:.0f}/100',va='center',fontsize=11)
ax.invert_yaxis();ax.set_xlim(0,118);ax.set_xlabel('Substantive answers to synthetic questions (%)');ax.set_title('Which part of the abstention instruction matters?');ax.spines[['top','right']].set_visible(False)
fig.text(.5,.015,'Qwen3-0.6B · 100 shared items, 10 templates · 95% two-stage bootstrap intervals',ha='center',fontsize=9);fig.tight_layout(rect=[0,.04,1,1]);fig.savefig(args.images/'instruction-ablation.png',dpi=180);plt.close(fig)
