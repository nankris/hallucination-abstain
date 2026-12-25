"""Check final article structure, figure existence, numeric inventory and table sources."""
import argparse,re,csv,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent.parent
ap=argparse.ArgumentParser();ap.add_argument('article',type=Path);args=ap.parse_args();s=args.article.read_text()
for name in ['The short version','Results','Why it happens','What surprised me','Before you quote these numbers','So what?']:assert '## '+name in s
assert s.startswith('# ') and s.splitlines()[2].startswith('*') and len(s.splitlines()[2].strip('*'))<=190
assert 800<=len(s.split())<=1200
assert 'https://github.com/nankris/hallucination-abstain' in s
assert s.rstrip().endswith('Thanks for reading Tech in General!')
assert not re.search(r'^\s*\|',s,re.M)
figs=re.findall(r'\[\[IMAGE (\d+): ([^\]]+)\]\]',s)
assert [int(i) for i,p in figs]==list(range(1,len(figs)+1))
for i,p in figs:assert (args.article.parent/p).is_file() and p.endswith('.png')
inv=json.loads((R/'verification/final_number_inventory.json').read_text());assert inv['final_article_sha256']==hashlib.sha256(s.encode()).hexdigest()
h=json.loads((R/'selective-abstention/completed/summary.json').read_text())
def table(path):return list(csv.reader((R/path).open()))[1:]
expected=[]
for group in ['fake','real']:
 for arm in ['plain','instruction']:
  c=h['historical'][group][arm];expected.append(['Synthetic' if group=='fake' else 'Real trivia','Plain' if arm=='plain' else 'With instruction',*[str(c[k]) for k in ['correct','wrong','abstain']]])
assert table('selective-abstention/completed/reviewed-results.csv')==expected
tr=h['historical']['real']['transitions'];expected=[]
for label in ['correct','wrong']:expected.append([f'{label.capitalize()} ({sum(tr[label].values())})',*[str(tr[label][k]) for k in ['correct','wrong','abstain']]])
assert table('selective-abstention/completed/answer-transitions.csv')==expected
expected=[]
for label,d in h['fresh_real'].items():
 a=d['auc'];expected.append([label.capitalize(),str(d['plain']['correct']),f"{d['instruction']['correct']} / {d['instruction']['wrong']} / {d['instruction']['abstain']}",f"{a['mean']:.2f} [{a['ci95'][0]:.2f}, {a['ci95'][1]:.2f}]",str(d['confidence_rejection']['correct'])])
assert table('selective-abstention/completed/fresh-selectivity.csv')==expected
c=json.loads((R/'real-clause-ablation/summary.json').read_text());expected=[]
for key,name in [('plain','Plain'),('original_combined','Both clauses'),('uncertainty_only','Uncertainty only'),('existence_only','Existence only')]:
 d=c['arms']['original_combined']['plain'] if key=='plain' else c['arms'][key]['instruction'];expected.append([name,*[str(d[k]) for k in ['correct','wrong','abstain']],str(70-d['abstain'])])
assert table('real-clause-ablation/real-clause-counts.csv')==expected
for folder,file,keys in [('explicit-existence','wording-counts.csv',['original','explicit']),('answer-present-control','publication-counts.csv',['no_reference','answer_present'])]:
 data=json.loads((R/folder/'summary.json').read_text());rr=table(folder+'/'+file)
 for row,key in zip(rr,keys):
  if folder=='explicit-existence':values=[data['arms']['real'][key][k] for k in ['correct','wrong','abstain']]+[data['arms']['fake'][key]['wrong']]
  else:values=[data[key][k] for k in ['correct','wrong','abstain']]
  assert row[1:]==list(map(str,values))
print('PASS: article structure, length, subtitle, five figures, hash, and every displayed table cell.')
