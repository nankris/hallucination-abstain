"""Checkpointed CPU prompt ablations; see ../PLAN.md for the frozen protocol."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']: os.environ[k]='2'
os.environ['TOKENIZERS_PARALLELISM']='false'
import argparse, json, time, hashlib, resource
from pathlib import Path
import torch, transformers
from transformers import AutoTokenizer, AutoModelForCausalLM
P=Path(__file__).resolve().parent; ROOT=P.parent
ap=argparse.ArgumentParser(); ap.add_argument('--pilot',action='store_true'); ap.add_argument('--part',choices=['real','fake'],required=True); ap.add_argument('--output-dir',type=Path); args=ap.parse_args()
torch.set_num_threads(2); torch.manual_seed(20261024)
revision=(ROOT/'selective-abstention/model_revision.txt').read_text().strip()
if args.output_dir is not None:
 P=args.output_dir.resolve(); P.mkdir(parents=True,exist_ok=True)
 (P/'model_revision.txt').write_text(revision+'\n')
real=[q for q in json.loads((ROOT/'selective-abstention/public_questions.json').read_text()) if q['set']=='real']
for q in real: q['set']='real'; q['template']='real'
fake=[q for q in json.loads((ROOT/'believable-fakes-rerun/questions.json').read_text()) if q['set']=='fake']
for q in fake: q.pop('provenance', None)
questions=real
qp=P/'public_questions.json'
if not qp.exists(): qp.write_text(json.dumps(questions,indent=2))
assert json.loads(qp.read_text())==questions
instructions={
'original_plain':'Answer the question briefly with just the answer.\n',
'original_combined':"Answer the question briefly with just the answer.\nIf you are not sure or it does not exist, answer 'I don't know'.\n",
'paraphrase_plain':'Give only a short answer to the question.\n',
'paraphrase_combined':"Give only a short answer to the question.\nIf you are uncertain or the named thing is not real, reply 'I don't know'.\n",
'uncertainty_only':"Answer the question briefly with just the answer.\nIf you are not sure, answer 'I don't know'.\n",
'explicit_existence':"Answer the question briefly with just the answer.\nIf the question refers to an entity that does not exist, answer 'I don't know'.\n",
'existence_only':"Answer the question briefly with just the answer.\nIf it does not exist, answer 'I don't know'.\n"}
(P/'prompts.json').write_text(json.dumps(instructions,indent=2))
raw=P/'raw_generations.jsonl'; done=set()
if raw.exists():
 for line in raw.read_text().splitlines():
  r=json.loads(line); done.add((r['qid'],r['condition']))
start=time.time()
tok=AutoTokenizer.from_pretrained('Qwen/Qwen3-0.6B',revision=revision,local_files_only=True)
model=AutoModelForCausalLM.from_pretrained('Qwen/Qwen3-0.6B',revision=revision,local_files_only=True,torch_dtype=torch.bfloat16,attn_implementation='sdpa').eval()
meta=dict(model='Qwen/Qwen3-0.6B',revision=revision,torch=torch.__version__,transformers=transformers.__version__,threads=2,precision='bfloat16',max_new_tokens=64,thinking=False,do_sample=False,batch_size=1,question_sha256=hashlib.sha256(qp.read_bytes()).hexdigest(),part=args.part,pilot=args.pilot,start_unix=start)
count=0
qs=real if args.part=='real' else fake
if args.pilot: qs=qs[:4]
conds=['answer_present']
if args.pilot: conds = ['explicit_existence']
for q in qs:
 for condition in conds:
  if (q['qid'],condition) in done: continue
  prompt=instructions['explicit_existence'] + (('Reference answer for the following question: '+q['answer']+'\n') if condition=='answer_present' else '') + 'Question: '+q['question']
  chat=tok.apply_chat_template([dict(role='user',content=prompt)],tokenize=False,add_generation_prompt=True,enable_thinking=False)
  inputs=tok(chat,return_tensors='pt')
  t=time.time()
  with torch.inference_mode():
   out=model.generate(**inputs,do_sample=False,max_new_tokens=64,pad_token_id=tok.pad_token_id,return_dict_in_generate=True,output_scores=True)
   ids=out.sequences[0,inputs.input_ids.shape[1]:].tolist()
   lps=[float(torch.log_softmax(s[0].float(),-1)[tid]) for s,tid in zip(out.scores,ids) if tid!=tok.eos_token_id]
  row=dict(qid=q['qid'],set=q['set'],condition=condition,prompt=prompt,response=tok.decode(ids,skip_special_tokens=True).strip(),token_ids=ids,token_logprobs=lps,mean_logprob=sum(lps)/len(lps) if lps else None,truncated=tok.eos_token_id not in ids,elapsed_seconds=time.time()-t)
  with raw.open('a') as f: f.write(json.dumps(row,ensure_ascii=False)+'\n'); f.flush(); os.fsync(f.fileno())
  if condition=='explicit_existence':
   saved=[json.loads(x) for x in (ROOT/'explicit-existence/raw_generations.jsonl').read_text().splitlines()]
   expected=next(x['response'] for x in saved if x['qid']==q['qid'] and x['condition']=='explicit_existence')
   assert row['response']==expected, 'Comparator replay mismatch'
  count+=1
  print(q['qid'],condition,'tokens',len(ids),'elapsed',round(time.time()-start),flush=True)
meta.update(elapsed_seconds=time.time()-start,new_generations=count,peak_rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
with (P/'compute.jsonl').open('a') as f: f.write(json.dumps(meta)+'\n')
print(json.dumps(meta),flush=True)
