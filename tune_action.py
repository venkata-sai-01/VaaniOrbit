"""Small CPU LoRA experiment on public base weights and synthetic two-button tasks."""
import argparse,json
from pathlib import Path
import torch
from transformers import AutoProcessor, AutoModelForImageTextToText
from peft import LoraConfig, get_peft_model
from action_lab import render

BASE='HuggingFaceTB/SmolVLM-256M-Instruct'
torch.manual_seed(31)
torch.set_num_threads(2)
opts=argparse.ArgumentParser()
opts.add_argument('--steps',type=int,default=32)
opts.add_argument('--output',type=Path,default=Path('Action-1'))
args=opts.parse_args()
assert 1<=args.steps<=100000
processor=AutoProcessor.from_pretrained(BASE)
processor.image_processor.do_image_splitting=False
base=AutoModelForImageTextToText.from_pretrained(BASE,torch_dtype=torch.float32,attn_implementation='eager')
model=get_peft_model(base,LoraConfig(r=8,lora_alpha=16,target_modules=r'.*text_model.*self_attn\.(q_proj|v_proj)',lora_dropout=.05))
model.print_trainable_parameters()
optimizer=torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],lr=.0003)


def sample(i):
    image,meta=render(i)
    options='top or bottom' if i>=100000 else 'left or right'
    question=f"Where is the {meta['target']} button? Answer only {options}."
    msgs=[dict(role='user',content=[dict(type='image'),dict(type='text',text=question)])]
    prompt=processor.apply_chat_template(msgs,add_generation_prompt=True,tokenize=False)
    return processor(text=prompt,images=[image],return_tensors='pt'),meta['answer']


@torch.no_grad()
def evaluate():
    model.eval()
    results=[]
    for i in range(100000,100008):
        features,gold=sample(i)
        tokens=model.generate(**features,max_new_tokens=5,do_sample=False)
        reply=processor.decode(tokens[0,features.input_ids.size(1):],skip_special_tokens=True).strip().lower().rstrip('.')
        results.append(dict(id=i,answer=gold,prediction=reply,correct=reply==gold))
    print('Held-out vertical layouts',sum(r['correct'] for r in results),'/ 8',flush=True)
    return results


before=evaluate()
model.train()
losses=[]
for i in range(args.steps):
    x,answer=sample(i)
    y=processor.tokenizer(answer,add_special_tokens=False,return_tensors='pt').input_ids
    y=torch.cat([y,torch.tensor([[processor.tokenizer.eos_token_id]])],dim=1)
    labels=torch.cat([torch.full_like(x.input_ids,-100),y],dim=1)
    x['input_ids']=torch.cat([x.input_ids,y],dim=1)
    x['attention_mask']=torch.ones_like(x.input_ids)
    optimizer.zero_grad()
    loss=model(**x,labels=labels,use_cache=False).loss
    if not torch.isfinite(loss):raise ValueError('Training diverged')
    loss.backward()
    optimizer.step()
    losses.append(loss.item())
    print('Training step',i+1,'loss',loss.item(),flush=True)
after=evaluate()
model.save_pretrained(args.output,safe_serialization=True)
(args.output/'evaluation.json').write_text(json.dumps(dict(base=BASE,loss=losses,before=before,after=after),indent=2))
