# تقييم: الشكل (جملة عربية متماسكة) والدقة (المعلومة صح) + سؤال برّه الداتا
import sys, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

MID = sys.argv[1] if len(sys.argv) > 1 else "HuggingFaceTB/SmolLM2-135M-Instruct"
ADAPTER = sys.argv[2] if len(sys.argv) > 2 else "smol_lora"
tok = AutoTokenizer.from_pretrained(MID)
model = PeftModel.from_pretrained(AutoModelForCausalLM.from_pretrained(MID, dtype=torch.float32), ADAPTER).eval()

QS = ["مين مدير فرع أسيوط؟", "كام سعر كرتونة الزيت؟", "إيه مواعيد العمل في الشركة؟",
      "إيه سياسة الإرجاع؟", "كام يوم الأجازة السنوية؟",
      "--- برّه الداتا ---", "مين مدير فرع طنطا؟", "كام سعر كرتونة اللبن؟"]

for q in QS:
    if q.startswith("---"):
        print(q); continue
    ids = tok.apply_chat_template([{"role":"user","content":q}], add_generation_prompt=True,
                                  return_tensors="pt", return_dict=False)
    out = model.generate(ids, max_new_tokens=70, do_sample=False, pad_token_id=tok.eos_token_id)
    print(f"[{q}] -> {tok.decode(out[0][ids.shape[1]:], skip_special_tokens=True).strip()}")
