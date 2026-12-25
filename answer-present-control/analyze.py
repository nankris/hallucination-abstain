"""Score the frozen answer-present extraction control; preserve comparator artifacts."""
import importlib.util,json,csv,hashlib,time
from pathlib import Path
R=Path(__file__).resolve().parent.parent;P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('a',R/'selective-abstention/analyze.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a);a.SEED=20261026
t=time.time();rows=a.load(P/'public_questions.json',P/'raw_generations.jsonl','answer_present')
old=a.load(R/'explicit-existence/public_questions.json',R/'explicit-existence/raw_generations.jsonl','no_reference')
old=[r for r in old if r['set']=='real' and r['condition']=='explicit_existence']
new=[r for r in rows if r['condition']=='answer_present'];replays=[r for r in rows if r['condition']=='explicit_existence']
assert len(new)==70 and len(replays)==4 and len(old)==70
lookup={r['qid']:r for r in old};assert all(r['response']==lookup[r['qid']]['response'] for r in replays)
x,y=a.paired(old+new,'real','explicit_existence','answer_present')
gain=a.bootmean([int(v['label']=='correct')-int(u['label']=='correct') for u,v in zip(x,y)])
c=a.counts(y)
s={'n':70,'no_reference':a.counts(x),'answer_present':c,'correct_rate':c['correct']/70,'correct_rate_gain':gain,'positive_control_success':c['correct']/70>=.8 and gain['ci95'][0]>0,'replays_exact':4,'truncated':sum(r['truncated'] for r in new),'bootstrap_draws':a.B,'bootstrap_seed':a.SEED,'compute':[json.loads(l) for l in (P/'compute.jsonl').read_text().splitlines()],'input_sha256':{str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [P/'public_questions.json',P/'raw_generations.jsonl',R/'explicit-existence/raw_generations.jsonl']},'analysis_seconds':time.time()-t}
(P/'summary.json').write_text(json.dumps(s,indent=2)+'\n')
with (P/'reviewed_labels.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(old+new)
with (P/'counts.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Context','Correct extraction','Wrong','Declined'])
 for key,name in [('no_reference','No reference'),('answer_present','Answer supplied')]:w.writerow([name,*[s[key][k] for k in ['correct','wrong','abstain']]])
print(json.dumps(s,indent=2))
