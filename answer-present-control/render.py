"""Render the extraction-control counts from its saved summary."""
import sys,json,csv,argparse
from pathlib import Path
import os
sys.path.insert(0, os.environ.get('TIG_TOOLS', str(Path(__file__).resolve().parent)))  # optional table renderer; override with TIG_TOOLS
from table2png import render_table
P=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('output',type=Path);args=ap.parse_args()
s=json.loads((P/'summary.json').read_text());header=['Context','Correct (alias)','Alias misses','Declined'];rows=[]
for key,name in [('no_reference','No reference'),('answer_present','Answer supplied')]:rows.append([name,*[str(s[key][k]) for k in ['correct','wrong','abstain']]])
with (P/'publication-counts.csv').open('w') as f:
 w=csv.writer(f);w.writerow(header);w.writerows(rows)
render_table(header,rows,str(args.output),title='Supplying the answer restored some responses',subtitle='Qwen3-0.6B · same 70 real questions · explicit existence instruction',footnote='16/70 correct extractions; 53 refusals. The single alias miss was a misspelling.',width=950)
