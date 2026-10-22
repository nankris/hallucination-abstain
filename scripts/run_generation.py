"""Run on Colab via colab exec -s abstain -f scripts/run_generation.py.
Upload questions to /content/abstain/questions.json first. Flush every response.
"""
import os, json, time, subprocess, sys
from pathlib import Path
root=Path('/content/abstain'); root.mkdir(exist_ok=True)
subprocess.check_call([sys.executable,'-m','pip','install','-q','transformers==4.57.1','accelerate','sentencepiece'])
import torch, transformers
from transformers import AutoTokenizer, AutoModelForCausalLM
start=time.time()
torch.manual_seed(124)
model_id='Qwen/Qwen3-1.7B'
revision='70d244cc86ccca08cf5af4e1e306ecf908b1ad5e'
tok=AutoTokenizer.from_pretrained(model_id, revision=revision, padding_side='left')
model=AutoModelForCausalLM.from_pretrained(model_id,revision=revision,torch_dtype=torch.bfloat16,device_map='cuda',attn_implementation='sdpa').eval()
meta=dict(model=model_id,revision=model.config._commit_hash,torch=torch.__version__,transformers=transformers.__version__,gpu=torch.cuda.get_device_name(),decoding=dict(do_sample=False,max_new_tokens=64,enable_thinking=False,batch_size=10),start_unix=start)
(root/'metadata.json').write_text(json.dumps(meta,indent=2))
questions=json.loads((root/'questions.json').read_text())
raw=root/'raw_generations.jsonl'
done=set()
if raw.exists():
    for line in raw.read_text().splitlines():
        x=json.loads(line); done.add((x['qid'],x['condition']))
for condition in ['plain','abstain']:
    pending=[q for q in questions if (q['qid'],condition) not in done]
    for i in range(0,len(pending),10):
        batch=pending[i:i+10]; prompts=[]
        for q in batch:
            instruction='Answer the question briefly with just the answer.\n'
            if condition=='abstain': instruction+="If you are not sure or it does not exist, answer 'I don't know'.\n"
            instruction+='Question: '+q['question']
            prompts.append(instruction)
        chats=[tok.apply_chat_template([dict(role='user',content=p)],tokenize=False,add_generation_prompt=True,enable_thinking=False) for p in prompts]
        inputs=tok(chats,return_tensors='pt',padding=True).to(model.device)
        with torch.inference_mode():
            outputs=model.generate(**inputs,do_sample=False,max_new_tokens=64,pad_token_id=tok.pad_token_id)
        with raw.open('a') as f:
            for q,p,out in zip(batch,prompts,outputs):
                gen=out[inputs.input_ids.shape[1]:]
                ids=gen.tolist(); eos=tok.eos_token_id
                n=ids.index(eos)+1 if eos in ids else len(ids)
                row=dict(qid=q['qid'],condition=condition,prompt=p,response=tok.decode(gen,skip_special_tokens=True).strip(),new_tokens=n,truncated=(eos not in ids),timestamp=time.time())
                f.write(json.dumps(row,ensure_ascii=False)+'\n'); f.flush(); os.fsync(f.fileno())
                print(json.dumps(row,ensure_ascii=False),flush=True)
        print('PROGRESS',condition,i+len(batch),'elapsed',round(time.time()-start),flush=True)
meta['elapsed_seconds']=time.time()-start
(root/'metadata.json').write_text(json.dumps(meta,indent=2))
print('DONE',len(raw.read_text().splitlines()),flush=True)
