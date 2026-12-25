"""Export publication files while preserving the immutable research archive."""
import argparse,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('destination',type=Path);args=ap.parse_args()
dest=args.destination.resolve()
assert dest!=ROOT and ROOT not in dest.parents, 'Choose a destination outside the research directory.'
assert not dest.exists(), 'Destination must not exist; existing exports are preserved.'
dest.mkdir(parents=True)
exclude={'.git','.local','.pylib','.cache','hf_cache','model','__pycache__','.venv','venv','node_modules','.deps','vendor'}
for p in ROOT.rglob('*'):
 rel=p.relative_to(ROOT)
 if any(part in exclude for part in rel.parts) or not p.is_file():continue
 if p.name=='.env' or p.suffix in {'.pem','.pyc','.safetensors','.bin','.gguf','.pt'}:continue
 target=dest/rel;target.parent.mkdir(parents=True,exist_ok=True)
 if p.name in {'questions.json','public_questions.json'}:
  data=json.loads(p.read_text())
  for q in data:
   if q.get('set')=='fake' and 'provenance' in q:
    q['provenance']='Plausible synthetic entities; seed 1242; Wikipedia exact-title checked'
  target.write_text(json.dumps(data,indent=2))
 else:shutil.copy2(p,target)
# Export hashes describe export bytes; the research manifest stays unchanged.
import hashlib
manifest=dest/'selective-abstention/historical_sha256.json'
data=json.loads(manifest.read_text())
for name in data:data[name]=hashlib.sha256((dest/name).read_bytes()).hexdigest()
manifest.write_text(json.dumps(data,indent=2))
(dest/'EXPORT.md').write_text('Publication copy: administrative provenance in question metadata has been replaced with descriptive provenance. Model inputs, answers, responses and statistics are unchanged. Historical hashes describe this export; original hashes and compute-record input hashes belong to the preserved research archive.\n')
print('Created publication copy:',dest)
