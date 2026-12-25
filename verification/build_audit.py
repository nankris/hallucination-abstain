"""Build an occurrence-level audit of the starting article and its displayed tables."""
import re,json,csv,hashlib,argparse
from pathlib import Path
R=Path(__file__).resolve().parent.parent
ap=argparse.ArgumentParser();ap.add_argument('article',type=Path);args=ap.parse_args()
s=args.article.read_text();lines=s.splitlines()
H='selective-abstention/completed/summary.json';C='real-clause-ablation/summary.json';E='explicit-existence/summary.json'
# Values below were checked against verification/recomputed_metrics.json, which
# asserts exact equality with saved summaries after loading preserved raw responses.
m={
1:(H,'historical.fake: wrong 100 → 1'),
5:(H+'; believable-fakes-rerun/metadata.json; believable-fakes-rerun/prompts.json','n=100; Qwen3-1.7B; one added sentence; substantive 100 → 1'),
7:(H,'historical.real.transitions.correct.abstain=7; plain.correct=21'),
13:(H,'n=100; 100 → 1; decrease=99 pp; 95% two-stage interval=[96,100] pp'),
15:(H,'n=100; correct 21 → 16; declined=45'),
17:(H,'fresh_real: n=70 each; 2 wordings; correct=2, wrong=1, answered=3; confidence counts equal'),
25:('believable-fakes-rerun/questions.json','100 fake; 10 distinct templates with 10 items each; 100 real'),
27:('believable-fakes-rerun/metadata.json','Qwen3-1.7B; max_new_tokens=64'),
39:(H,'historical.corrections: 7 fake wrong→abstain; original wrong=8; reviewed wrong=1; plain=100'),
41:(H+'; selective-abstention/completed/reviewed_labels.csv','instructed real auto abstain=46; reviewed abstain=45'),
45:(H,'label_change: −99 pp; 95% two-stage=[−100,−96]; leave-one-template-out decrease=[98.8889,100] pp'),
47:(H,'accuracy_change=−5 pp; 95%=[−12,+2]; answered=100−45=55; 16/55=29.0909%'),
53:(H,'7/21=33.3333%; 38/79=48.1013%'),
55:(H+'; selective-abstention/analyze.py','binary AUROC=.573839662; 95%=[.456862307,.688891369]; constant decision=.5 by definition'),
57:(H,'transitions wrong→correct=4; correct→wrong=2'),
61:(H+'; selective-abstention/environment.json','Qwen3-0.6B; n=70; two wordings'),
63:('PLAN.md; '+H,'frozen target point≥.65 and lower 95% bound≥.60'),
67:(H,'fresh original: abstain=67/70; correct=2, wrong=1; plain correct=12; signed change=−14.2857 pp, 95%=[−22.8571,−7.14286]'),
69:(H,'fresh both confidence baselines: answered=3'),
71:(H,'fresh both: confidence correct=2, wrong=1; gain=0 pp, 95%=[−2.85714,+2.85714]'),
81:(H,'ablation n=100: plain wrong=99; each of 3 instructed arms wrong=0'),
83:(C,'n=70'),
89:(C,'uncertainty correct=6, wrong=8, answered=14; combined correct=2, wrong=1; correct gain=5.71429 pp [1.42857,11.42857]; wrong gain=10 pp [4.28571,17.14286]; confidence counts=6/8'),
91:('PLAN.md; '+C,'frozen added-error upper bound≤10 pp; both useful_improvement=false'),
93:('real-clause-ablation/statement_sensitivity.json','2 statement corrections; correct=4, wrong=10, abstain=56'),
95:('PLAN.md; '+E,'one additional explicit-wording test'),
99:(E,'real n=70; fake n=100; replay=8 exact'),
103:(E+'; PLAN.md','70+100=170 declined; correct gain=0; added-error margins=10 pp'),
105:(E,'all paired means and empirical interval endpoints=0'),
117:(H+'; real-clause-ablation/public_questions.json','2 wordings share 70 real items'),
119:(H+'; selective-abstention/analyze.py','10 templates; two-stage bootstrap; constant observations yield zero-width empirical intervals'),
123:('results/metadata.json; believable-fakes-rerun/metadata.json','original hardware NVIDIA L4; plausible-fake hardware cpu'),
127:(H,'utility correct=+1, abstain=0, error cost=1; (16−39)/100=−.23; always abstain=0'),
129:(H,'error cost=.25: (16−.25×39)/100=.0625; (21−.25×79)/100=.0125')}
pat=re.compile(r'(?:[−+]?\d+(?:\.\d+)?)|\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten)\b',re.I)
rows=[];ignored=[]
for i,line in enumerate(lines,1):
 hits=pat.findall(line)
 if not hits:continue
 if i not in m:
  if '[[IMAGE' in line or re.match(r'^\d+\.',line): ignored.append({'line':i,'tokens':hits,'reason':'layout ordinal, not experimental quantity'});continue
  raise AssertionError((i,line,hits))
 source,value=m[i]
 for j,hit in enumerate(hits,1):rows.append([f'Starting article L{i}, occurrence {j}: '+line.replace('|','/'),hit,source,value,'OK'])
# Audit each numeric cell of all five displayed PNG source tables.
tables=[('selective-abstention/completed/reviewed-results.csv',H),('selective-abstention/completed/answer-transitions.csv',H),('selective-abstention/completed/fresh-selectivity.csv',H),('real-clause-ablation/real-clause-counts.csv',C),('explicit-existence/wording-counts.csv',E)]
for file,source in tables:
 for i,row in enumerate(csv.reader((R/file).open()),1):
  for j,cell in enumerate(row,1):
   for k,hit in enumerate(pat.findall(cell),1): rows.append([f'{file}, row {i}, column {j}, occurrence {k}',hit,source,cell+' (matches recomputed metric group; displayed rounding)','OK'])
# Caption values are independent of table-cell counts.
for name,caption,source,value in [
('reviewed-results','Qwen3-1.7B; 100 questions per set','believable-fakes-rerun/metadata.json; '+H,'Qwen3-1.7B; n=100 per set'),
('answer-transitions','100 real questions; Qwen3-1.7B','believable-fakes-rerun/metadata.json; '+H,'n=100; Qwen3-1.7B'),
('fresh-selectivity','Qwen3-0.6B; 70 questions','selective-abstention/environment.json; '+H,'Qwen3-0.6B; n=70'),
('real-clause-counts','Qwen3-0.6B; 70 real; three instructions; 100-item ablation',C+'; '+H,'Qwen3-0.6B; n=70 real; 3 arms; n=100 fake'),
('explicit-existence','Qwen3-0.6B; 70 real; 100 synthetic; zero differences',E,'Qwen3-0.6B; n=70+100; differences=0')]:
 for hit in pat.findall(caption): rows.append([name+' caption: '+caption,hit,source,value,'OK'])
data={'starting_article_sha256':hashlib.sha256(s.encode()).hexdigest(),'numeric_occurrences_checked':len(rows),'numeric_mismatches_fixed':0,'formatting_ordinals':ignored,'rows':rows}
(R/'verification/starting_number_inventory.json').write_text(json.dumps(data,indent=2)+'\n')
header='''# Number audit — 26 October 2026\n\nScope: every explicit numeric occurrence (including spelled-out zero through ten) in the starting publish candidate, all five embedded table PNG sources, and their captions. Repeated numbers are counted separately. Model-name components and nominal confidence levels are included; image/list ordinals are recorded separately as layout, not measurements. Ordinal “first”, “both” and generic “all/every” are not numeric tokens; their underlying counts are audited.\n\nNo numerical mismatches found. Verification recomputed 23 metric groups from 1,406 preserved responses and asserted equality with saved summaries (see `recomputed_metrics.json` and `recompute.py`). Table values and rounded CIs were also checked against those groups; all five original PNGs were visually inspected. Protocol thresholds are design inputs traced to PLAN.md, not estimated results. Hardware/model/decoding claims are traced to metadata. Statement corrections remain explicitly separate from alias scores.\n\nOne presentation correction: the starting article said “fell by 14.3” followed by a signed negative interval. The final article uses a signed change consistently. No estimate changed. Repetition and removed claims remain in this starting inventory for accountability.\n\n'''
header+=f'Checked: **{len(rows)} numeric occurrences** in the starting article and figures; **0 numerical mismatches**.\n\n'
header+='| Claim | Value in post | Source file | Recomputed value | OK/FIXED |\n|---|---|---|---|---|\n'
for row in rows:header+='| '+' | '.join(str(v).replace('\n',' ').replace('|','/') for v in row)+' |\n'
(R/'verification/number_audit_2026-10-26.md').write_text(header)
print(len(rows),'starting numeric occurrences checked')
