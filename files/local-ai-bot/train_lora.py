# تدريب LoRA لموديل صغير على بيانات الشركة — بيشتغل على CPU عادي
import json, os, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, get_peft_model, PeftModel

MID   = "HuggingFaceTB/SmolLM2-135M-Instruct"   # الموديل الصغير من Hugging Face
DATA  = "data/company_qa.jsonl"                 # بيانات الشركة (سؤال -> جواب)
OUT   = "smol_lora"                          # مكان حفظ طبقة LoRA
EPOCHS = int(os.environ.get("EPOCHS", 3))       # عدد اللفات على الداتا
LR, ACCUM, MAXLEN = 5e-4, 4, 320

tok = AutoTokenizer.from_pretrained(MID)
base = AutoModelForCausalLM.from_pretrained(MID, dtype=torch.float32)

if os.path.isdir(OUT):                          # لو فيه تدريب سابق، كمّل عليه
    model = PeftModel.from_pretrained(base, OUT, is_trainable=True)
else:
    model = get_peft_model(base, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, bias="none",
              task_type="CAUSAL_LM",
              target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"]))
tr, tot = model.get_nb_trainable_parameters()
print(f"البارامترز اللي بتتدرب: {tr/1e6:.2f}M من أصل {tot/1e6:.1f}M  ({100*tr/tot:.2f}%)")

def encode(ex):
    prompt = tok.apply_chat_template(ex["messages"][:1], add_generation_prompt=True, tokenize=False)
    full   = tok.apply_chat_template(ex["messages"], tokenize=False)
    p_ids  = tok(prompt, add_special_tokens=False)["input_ids"]
    ids    = tok(full, add_special_tokens=False, truncation=True, max_length=MAXLEN)["input_ids"]
    labels = list(ids)
    for i in range(min(len(p_ids), len(ids))):
        labels[i] = -100          # السؤال مش بيتحاسب عليه، الموديل بيتعلم الجواب بس
    return ids, labels

data = [encode(json.loads(l)) for l in open(DATA, encoding="utf-8")]
print("عدد سطور التدريب:", len(data))

opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=LR)
model.train(); t0 = time.time(); step = 0; run = 0.0; n = 0
for ep in range(EPOCHS):
    for ids, labels in data:
        out = model(input_ids=torch.tensor([ids]), labels=torch.tensor([labels]))
        (out.loss/ACCUM).backward(); run += out.loss.item(); n += 1
        if n % ACCUM == 0:
            opt.step(); opt.zero_grad(); step += 1
            print(f"لفة {ep+1} | خطوة {step} | الخطأ {run/n:.3f} | {time.time()-t0:.0f}s", flush=True)
            run = 0.0; n = 0
model.save_pretrained(OUT); tok.save_pretrained(OUT)
print(f"التدريب خلص في {time.time()-t0:.0f} ثانية | عدد الخطوات {step}")
