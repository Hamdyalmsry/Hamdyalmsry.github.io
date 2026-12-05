# يقرأ فيدات RSS العامة (قناة + قائمة الكورس) من غير API key ويحدّث data.json. بعدها build.py يعمل الصفحات.
import json,re,urllib.request,xml.etree.ElementTree as ET
CHANNEL="UCJZRe-Xxx8EReQmYX7rvUfQ"
PLAYLIST="PLBkiHF9pgab0"
NS={"a":"http://www.w3.org/2005/Atom","y":"http://www.youtube.com/xml/schemas/2015","m":"http://search.yahoo.com/mrss/"}
AR=str.maketrans("٠١٢٣٤٥٦٧٨٩","0123456789")
def feed(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
    return ET.fromstring(urllib.request.urlopen(req,timeout=30).read())
def entries(url):
    out=[]
    for en in feed(url).findall("a:entry",NS):
        d=en.find("m:group/m:description",NS)
        out.append({"vid":en.find("y:videoId",NS).text,
                    "title":(en.find("a:title",NS).text or "").strip(),
                    "published":en.find("a:published",NS).text,
                    "desc":(d.text or "") if d is not None else ""})
    return out
def epnum(t):
    m=re.search(r"حلق[ةه]\s*(\d+)",t.translate(AR)); return int(m.group(1)) if m else None
SHORT=re.compile(r"#shorts?\b|#ريلز|#reels|#short",re.I)

data=json.load(open("data.json",encoding="utf-8"))
vids={v["vid"]:v for v in data["videos"]}
for v in vids.values():   # توافق مع النسخة القديمة من data.json
    v.setdefault("kind","ep" if v.get("ep") else ("short" if SHORT.search(v.get("desc","")) else "video"))
    v.setdefault("ep",epnum(v["title"]) if v["kind"]=="ep" else None)

# قائمة الكورس: كل اللي فيها حلقة، وترتيبها بيدي رقم للحلقة لو الرقم مش مكتوب في العنوان
pl=[]
try:
    pl=entries(f"https://www.youtube.com/feeds/videos.xml?playlist_id={PLAYLIST}")
except Exception as e:
    print("playlist feed failed:",e)
pl_ids={e["vid"] for e in pl}
pl_no={e["vid"]:i+1 for i,e in enumerate(sorted(pl,key=lambda e:e["published"]))}

new=0
try:
    ch=entries(f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL}")
except Exception as e:
    print("channel feed failed:",e); ch=[]
for v in ch:
    n=epnum(v["title"])
    if v["vid"] in pl_ids:
        v["kind"]="ep"; v["ep"]=n or pl_no.get(v["vid"])
    elif SHORT.search(v["desc"]) or SHORT.search(v["title"]):
        v["kind"]="short"; v["ep"]=None
    else:
        v["kind"]="video"; v["ep"]=None
    new+=v["vid"] not in vids
    vids[v["vid"]]=v   # يحدّث العنوان والوصف لو اتغيروا على يوتيوب
data["videos"]=sorted(vids.values(),key=lambda v:v["published"],reverse=True)
json.dump(data,open("data.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
eps=[v for v in data["videos"] if v.get("kind")=="ep"]
print("videos:",len(data["videos"]),"episodes:",len(eps),"new:",new)
