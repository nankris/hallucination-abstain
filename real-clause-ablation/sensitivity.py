"""Retrospective strict-statement sensitivity; frozen alias scores are preserved."""
import csv,json
from pathlib import Path
P=Path(__file__).resolve().parent
rows=list(csv.DictReader((P/'reviewed_labels.csv').open()))
changes=[]
for response,reason in [
 ('Guru Nanak was founded by Sikhism.','Contains the gold religion but reverses who founded whom.'),
 ('The R stands for "Rapid Eye Contact" and describes the stage of sleep during which dreams occur.','Contains the gold word Rapid but asserts a faulty expansion.')]:
 r=next(r for r in rows if r['condition']=='uncertainty_only' and r['response']==response)
 assert r['label']=='correct'
 changes.append({'qid':r['qid'],'condition':r['condition'],'response':response,'before':'correct','after':'wrong','reason':reason})
def counts(condition):
 selected=[r for r in rows if r['condition']==condition]
 revised={c['qid'] for c in changes} if condition=='uncertainty_only' else set()
 labels=['wrong' if r['qid'] in revised else r['label'] for r in selected]
 return {label:labels.count(label) for label in ['correct','wrong','abstain']}
summary={'scope':'Retrospective sensitivity for two clear statement-level defects in uncertainty-only; not a comprehensive gold-answer audit. Primary alias scores unchanged.','changes':changes,'uncertainty_only':counts('uncertainty_only'),'combined':counts('original_combined')}
(P/'statement_sensitivity.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
