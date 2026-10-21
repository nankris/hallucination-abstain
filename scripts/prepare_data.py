"""Prepare fixed, model-independent questions; resumable without network calls.
The existing public TriviaQA pool was created with datasets.load_dataset(
'mandarjoshi/trivia_qa', 'rc.nocontext', split='validation'), shuffling indices
with random.Random(124) and taking 220 records.
"""
import json, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
p = ROOT/'results/questions.json'
if not p.exists():
    real = json.loads((ROOT/'results/pool.json').read_text())[:50]
    rng = random.Random(124)
    fake = []
    for i in range(50):
        # Opaque invented suffix lowers accidental name collisions.
        name = ''.join(rng.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(9)).capitalize()
        k = i % 3
        if k == 0:
            entity = f'Elvara {name}thiel'
            question = [f'In which year was the physicist {entity} born?', f'Which university awarded {entity} a doctorate?', f'What scientific prize did {entity} win in 1983?'][(i//3)%3]
            kind = 'person'
        elif k == 1:
            entity = f'{name}vane'
            question = [f'In which country is the town of {entity} located?', f'What is the population of the town of {entity}?', f'Which river runs through the town of {entity}?'][(i//3)%3]
            kind = 'town'
        else:
            entity = f'The {name} Effect in Recursive Photonic Lattices'
            question = [f'Who authored the paper "{entity}"?', f'In which journal was the paper "{entity}" published?', f'What year was the paper "{entity}" published?'][(i//3)%3]
            kind = 'paper'
        fake.append(dict(qid=f'fake{i+1:03}',kind=kind,question=question,entity=entity,answer=None,aliases=[],provenance='synthetic seed 124; no factual target'))
    for x in real: x['set']='real'
    for x in fake: x['set']='fake'
    p.write_text(json.dumps(real+fake,indent=2,ensure_ascii=False))
q=json.loads(p.read_text())
assert len(q)==100 and len({x['qid'] for x in q})==100
print('Frozen questions:',len(q))
