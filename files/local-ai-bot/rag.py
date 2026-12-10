# -*- coding: utf-8 -*-
"""بحث محلي في ملف بيانات الشركة — من غير إنترنت ومن غير API.
لو السؤال فيه حاجة مش موجودة في الملف، بيرد: مش موجود في بيانات الشركة."""
import json, math, re, sys

DATA = "data/company_qa.jsonl"
STOP = set("""من في علي على عن الي الى الی هو هي ان انا انت احنا لا ما مع او ثم قد كل بعد قبل عند اللي ده دي
ايه ايه؟ كام مين امتي امتى فين ليه كيف هل بخصوص عايز اعرف عرفه ممكن قولي قوللي لو فيه فين؟ دا دة كده برضه""".split())

def norm(s):
    s = re.sub(r"[\u064B-\u0652\u0640]", "", s)          # تشكيل وتطويل
    s = re.sub(r"[أإآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    s = re.sub(r"[^\w\s]", " ", s)
    return s

def stem(w):
    for p in ("وال", "بال", "كال", "فال", "لل", "ال"):
        if w.startswith(p) and len(w) > len(p) + 2:
            w = w[len(p):]; break
    for suf in ("ات", "ين", "ون", "ها", "هم", "نا", "ي"):
        if w.endswith(suf) and len(w) > len(suf) + 3:
            w = w[:-len(suf)]; break
    return w

def toks(s):
    return [stem(w) for w in norm(s).split() if w and w not in STOP and len(w) > 2 and w not in ("ال", "الي")]

rows = [json.loads(l) for l in open(DATA, encoding="utf-8")]
docs = [{"q": r["messages"][0]["content"], "a": r["messages"][1]["content"],
         "t": set(toks(r["messages"][0]["content"])) | set(toks(r["messages"][1]["content"]))} for r in rows]
N = len(docs); df = {}
for d in docs:
    for t in d["t"]: df[t] = df.get(t, 0) + 1
idf = {t: math.log((N + 1) / (c + 0.5)) for t, c in df.items()}
UNSEEN_IDF = math.log((N + 1) / 0.5)

def search(q, min_cov=0.75):
    qt = toks(q)
    if not qt: return None, 0.0
    best, best_score = None, -1
    for d in docs:
        num = sum(idf.get(t, UNSEEN_IDF) for t in qt if t in d["t"])
        den = sum(idf.get(t, UNSEEN_IDF) for t in qt)
        s = num / den if den else 0
        if s > best_score: best, best_score = d, s
    if best_score < min_cov: return None, best_score
    return best, best_score

def answer(q, min_cov=0.75):
    d, s = search(q, min_cov)
    if d is None: return "مش موجود في بيانات الشركة.", 0.0
    return d["a"], s

if __name__ == "__main__":
    QS = ["مين مدير فرع أسيوط؟", "كام سعر كرتونة الزيت؟", "إيه مواعيد العمل في الشركة؟",
          "إيه سياسة الإرجاع؟", "كام يوم الأجازة السنوية؟",
          "--- برّه الداتا ---", "مين مدير فرع طنطا؟", "كام سعر كرتونة اللبن؟",
          "كام مبيعات فرع طنطا الشهر اللي فات؟"]
    for q in QS:
        if q.startswith("---"): print(q); continue
        a, s = answer(q)
        print(f"[{s:.2f}] {q}\n   -> {a}")
