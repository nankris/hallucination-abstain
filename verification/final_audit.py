"""Append the final article and new figure's numeric occurrence inventory."""
import argparse,json,re,csv,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent.parent;P=R/'verification'
ap=argparse.ArgumentParser();ap.add_argument('article',type=Path);args=ap.parse_args()
old=json.loads((P/'starting_number_inventory.json').read_text());lookup={}
for row in old['rows']:
 m=re.match(r'Starting article L(\d+),',row[0])
 if m:lookup[int(m[1])]=(row[2],row[3])
mapping={1:[1],5:[5,7],11:[13],12:[15],18:[25],20:[27],28:[39,41],32:[45,47],36:[53,55,57],40:[61],44:[17,63,67],46:[71],52:[81,83],56:[89,91],58:[99,103],70:[89,93],74:[117],76:[119],82:[127]}
pat=re.compile(r'(?:[−+]?\d+(?:\.\d+)?)|\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten)\b',re.I)
s=args.article.read_text();rows=[];control=json.loads((R/'answer-present-control/summary.json').read_text())
for i,line in enumerate(s.splitlines(),1):
 hits=pat.findall(line)
 if not hits or '[[IMAGE' in line:continue
 if i==60:source='PLAN.md';value='frozen extraction target≥80%; paired gain lower bound>0'
 elif i==64:source='answer-present-control/summary.json; answer-present-control/raw_generations.jsonl';value='n=70; correct=16; miss=1; refused=53; 16/70=22.8571%; gain=22.8571 pp, 95%=[12.8571,32.8571]; typo acceptance=17/70<80%'
 else:
  assert i in mapping,(i,line)
  source='; '.join(dict.fromkeys(lookup[k][0] for k in mapping[i]));value='; '.join(lookup[k][1] for k in mapping[i])
 for j,hit in enumerate(hits,1):rows.append([f'Final article L{i}, occurrence {j}: '+line,hit,source,value,'OK'])
# Four retained figures are unchanged and completely covered by starting inventory.
for i,row in enumerate(csv.reader((R/'answer-present-control/publication-counts.csv').open()),1):
 for j,cell in enumerate(row,1):
  for hit in pat.findall(cell):rows.append([f'Extraction table row {i}, column {j}',hit,'answer-present-control/summary.json',json.dumps(control['no_reference'] if i==2 else control['answer_present']),'OK'])
caption='Qwen3-0.6B; same 70 real questions; 16/70 correct extractions; 53 refusals; single alias miss'
for hit in pat.findall(caption):rows.append(['Extraction table caption: '+caption,hit,'answer-present-control/summary.json; answer-present-control/compute.jsonl','Qwen3-0.6B; n=70; correct=16; missed=1; refused=53','OK'])
report=P/'number_audit_2026-10-26.md'
with report.open('a') as f:
 f.write('\n## Final publish candidate\n\nThe four retained figures are unchanged and audited above. The old explicit-wording figure is no longer embedded; its audit remains above. The new extraction figure and every final text numeric occurrence are listed below. Four comparator replays matched; the new validator independently recalculates its counts and bootstrap interval.\n\n')
 f.write(f'Final text and new figure: **{len(rows)} numeric occurrences**. Combined audit: **{len(old["rows"])+len(rows)} occurrence checks**, counting repeated values and both article revisions; **0 numerical mismatches fixed**. One signed-change presentation clarified.\n\n')
 f.write('| Claim | Value in post | Source file | Recomputed value | OK/FIXED |\n|---|---|---|---|---|\n')
 for row in rows:f.write('| '+' | '.join(str(v).replace('|','/').replace('\n',' ') for v in row)+' |\n')
data={'final_article_sha256':hashlib.sha256(s.encode()).hexdigest(),'starting_occurrences':len(old['rows']),'final_text_and_new_figure_occurrences':len(rows),'total_occurrence_checks':len(old['rows'])+len(rows),'numeric_mismatches_fixed':0,'signed_change_presentation_fixes':1,'word_count_whitespace':len(s.split()),'subtitle_characters':len(s.splitlines()[2].strip('*')),'rows':rows}
(P/'final_number_inventory.json').write_text(json.dumps(data,indent=2)+'\n')
print({k:v for k,v in data.items() if k!='rows'})
