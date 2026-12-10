# شات بوت محلي: الموديل + طبقة LoRA على جهازك، بدون API (التشغيل أوفلاين بعد التحميل الأول للمكتبات والموديل)
import json, torch
from http.server import HTTPServer, BaseHTTPRequestHandler
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

MID, ADAPTER = "HuggingFaceTB/SmolLM2-135M-Instruct", "smol_lora"
tok = AutoTokenizer.from_pretrained(ADAPTER)
model = PeftModel.from_pretrained(AutoModelForCausalLM.from_pretrained(MID, dtype=torch.float32), ADAPTER).eval()

def answer(q):
    ids = tok.apply_chat_template([{"role":"user","content":q}], add_generation_prompt=True,
                                  return_tensors="pt", return_dict=False)
    out = model.generate(ids, max_new_tokens=60, do_sample=True, temperature=0.7, top_p=0.9, repetition_penalty=1.3, pad_token_id=tok.eos_token_id)
    return tok.decode(out[0][ids.shape[1]:], skip_special_tokens=True).strip()

PAGE = """<!doctype html><html dir="rtl"><meta charset="utf-8"><title>شات بوت الشركة</title>
<body style="font-family:sans-serif;background:#132B4F;color:#fff;padding:30px">
<h2 style="color:#FFC83D">شات بوت الشركة — شغال على الجهاز</h2>
<input id="q" style="width:70%;padding:10px;font-size:16px" placeholder="اكتب سؤالك">
<button onclick="ask()" style="padding:10px 20px;background:#FFC83D;border:0;font-weight:bold">اسأل</button>
<div id="a" style="margin-top:20px;white-space:pre-wrap;font-size:18px"></div>
<script>async function ask(){const q=document.getElementById('q').value;
document.getElementById('a').textContent='...';
const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({q})});
document.getElementById('a').textContent=(await r.json()).a;}</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.end_headers()
        self.wfile.write(PAGE.encode())
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        ans = answer(body["q"])
        self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.end_headers()
        self.wfile.write(json.dumps({"a": ans}, ensure_ascii=False).encode())
    def log_message(self, *a): pass

print("افتح http://localhost:8000")
HTTPServer(("127.0.0.1", 8000), H).serve_forever()
