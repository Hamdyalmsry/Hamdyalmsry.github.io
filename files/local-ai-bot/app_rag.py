# -*- coding: utf-8 -*-
"""شات بوت محلي: بحث في ملف بيانات الشركة — من غير إنترنت ومن غير API."""
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from importlib import import_module
rag = import_module("rag")

PAGE = """<!doctype html><html dir="rtl"><meta charset="utf-8"><title>شات بوت الشركة</title>
<body style="font-family:sans-serif;background:#132B4F;color:#fff;padding:30px;max-width:800px">
<h2 style="color:#FFC83D">شات بوت الشركة — شغال على الجهاز</h2>
<input id="q" style="width:70%;padding:10px;font-size:16px" placeholder="اكتب سؤالك">
<button onclick="ask()" style="padding:10px 20px;background:#FFC83D;border:0;font-weight:bold">اسأل</button>
<div id="a" style="margin-top:20px;white-space:pre-wrap;font-size:18px"></div>
<div id="src" style="margin-top:12px;color:#FFC83D;font-size:13px"></div>
<script>async function ask(){const q=document.getElementById('q').value;
document.getElementById('a').textContent='...';document.getElementById('src').textContent='';
const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({q})});
const j=await r.json();document.getElementById('a').textContent=j.a;
document.getElementById('src').textContent='المصدر: '+j.src+' | درجة التطابق: '+j.score;}</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
        self.wfile.write(PAGE.encode())
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        d, s = rag.search(body["q"])
        if d is None:
            a, src = "مش موجود في بيانات الشركة.", "—"
        else:
            a, src = d["a"], d["q"]
        out = json.dumps({"a": a, "src": src, "score": round(s, 2)}, ensure_ascii=False)
        self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8"); self.end_headers()
        self.wfile.write(out.encode())
    def log_message(self, *a): pass

print("افتح http://localhost:8000")
HTTPServer(("127.0.0.1", 8000), H).serve_forever()
