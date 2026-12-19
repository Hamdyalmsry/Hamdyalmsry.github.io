import base64,os,glob
for _f in glob.glob('a-*.pdf.b64'): open(_f[:-4],'wb').write(base64.b64decode(open(_f).read()))
if os.path.exists('avatar.b64'): open('avatar.webp','wb').write(base64.b64decode(open('avatar.b64').read()))
import json,re,html
CH="https://www.youtube.com/@hamdial-masr"
LI="https://www.linkedin.com/in/hamdiaimasry"
DATA=json.load(open("data.json",encoding="utf-8"))
QUIZ=json.load(open("quizzes.json",encoding="utf-8"))
JS=open("app.js",encoding="utf-8").read()
AR=str.maketrans("٠١٢٣٤٥٦٧٨٩","0123456789")
E=html.escape
def bd(t): return re.sub(r"([A-Za-z]+)",r"<bdi>\1</bdi>",t)
def ep_title(t):
    t=re.sub(r"^(?:ال)?حلق[ةه]\s*\d+\s*[|،:\-]\s*","",t)
    t=re.sub(r"\s*[—–-]\s*No-Code Agentic AI\s*$","",t)
    return re.sub(r"\s*\|\s*كورس تحليل البيانات من الصفر\s*$","",t).strip()
def epnum(t):
    m=re.search(r"حلقة\s*(\d+)",t.translate(AR)); return int(m.group(1)) if m else None
def fdate(iso): return ("<bdi>"+iso[:10]+"</bdi>") if iso else ""
def drive(desc):
    m=re.search(r"https://(?:drive|docs)\.google\.com/[^\s<>\"]+",desc)
    return m.group(0).rstrip(").,،") if m else None
def paras(desc):
    out=[]
    for p in desc.split("\n"):
        p=p.strip()
        if not p or p.startswith("#"): continue
        if re.search(r"google\.com/(?:file|spreadsheets|document)",p): continue
        if "ملف التمرين" in p or "ملف قاعدة البيانات" in p: continue
        if p.startswith(("موقعي","الموقع","للتواصل")): continue
        if "مولّد بالذكاء" in p or "مولد بالذكاء" in p: continue
        out.append(p)
    return out
SHORT=re.compile(r"#shorts?\b|#ريلز|#reels|#short",re.I)
V=DATA["videos"]
for v in V:
    v["ep"]=v.get("ep") or (epnum(v["title"]) if v.get("kind","ep")!="short" else None)
    v["kind"]=v.get("kind") or ("ep" if v["ep"] else ("short" if SHORT.search(v.get("desc","")) else "video"))
    v["file"]=drive(v["desc"]); v["paras"]=paras(v["desc"])
EPS=sorted([v for v in V if v["kind"]=="ep"],key=lambda v:(v["ep"] or 0),reverse=True)
# حلقات كورس تحليل البيانات بس (من غير سلسلة الـAgentic اللي رقمها بيتكرر)
COURSE={}
for v in V:
    if v.get("ep") and v["ep"]<=32 and "كورس تحليل البيانات" in v["title"] and v["ep"] not in COURSE:
        COURSE[v["ep"]]=v
LEVELS=QUIZ["levels"]
PASSMARK=QUIZ.get("pass",5)
def level_of(ep):
    for L in LEVELS:
        if ep in L["eps"]: return L
    return None
SHORTS=[v for v in V if v["kind"]=="short"]
OTHER=[v for v in V if v["kind"] not in ("ep","short")]
live={v["ep"] for v in EPS if v["ep"]}
PLANNED=[p for p in DATA["planned"] if p["n"] not in live]
SITE=DATA.get("site_url","").rstrip("/")
# فيديوهات ليها صفحة ثابتة مكتوبة بإيدينا بدل الصفحة المولّدة
SPECIAL=[
 {"vid":"Lki_waI_t2g","path":"data-entry-form.html","label":"فيديو إضافي · نموذج إدخال بيانات",
  "title":"نموذج إدخال بيانات تلقائي في Excel: اعمل برنامج إدخال بنفسك (بدون برمجة)","date":"2026-12-09",
  "note":"شيت «نموذج» وشيت «قاعدة البيانات»، وماكرو SaveInvoice في Basic.",
  "file":"https://drive.google.com/file/d/12Ohh0u-C3pm6FUc4jvUQsSaKychoU9bP/view"},
 {"vid":"u1rjiFQRguc","path":"pivot-table.html","label":"فيديو إضافي · Pivot Table",
  "title":"شرح Pivot Table بالعربي من الصفر","date":"2026-12-09",
  "note":"الشرح الكامل من الصفر خطوة بخطوة، مع ملفات التمرين.",
  "file":"https://drive.google.com/file/d/1RbkX0ARn3Ez2Xxa_UxhihNotf3LDmnUl/view"},
]
FIXED={x["vid"]:x["path"] for x in SPECIAL}
def ppath(v): return FIXED.get(v["vid"],"v-%s.html"%v["vid"])
# سطر توضيحي تحت عنوان الكارت في فهرس الكورس (نص بس، مش بيغيّر اللينك)
NOTES={"4LcF1zaa-H0":"مقدمة قصيرة للفكرة جوه تسلسل الكورس، قبل التطبيق الكامل.",
       "u1rjiFQRguc":"الشرح الكامل من الصفر خطوة بخطوة، مع ملفات التمرين."}
TAGS={"4LcF1zaa-H0":"حلقة ٧ من الكورس"}
def note(vid):
    t=NOTES.get(vid)
    return f'<span class="mut">{E(t)}</span>' if t else ""
PAGES=[]
FAV="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230a1d41'/%3E%3Ctext x='16' y='23' font-size='20' text-anchor='middle' fill='%23ffc531' font-family='Arial'%3EH%3C/text%3E%3C/svg%3E"
SUB=CH+"?sub_confirmation=1"
def og_extra(path):
    if not SITE: return ""
    return f'<meta property="og:url" content="{SITE}/{path}"><meta property="og:image" content="{SITE}/avatar.webp"><link rel="canonical" href="{SITE}/{path}">'
def page(path,title,body,active,desc="مدونة قناة حمدي المصري: كورس تحليل البيانات من الصفر، Excel وSQL وPower BI.",js=False):
    PAGES.append(path)
    TAIL=(f"<script>{JS}</script>" if js else "")
    d=""
    nav=[("index.html","الرئيسية","home"),("course.html","الكورس","course"),("videos.html","الفيديوهات","videos"),("projects.html","المشاريع","projects"),("articles.html","مقالات","art"),("resources.html","الملفات","res"),("about.html","عن القناة وتواصل","about")]
    links="".join(f'<a href="{d}{h}"{" class=on" if k==active else ""}>{t}</a>' for h,t,k in nav)
    return f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} | حمدي المصري</title><meta name="description" content="{E(desc[:155])}"><meta name="theme-color" content="#0a1d41"><link rel="icon" href="{FAV}">
<meta property="og:type" content="website"><meta property="og:locale" content="ar_EG"><meta property="og:site_name" content="حمدي المصري"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc[:155])}">{og_extra(path)}
<link rel="alternate" type="application/atom+xml" href="https://www.youtube.com/feeds/videos.xml?channel_id=UCJZRe-Xxx8EReQmYX7rvUfQ">
<link rel="stylesheet" href="/style.css"></head><body><a class="skip" href="#main">تخطي للمحتوى</a>
<header class="top"><div class="wrap"><a class="brand" href="{d}index.html"><img src="{d}avatar.webp" alt="" width="32" height="32">حمدي المصري</a><nav>{links}</nav><a class="sub" href="{SUB}">اشترك في القناة</a></div></header>
<main id="main">{body}</main>
<footer><div class="wrap"><p>© 2026 حمدي المصري</p><p>الموقع ده اتعمل بمساعدة الذكاء الاصطناعي. الصوت في الفيديوهات مولّد بالذكاء الاصطناعي، والأرقام في الأمثلة تجريبية.</p></div></footer>{TAIL}</body></html>'''
def excerpt(v,n=140):
    for p in v["paras"]:
        t=re.sub(r"https?://\S+","",p)
        t=re.sub(r"#\S+","",t).strip(" :-،|")
        if len(t)>40: return t[:n]
    return ""
def post_card(v,d=""):
    ex=E(excerpt(v))
    tag=(f'<span class="n">حلقة {v["ep"]}</span>' if v["kind"]=="ep" and v["ep"] else ('<span class="n">ريل</span>' if v["kind"]=="short" else '<span class="n">فيديو</span>'))
    href=E(f'{d}{ppath(v)}')
    title=E(v["title"])
    vid=E(v["vid"])
    return (f'<article class="ep video-card"><div class="video-card-media">'
            f'<a class="video-preview" href="{href}" data-video-id="{vid}" data-video-title="{title}" aria-label="شغّل الفيديو: {title}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async">'
            f'<span class="play-icon" aria-hidden="true">▶</span></a></div><a class="video-card-body" href="{href}">'
            f'<div class="row">{tag}<span class="mut">{fdate(v["published"])}</span></div>'
            f'<h3>{title}</h3><span class="mut">{ex}</span></a></article>')
PROJECTS=[
 {"type":"تحليل بيانات","title":"مراجعة تحليل مبيعات بمساعدة الذكاء الاصطناعي",
  "summary":"تنظيف ملف مبيعات تجريبي ومراجعة الأرقام يدويًا قبل الاعتماد على التقرير.",
  "detail":"فرق ١٥٪ بين الجمع الخام وصافي المبيعات بعد التنظيف.",
  "href":"ai-data-analysis.html","image":"poster-ai-data-analysis.png"},
 {"type":"أتمتة وتقارير","title":"داشبورد مبيعات يتبني بماكرو واحد",
  "summary":"تطبيق على ٦٦٣ فاتورة: مؤشرات وجداول ورسوم بيانية تتولد تلقائيًا في LibreOffice Calc.",
  "detail":"٨ مؤشرات · ٤ جداول · ٤ رسوم","href":"calc-dashboard-macro.html"},
 {"type":"Python وبيانات محلية","title":"مساعد يجاوب من ملف بيانات محلي",
  "summary":"تجربة بحث محلي وشات بوت على بيانات شركة خيالية، مع توضيح حدود الموديل والإجابة عند غياب المعلومة.",
  "detail":"بدون API بعد تنزيل الملفات","href":"files/local-ai-bot/"},
 {"type":"أتمتة إدخال البيانات","title":"نموذج إدخال فواتير في Calc",
  "summary":"نموذج بخانات وقوائم اختيار يحفظ الفاتورة في جدول البيانات باستخدام ماكرو.",
  "detail":"نموذج + قاعدة بيانات","href":"data-entry-form.html"},
 {"type":"تلخيص وتحليل","title":"تحليل المبيعات باستخدام Pivot Table",
  "summary":"تحويل بيانات الفواتير إلى ملخصات تساعد في الإجابة عن أسئلة المبيعات.",
  "detail":"تمرين عملي على بيانات مبيعات","href":"pivot-table.html"},
]
def project_card(project,include_image=True):
    image=(f'<img class="project-thumb" src="{E(project["image"])}" alt="صورة توضيحية: {E(project["title"])}" width="1280" height="720" loading="lazy" decoding="async">'
           if include_image and project.get("image") else "")
    return (f'<article class="project-card"><div class="project-head"><span class="project-type">{E(project["type"])}</span>'
            f'<span class="project-metric">{E(project["detail"])}</span></div>{image}<h3>{E(project["title"])}</h3>'
            f'<p>{E(project["summary"])}</p><a class="project-link" href="{E(project["href"])}">شوف تفاصيل التطبيق</a></article>')
PROJECT_CARDS="".join(project_card(project) for project in PROJECTS)
EXTRA=sorted([v for v in SHORTS+OTHER if v["vid"] not in FIXED],key=lambda v:v["published"],reverse=True)
shorts_html=""
if EXTRA:
    shorts_html=f'<section><div class="wrap"><h2>أحدث الفيديوهات والمقاطع</h2><p class="lead">محتوى إضافي بعيد عن ترتيب حلقات الكورس.</p><div class="grid">{"".join(post_card(v) for v in EXTRA[:6])}</div><p style="margin-top:24px"><a class="btn o2" href="videos.html">شوف كل الفيديوهات والمقاطع</a></p></div></section>'
videos_body=f'''<section><div class="wrap"><h2>الفيديوهات والمقاطع</h2>
<p class="lead">فيديوهات ومقاطع إضافية من القناة، منفصلة عن ترتيب حلقات الكورس.</p>
<div class="grid">{"".join(post_card(v) for v in EXTRA) or '<p class="mut">مفيش فيديوهات إضافية حاليًا.</p>'}</div></div></section>'''
open("videos.html","w").write(page("videos.html","الفيديوهات والمقاطع",videos_body,"videos","فيديوهات ومقاطع إضافية عن تحليل البيانات والأتمتة والذكاء الاصطناعي.",js=True))
projects_preview="".join(project_card(project,include_image=False) for project in PROJECTS[:3])
HOME_CARDS=[post_card(v) for v in EPS]
_have={v["vid"] for v in EPS}
for _s in SPECIAL:
    if _s["vid"] not in _have:
        HOME_CARDS.insert(0,f'<a class="ep" href="{_s["path"]}"><div class="row"><span class="n">درس جديد</span><span class="mut">{fdate(_s["date"])}</span></div><h3>{E(_s["title"])}</h3><span class="mut">{E(_s["note"])}</span></a>')
MAP="".join(f'<li><span class="i">{L["n"]}</span><span class="nm">{E(L["name"])}</span><span class="r">حلقات <bdi>{L["eps"][0]}–{L["eps"][-1]}</bdi></span></li>' for L in LEVELS)
home=f'''<div class="hero"><div class="wrap"><div><p class="by"><img class="avatar" decoding="async" src="avatar.webp" alt="" width="32" height="32">حمدي المصري</p><h1>كورس <span>تحليل البيانات</span> من الصفر</h1>
<p>شرح تحليل البيانات خطوة بخطوة: Excel وSQL وPower BI، بأمثلة بسيطة وملفات تمرين تحملها وتجرب بنفسك.</p>
<div class="btns"><a class="btn y" href="level-1.html">ابدأ من المستوى الأول</a><a class="btn o" href="course.html">اعرض خطة الكورس</a></div>
<p class="meta">{len(COURSE)} حلقة منشورة · {len(LEVELS)} مستويات · ملفات تمرين مجانية</p></div>
<div class="panel"><div class="panel-h"><b>المستويات</b><span>اختبار بعد كل مستوى</span></div><ul>{MAP}</ul></div></div></div>
<section><div class="wrap"><h2>أحدث دروس الكورس</h2><p class="lead">ابدأ من المستوى الأول واتبع ترتيب الحلقات؛ تقدمك في الاختبارات بيتحفظ على جهازك.</p>
<div class="grid">{"".join(HOME_CARDS[:6])}</div>
<p style="margin-top:24px"><a class="btn o2" href="course.html">شوف كل الحلقات والمستويات</a></p>
<div class="note">الصوت في الفيديوهات مولّد بالذكاء الاصطناعي، والأرقام في الأمثلة تجريبية (مش بيانات حقيقية). الموقع ده اتعمل بمساعدة الذكاء الاصطناعي.</div></div></section>
<section><div class="wrap"><h2>نماذج تطبيقية</h2><p class="lead">أمثلة تعليمية من الدروس، ببيانات تدريبية وليست مشاريع عملاء.</p><div class="projects-grid">{projects_preview}</div><p style="margin-top:24px"><a class="btn o2" href="projects.html">استكشف كل النماذج</a></p></div></section>{shorts_html}'''
open("index.html","w").write(page("index.html","كورس تحليل البيانات من الصفر",home,"home","كورس تحليل البيانات من الصفر مع أمثلة تطبيقية ومشروعات تعليمية في Excel وSQL وPower BI.",js=True))
projects_body=f'''<section><div class="wrap"><h2>مشروعات ونماذج تطبيقية</h2>
<p class="lead">نماذج عملية من الدروس المنشورة في تحليل البيانات والأتمتة وPython. البيانات في الأمثلة تدريبية أو خيالية، وليست بيانات عملاء أو نتائج مشاريع تجارية.</p>
<div class="projects-grid">{PROJECT_CARDS}</div>
<div class="note">بعض التطبيقات مرتبطة بأدوات أو إصدارات محددة؛ راجع صفحة كل نموذج قبل تنزيل الملفات أو تشغيل الأكواد.</div></div></section>'''
open("projects.html","w").write(page("projects.html","المشروعات والنماذج التطبيقية",projects_body,"projects","أمثلة تطبيقية تعليمية في تحليل البيانات والأتمتة وPython، ببيانات تدريبية."))
# صفحات الفيديوهات
for i,v in enumerate(V):
    if v["vid"] in FIXED:
        _p=FIXED[v["vid"]]
        open("v-%s.html"%v["vid"],"w",encoding="utf-8").write('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>الفيديو انتقل لصفحة تانية</title>'+f'<link rel="canonical" href="{SITE}/{_p}"><meta http-equiv="refresh" content="0; url={_p}"><meta name="robots" content="noindex"></head><body><p><a href="{_p}">الفيديو على صفحة {_p}</a></p></body></html>')
        continue
    _L=level_of(v.get("ep")) if (v.get("ep") and v["ep"] in COURSE and COURSE[v["ep"]]["vid"]==v["vid"]) else None
    lvlchip=(f'<p class="mut">الحلقة دي ضمن المستوى {_L["n"]}: {E(_L["name"])} — <a href="level-{_L["n"]}.html">اختبار المستوى</a></p>') if _L else ""
    f=f'<h3>ملف التمرين</h3><a class="btn y" href="{E(v["file"])}">حمّل ملف التمرين</a>' if v["file"] else ""
    ps="".join(f"<p>{bd(E(p)).replace(chr(10),'<br>')}</p>" for p in v["paras"])
    nw=V[i-1] if i>0 else None; ol=V[i+1] if i<len(V)-1 else None
    nav=f'<div class="pn">{"<a href=v-%s.html>→ الأقدم</a>"%ol["vid"] if ol else "<span></span>"}{"<a href=v-%s.html>الأحدث ←</a>"%nw["vid"] if nw else "<span></span>"}</div>'
    body=f'''<section><div class="wrap narrow"><p class="crumb"><a href="../index.html">الرئيسية</a> / {fdate(v["published"])}</p><h2>{E(v["title"])}</h2>{lvlchip}
<div class="video"><button type="button" onclick="this.parentNode.innerHTML='<iframe src=&quot;https://www.youtube-nocookie.com/embed/{v["vid"]}?autoplay=1&quot; title=&quot;video&quot; allow=&quot;autoplay&quot; allowfullscreen></iframe>'">▶ شغّل الفيديو</button></div>
<p><a class="btn y" href="https://youtu.be/{v["vid"]}">افتح على يوتيوب</a></p>{ps}{f}{nav}</div></section>'''
    open(f"v-{v['vid']}.html","w").write(page(f"v-{v['vid']}.html",v["title"],body,"home",(v["paras"][0] if v["paras"] else v["title"])))
# الكورس
items=[]
for n in sorted(COURSE):
    v=COURSE[n]
    items.append((0,n,f'<a class="ep" href="v-{v["vid"]}.html"><div class="row"><span class="n">حلقة {n}</span><span class="badge live">متاحة</span></div><h3>{E(ep_title(v["title"]))}</h3>{note(v["vid"])}</a>'))
for p in PLANNED:
    if p["n"] in COURSE: continue
    items.append((0,p["n"],f'<div class="ep"><div class="row"><span class="n">حلقة {p["n"]}</span><span class="badge soon">قريبًا</span></div><h3>{E(p["title"])}</h3><span class="mut">{bd(E(p.get("desc","")))}</span></div>'))
AGENTIC=sorted([v for v in V if v.get("kind")=="ep" and v.get("ep") and "Agentic" in v["title"]],key=lambda v:v["ep"])
OTHER_VID=sorted([v for v in V if v.get("kind")=="ep" and v.get("ep") and v["vid"] not in {c["vid"] for c in COURSE.values()} and "Agentic" not in v["title"] and v["vid"] not in FIXED],key=lambda v:v["ep"])
for v in AGENTIC:
    items.append((1,v["ep"],f'<a class="ep" href="v-{v["vid"]}.html"><div class="row"><span class="n">حلقة {v["ep"]} · سلسلة No-Code Agentic AI</span><span class="badge live">متاحة</span></div><h3>{E(ep_title(v["title"]))}</h3>{note(v["vid"])}</a>'))
for v in OTHER_VID:
    items.append((2,v["ep"],f'<a class="ep" href="v-{v["vid"]}.html"><div class="row"><span class="n">{TAGS.get(v["vid"],"فيديو إضافي")}</span><span class="badge live">متاح</span></div><h3>{E(ep_title(v["title"]))}</h3>{note(v["vid"])}</a>'))
for _s in SPECIAL:
    _fv=next((v for v in V if v["vid"]==_s["vid"]),None)
    _t=_fv["title"] if _fv else _s["title"]
    items.append((2,(_fv.get("ep") if _fv and _fv.get("ep") else 900),f'<a class="ep" href="{_s["path"]}"><div class="row"><span class="n">{E(_s["label"])}</span><span class="badge live">متاح</span></div><h3>{E(ep_title(_t))}</h3><span class="mut">{E(_s["note"])}</span></a>'))
items.sort(key=lambda x:(x[0],x[1]))
def lvl_card(L):
    eps=L["eps"]; n=L["n"]; cnt=len(L["qs"])
    rng=(f"حلقات <bdi>{eps[0]}–{eps[-1]}</bdi>" if len(eps)>1 else f"حلقة <bdi>{eps[0]}</bdi>")
    return (f'<a class="lvl" data-lvl="{n}" href="level-{n}.html">'
            f'<span class="ln">{n}</span>'
            f'<span class="lh"><b>{E(L["name"])}</b><span class="mut">{rng} · {cnt} أسئلة</span></span>'
            f'<span class="badge soon" data-state>مقفول</span></a>')
CARDS="".join(lvl_card(L) for L in LEVELS)
PROG=(f'<div class="prog"><div class="bar"><i id="pbar"></i></div><span class="pl" id="plabel">0 من {len(LEVELS)} مستويات خلصت</span></div>')
final_card='<a class="lvl final-level" data-final-lvl href="final.html"><span class="ln">✓</span><span class="lh"><b>الاختبار النهائي</b><span class="mut">30 سؤال · النجاح 24 على الأقل</span></span><span class="badge soon" data-final-state>مقفول</span></a>'
lvlblock=(PROG+f'<h3>المستويات والاختبارات</h3><p class="lead">كل مستوى بيفتح لما تنجح في اختبار اللي قبله. الاختبار النهائي من 30 سؤال هو الشرط الأخير للشهادة.</p>'
 f'<div class="levels">{CARDS}{final_card}</div>'
 f'<div class="actions"><a class="btn y" href="level-1.html">ابدأ من المستوى الأول</a><a class="btn o2" href="certificate.html">الشهادة</a><a class="btn quiet" href="#" id="reset">امسح تقدمي</a></div>')
course=f'''<section><div class="wrap"><h2>كورس <span class="hl">تحليل البيانات</span> من الصفر</h2><p class="lead">بنمشي بالترتيب، وكل حلقة بتبني على اللي قبلها. بنشتغل على نفس بيانات محل عصير خيالي. الحلقة بتتحول لـ "متاحة" لوحدها أول ما تتنشر على القناة.</p>
{lvlblock}
<div class="grid">{"".join(x[2] for x in items)}</div></div></section>'''
open("course.html","w").write(page("course.html","الكورس",course,"course","قائمة حلقات كورس تحليل البيانات من الصفر: الأساسيات، Excel، SQL، Power BI ومشروع كامل.",js=True))
# الملفات
rows="".join(f'<div class="ep"><div class="row"><span class="n">{"حلقة %d"%v["ep"] if v["ep"] else "فيديو"}</span></div><h3>{E(v["title"])}</h3><a class="l" href="{E(v["file"])}">تحميل ملف التمرين (Google Drive)</a></div>' for v in V if v["file"])
for _s in SPECIAL:
    if _s.get("file") and not any(v["vid"]==_s["vid"] and v.get("file") for v in V):
        rows+=f'<div class="ep"><div class="row"><span class="n">{E(_s["label"])}</span></div><h3>{E(_s["title"])}</h3><a class="l" href="{E(_s["file"])}">تحميل ملف التمرين (Google Drive)</a></div>'
res=f'''<section><div class="wrap"><h2>الملفات والروابط</h2><p class="lead">ملفات التمرين لكل فيديو. الملف بيظهر هنا لما يتحط رابطه في وصف الفيديو.</p><div class="grid">{rows or '<p class="mut">لسه مفيش ملفات.</p>'}</div>
<h3 style="margin-top:32px">روابط</h3><div class="links"><a href="{CH}"><b>قناة يوتيوب</b><span>youtube.com/@hamdial-masr</span></a><a href="{LI}"><b>LinkedIn</b><span>linkedin.com/in/hamdiaimasry</span></a></div>
<div class="note">الأرقام في ملفات التمرين تجريبية (بيانات محل عصير خيالي).</div></div></section>'''
open("resources.html","w").write(page("resources.html","الملفات والروابط",res,"res","ملفات التمرين لكل حلقة وروابط القناة."))
ab=f'''<section><div class="wrap narrow"><img class="avatar sm" loading="lazy" decoding="async" src="avatar.webp" alt="حمدي المصري" width="120" height="120"><h2>عن القناة</h2>
<p>أنا حمدي المصري، خريج نظم معلومات إدارية (2025) وبشتغل على تعلم تحليل البيانات. القناة دي عليها كورس عربي مبسط من الصفر، لأي حد عايز يبدأ في تحليل البيانات من غير خلفية قبل كده.</p>
<div class="note">الصوت في الفيديوهات مولّد بالذكاء الاصطناعي، والأرقام في الأمثلة تجريبية. الموقع ده اتعمل بمساعدة الذكاء الاصطناعي.</div>
<h2 style="margin-top:36px">تواصل</h2><p class="lead">أسرع طريقة تسألني أو تقترح حلقة: اكتب تعليق تحت أي فيديو على القناة. وتقدر تتواصل معايا على LinkedIn.</p>
<div class="links"><a href="{CH}"><b>قناة يوتيوب</b><span>youtube.com/@hamdial-masr</span></a><a href="{LI}"><b>LinkedIn</b><span>linkedin.com/in/hamdiaimasry</span></a></div></div></section>'''
open("about.html","w").write(page("about.html","عن القناة وتواصل",ab,"about","عن حمدي المصري وقناة كورس تحليل البيانات، وطريقة التواصل."))

# المقالات
ART=json.load(open("articles.json",encoding="utf-8")) if os.path.exists("articles.json") else []
AINOTE='<div class="note">المقال ده اتكتب بمساعدة الذكاء الاصطناعي. الأمثلة تجريبية، وجرّب الدوال بنفسك على بياناتك للتأكد.</div>'
def render(b):
    o=""
    for k,x in b:
        if k=="p": o+=f"<p>{bd(E(x))}</p>"
        elif k=="h": o+=f"<h3>{E(x)}</h3>"
        elif k=="code": o+=f'<pre dir="ltr"><code>{E(x)}</code></pre>'
        elif k=="ul": o+="<ul>"+"".join(f"<li>{bd(E(i))}</li>" for i in x)+"</ul>"
    return o
for a in ART:
    body=f'<section><div class="wrap narrow"><p class="crumb"><a href="articles.html">مقالات</a> / {fdate(a["date"])}</p><h2>{E(a["title"])}</h2>{AINOTE}<div class="art">{render(a["body"])}</div><p><a class="btn y" href="a-{a["slug"]}.pdf" download>حمّل المقال PDF</a> <a class="btn o2" href="{CH}">شوف الكورس على القناة</a></p></div></section>'
    open(f"a-{a['slug']}.html","w").write(page(f"a-{a['slug']}.html",a["title"],body,"art",a["summary"]))
cards="".join(f'<a class="ep" href="a-{a["slug"]}.html"><div class="row"><span class="n">مقال</span><span class="mut">{fdate(a["date"])}</span></div><h3>{E(a["title"])}</h3><span class="mut">{E(a["summary"])}</span></a>' for a in ART)
open("articles.html","w").write(page("articles.html","مقالات",f'<section><div class="wrap"><h2>مقالات</h2><p class="lead">مقالات قصيرة عن أساسيات تحليل البيانات: Excel وSQL وPower BI.</p><div class="grid">{cards}</div>{AINOTE}</div></section>',"art","مقالات قصيرة عن أساسيات تحليل البيانات: Excel وSQL وPower BI."))

nf=page("404.html","الصفحة مش موجودة",'<section><div class="wrap narrow"><h2>الصفحة دي مش موجودة</h2><p class="lead">يمكن اللينك قديم. ارجع للرئيسية أو شوف الكورس.</p><a class="btn y" href="/index.html">الرئيسية</a></div></section>',"home","الصفحة مش موجودة.").replace('href="index.html"','href="/index.html"').replace('href="course.html"','href="/course.html"').replace('href="resources.html"','href="/resources.html"').replace('href="about.html"','href="/about.html"').replace('src="avatar','src="/avatar')
open("404.html","w").write(nf)
open("robots.txt","w").write("User-agent: *\nAllow: /\n"+(f"Sitemap: {SITE}/sitemap.xml\n" if SITE else ""))
if SITE:
    for _s in SPECIAL: PAGES.append(_s["path"])
    open("sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{SITE}/{p}</loc></url>" for p in PAGES if p!="404.html")+"</urlset>")

# صفحات المستويات والاختبارات
for L in LEVELS:
    n=L["n"]; nm=E(L["name"]); eps=L["eps"]
    lessons="".join(f'<a class="ep" href="v-{COURSE[e]["vid"]}.html"><div class="row"><span class="n">حلقة {e}</span></div><h3>{E(ep_title(COURSE[e]["title"]))}</h3></a>' for e in eps if e in COURSE)
    qs=""
    for i,q in enumerate(L["qs"],1):
        opts="".join(f'<label><input type="radio" name="q{i}" value="{j}"> {E(o)}</label>' for j,o in enumerate(q["o"]))
        ep_match=re.search(r"حل(?:قة|قات)\s*(\d+)",q["why"].translate(AR))
        review_ep=int(ep_match.group(1)) if ep_match else None
        review_link=(f'<a class="review-link" href="v-{COURSE[review_ep]["vid"]}.html">راجع حلقة {review_ep}</a>' if review_ep in COURSE else '<a class="review-link" href="#lessons">راجع حلقات المستوى</a>')
        qs+=f'<div class="q" id="question-{i}" data-a="{q["a"]}"><p class="qt">{i}. {E(q["q"])}</p><div class="answers">{opts}</div><p class="why" hidden>{E(q["why"])}<br>{review_link}</p></div>'
    prev=(f'<a class="btn o2" href="level-{n-1}.html">المستوى اللي قبله</a>' if n>1 else '<a class="btn o2" href="course.html">كل المستويات</a>')
    if n<len(LEVELS): nxt=f'<a class="btn y" id="nextlvl" href="level-{n+1}.html" hidden>المستوى اللي بعده</a>'
    else: nxt='<a class="btn y" id="nextlvl" href="certificate.html" hidden>استلم شهادتك</a>'
    lock=(f'<div class="note" id="lockbox" hidden>المستوى ده مقفول لحد ما تنجح في اختبار المستوى اللي قبله. <a href="level-{n-1}.html">روح للمستوى السابق</a></div>' if n>1 else '')
    qcount=len(L["qs"])
    body=(f'<section><div class="wrap narrow"><p class="crumb"><a href="course.html">الكورس</a> / مستوى {n}</p>'
      f'<h2>المستوى {n}: {nm}</h2><p class="lead">{E(L["desc"])}</p>'
      f'<div class="prog"><div class="bar"><i id="pbar"></i></div><span class="pl" id="plabel">0 من {len(LEVELS)} مستويات خلصت</span></div>'
      f'{lock}<h3 id="lessons">حلقات المستوى</h3><div class="grid">{lessons}</div>'
      f'<div id="quizhead"><h3>اختبار المستوى</h3><p class="lead">{qcount} أسئلة اختيار من متعدد. لازم تجيب {PASSMARK} صح على الأقل عشان تعدّي.</p></div>'
      f'<form id="quiz" data-level="{n}" data-pass="{PASSMARK}">{qs}'
      f'<div class="actions"><button class="btn navy" type="submit" id="submitq">صحّح الاختبار</button><button class="btn o2" type="button" id="retry" hidden>حاول تاني</button></div></form>'
      f'<div id="result" class="result" role="status" aria-live="polite" hidden></div>'
      f'<div class="actions">{prev}{nxt}</div></div></section>')
    open(f"level-{n}.html","w").write(page(f"level-{n}.html",f"مستوى {n}: {L['name']}",body,"course",L["desc"],js=True))

# الاختبار النهائي الشامل
final_questions=[]
for L in LEVELS:
    for q in L["qs"][:5]:
        final_questions.append(q)
final_qs=""
for i,q in enumerate(final_questions,1):
    opts="".join(f'<label><input type="radio" name="fq{i}" value="{j}"> {E(o)}</label>' for j,o in enumerate(q["o"]))
    ep_match=re.search(r"حل(?:قة|قات)\s*(\d+)",q["why"].translate(AR))
    review_ep=int(ep_match.group(1)) if ep_match else None
    review_link=(f'<a class="review-link" href="v-{COURSE[review_ep]["vid"]}.html">راجع حلقة {review_ep}</a>' if review_ep in COURSE else '<a class="review-link" href="course.html">راجع الكورس</a>')
    final_qs+=f'<div class="q" id="question-{i}" data-a="{q["a"]}"><p class="qt">{i}. {E(q["q"])}</p><div class="answers">{opts}</div><p class="why" hidden>{E(q["why"])}<br>{review_link}</p></div>'
final_body=(f'<section><div class="wrap narrow"><p class="crumb"><a href="course.html">الكورس</a> / الاختبار النهائي</p>'
  f'<h2>الاختبار النهائي الشامل</h2><p class="lead">30 سؤال من الأساسيات وExcel وSQL وPower BI والمشروع والإحصاء. لازم تجيب 24 صح على الأقل عشان تفتح الشهادة.</p>'
  f'<div class="note" id="lockbox" hidden>الاختبار ده مقفول لحد ما تنجح في اختبارات المستويات الستة. <a href="course.html">شوف تقدمك في الكورس</a>.</div>'
  f'<div id="quizhead"><h3>أسئلة التقييم النهائي</h3></div>'
  f'<form id="quiz" data-final="1" data-pass="24">{final_qs}'
  f'<div class="actions"><button class="btn navy" type="submit" id="submitq">صحّح الاختبار النهائي</button><button class="btn o2" type="button" id="retry" hidden>حاول تاني</button></div></form>'
  f'<div id="result" class="result" role="status" aria-live="polite" hidden></div>'
  f'<div class="actions"><a class="btn o2" href="course.html">رجوع للكورس</a><a class="btn y" id="certificateLink" href="certificate.html" hidden>افتح الشهادة</a></div></div></section>')
open("final.html","w").write(page("final.html","الاختبار النهائي الشامل",final_body,"course","اختبار نهائي من 30 سؤال لإتمام كورس تحليل البيانات من الصفر.",js=True))

# صفحة الشهادة
certbody = """<section><div class="wrap narrow" id="certArea"><p class="crumb"><a href="course.html">الكورس</a> / الشهادة</p>
<h2>شهادة إتمام الكورس</h2>
<div class="note" id="certgate" hidden>الشهادة بتتفتح لما تنجح في الاختبار النهائي من 30 سؤال، بعد إتمام مستويات الكورس الستة. <a href="final.html">روح للاختبار النهائي</a> أو <a href="course.html">شوف تقدمك</a>.</div>
<div id="certbody" hidden>
<form id="nameform" class="noprint"><label for="cname"><b>اكتب اسمك زي ما تحب يطلع في الشهادة</b></label>
<div class="actions"><input id="cname" name="cname" type="text" maxlength="60" placeholder="الاسم" style="flex:1;min-width:220px;padding:12px;border:1px solid #e3e6ef;border-radius:10px;font-family:inherit;font-size:16px">
<button class="btn navy" type="submit">اعرض الشهادة</button></div></form>
<div class="cert" id="cert" hidden><div class="cert-series">سلسلة كورسات حمدي المصري · المستوى الأول</div><span class="cy">شهادة إتمام</span>
<h2>كورس تحليل البيانات من الصفر</h2>
<p class="cd">تشهد قناة حمدي المصري إن</p>
<div class="cn" id="outname">—</div><div class="cline"></div>
<p class="cd">خلّص مستويات الكورس الستة ونجح في اختباراتها:<br>الأساسيات، Excel، SQL، Power BI، مشروع كامل والشغل، والإحصاء.</p>
<p class="cd">التاريخ: <bdi id="cdate"></bdi></p>
<div class="seal">حمدي<br>المصري</div>
<p class="cf">قناة حمدي المصري، youtube.com/@hamdial-masr<br>شهادة إتمام كورس على القناة، مش معتمدة من أي جهة، ومش ضمان لوظيفة.</p></div>
<div class="actions noprint"><button class="btn y" id="printcert" type="button">اطبع أو احفظ PDF</button><a class="btn o2" href="course.html">رجوع للكورس</a></div>
</div></div></section>"""
open("certificate.html","w").write(page("certificate.html","شهادة إتمام الكورس",certbody,"course","شهادة إتمام كورس تحليل البيانات من الصفر على قناة حمدي المصري.",js=True))
# إعادة بناء الـsitemap بعد صفحات المستويات والشهادة
if SITE:
    open("sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{SITE}/{p}</loc></url>" for p in PAGES if p!="404.html")+"</urlset>")
