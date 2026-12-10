# تدريب موديل عربي صغير (aubmindlab/aragpt2-base) على بيانات الشركة بـ LoRA — على CPU
import json, os, sys, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, get_peft_model, PeftModel

MID, DATA, OUT = "aubmindlab/aragpt2-base", "data/company_qa.jsonl", "ar_lora"
EPOCHS = int(os.environ.get("EPOCHS", 3)); LR = 5e-4
tok = AutoTokenizer.from_pretrained(MID)
base = AutoModelForCausalLM.from_pretrained(MID, dtype=torch.float32)
if os.path.isdir(OUT):
    model = PeftModel.from_pretrained(base, OUT, is_trainable=True)
else:
    model = get_peft_model(base, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, bias="none",
        task_type="CAUSAL_LM", target_modules=["c_attn", "c_proj"]))
tr, tot = model.get_nb_trainable_parameters()
print(f"trainable {tr/1e6:.2f}M / total {tot/1e6:.1f}M ({100*tr/tot:.2f}%)")

def enc(ex):
    p = "س: " + ex["messages"][0]["content"] + "\nج: "
    f = p + ex["messages"][1]["content"] + tok.eos_token
    pi = tok(p)["input_ids"]; ids = tok(f)["input_ids"][:320]
    lab = list(ids)
    for i in range(min(len(pi), len(ids))): lab[i] = -100
    return ids, lab

data = [enc(json.loads(l)) for l in open(DATA, encoding="utf-8")]
print("سطور:", len(data))
opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=LR)
model.train(); t0 = time.time(); run = 0.0
for ep in range(EPOCHS):
    for i, (ids, lab) in enumerate(data, 1):
        out = model(input_ids=torch.tensor([ids]), labels=torch.tensor([lab]))
        out.loss.backward(); opt.step(); opt.zero_grad(); run += out.loss.item()
        if i % 40 == 0:
            print(f"لفة {ep+1} | عينة {i}/{len(data)} | الخطأ {run/40:.2f} | {time.time()-t0:.0f}s", flush=True)
            run = 0.0
model.save_pretrained(OUT); tok.save_pretrained(OUT)
print(f"خلصت في {time.time()-t0:.0f} ثانية")

if "--eval" in sys.argv:
    model.eval()
    for q in ["مين مدير فرع أسيوط؟", "كام سعر كرتونة الزيت؟", "إيه مواعيد العمل في الشركة؟",
              "إيه سياسة الإرجاع؟", "كام يوم الأجازة السنوية؟"]:
        ids = tok("س: " + q + "\nج: ")["input_ids"]
        o = model.generate(torch.tensor([ids]), max_new_tokens=40, do_sample=False,
                           pad_token_id=tok.eos_token_id, repetition_penalty=1.2)
        print(f"[{q}] -> {tok.decode(o[0][len(ids):], skip_special_tokens=True).split('س:')[0].strip()}")
