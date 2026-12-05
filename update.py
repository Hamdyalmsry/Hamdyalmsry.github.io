# يقرأ فيدات RSS العامة (القناة + قائمة الكورس) + صفحة القائمة نفسها من غير API key ويحدّث data.json.
# القناة والفيد بترجّع آخر 15 بس، فبنقرأ صفحة قائمة الكورس عشان نلقط كل الحلقات (26) حتى لو الفيد مليان ريلز.
import json,re,urllib.request,xml.etree.ElementTree as ET
CHANNEL="UCJZRe-Xxx8EReQmYX7rvUfQ"
PLAYLIST="PLBkiHF9pgab0"
NS={"a":"http://www.w3.org/2005/Atom","y":"http://www.youtube.com/xml/schemas/2015","m":"http://search.yahoo.com/mrss/"}
AR=str.maketrans("٠١٢٣٤٥٦٧٨٩","0123456789")
SHORT=re.compile(r"#shorts?\b|#ريلز|#reels",re.I)
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0","Accept-Language":"en"})
    return urllib.request.urlopen(req,timeout=30).read()
def entries(url):
    out=[]
    for en in ET.fromstring(get(url)).findall("a:entry",NS):
        d=en.find("m:group/m:description",NS)
        out.append({"vid":en.find("y:videoId",NS).text,
                    "title":(en.find("a:title",NS).text or "").strip(),
                    "published":en.find("a:published",NS).text,
                    "desc":(d.text or "") if d is not None else ""})
    return out
def playlist_page(pid):
    h=get(f"https://www.youtube.com/playlist?list={pid}").decode("utf-8","replace")
    m=re.search(r"var ytInitialData = (\{.*?\});</script>",h,re.S)
    out=[]
    if not m: return out
    def walk(o):
        if isinstance(o,dict):
            if "lockupViewModel" in o:
                lv=o["lockupViewModel"]; cid=lv.get("contentId") or ""
                t=lv.get("metadata",{}).get("lockupMetadataViewModel",{}).get("title",{}) or {}
                if len(cid)==11: out.append({"vid":cid,"title":(t.get("content") or "").strip()})
            for v in o.values(): walk(v)
        elif isinstance(o,list):
            for x in o: walk(x)
    walk(json.loads(m.group(1)))
    return out
def epnum(t):
    m=re.search(r"حلق[ةه]\s*(\d+)",t.translate(AR)); return int(m.group(1)) if m else None

data=json.load(open("data.json",encoding="utf-8"))
vids={v["vid"]:v for v in data["videos"]}

ch=pl=page=[]
try: ch=entries(f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL}")
except Exception as e: print("channel feed failed:",e)
try: pl=entries(f"https://www.youtube.com/feeds/videos.xml?playlist_id={PLAYLIST}")
except Exception as e: print("playlist feed failed:",e)
try: page=playlist_page(PLAYLIST)
except Exception as e: print("playlist page failed:",e)

pl_ids={e["vid"] for e in pl}|{e["vid"] for e in page}
pl_no={e["vid"]:i+1 for i,e in enumerate(sorted(pl,key=lambda e:e["published"]))}
page_no={e["vid"]:i+1 for i,e in enumerate(page)}   # القائمة مرتبة من الأقدم
new=0
for v in ch+pl+page:
    old=vids.get(v["vid"],{})
    rec={"vid":v["vid"],
         "title":(v.get("title") or old.get("title","")).strip(),
         "published":v.get("published") or old.get("published",""),
         "desc":v.get("desc") or old.get("desc","")}
    n=epnum(rec["title"])
    if v["vid"] in pl_ids or n:
        rec["kind"]="ep"; rec["ep"]=n or old.get("ep") or pl_no.get(v["vid"]) or page_no.get(v["vid"])
    elif SHORT.search(rec["desc"]) or SHORT.search(rec["title"]):
        rec["kind"]="short"; rec["ep"]=None
    else:
        rec["kind"]="video"; rec["ep"]=None
    new+=v["vid"] not in vids
    vids[v["vid"]]=rec   # يحدّث العنوان والوصف لو اتغيروا على يوتيوب
for v in vids.values():   # توافق مع أي نسخة قديمة من data.json
    v.setdefault("kind","ep" if v.get("ep") else ("short" if SHORT.search(v.get("desc","")) else "video"))
    v.setdefault("ep",epnum(v.get("title","")) if v["kind"]=="ep" else None)
data["videos"]=sorted(vids.values(),key=lambda v:v.get("published") or "",reverse=True)
json.dump(data,open("data.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
eps=[v for v in data["videos"] if v.get("kind")=="ep"]
print("videos:",len(data["videos"]),"episodes:",len(eps),"new:",new)
