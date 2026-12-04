# يقرأ فيد RSS العام للقناة (من غير API key) ويضيف أي فيديو جديد في data.json. بعدها build.py يعمل الصفحات.
import json,urllib.request,xml.etree.ElementTree as ET
CHANNEL="UCJZRe-Xxx8EReQmYX7rvUfQ"
NS={"a":"http://www.w3.org/2005/Atom","y":"http://www.youtube.com/xml/schemas/2015","m":"http://search.yahoo.com/mrss/"}
data=json.load(open("data.json",encoding="utf-8"))
vids={v["vid"]:v for v in data["videos"]}
req=urllib.request.Request(f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL}",headers={"User-Agent":"Mozilla/5.0"})
root=ET.fromstring(urllib.request.urlopen(req,timeout=30).read())
new=0
for en in root.findall("a:entry",NS):
    vid=en.find("y:videoId",NS).text
    d=en.find("m:group/m:description",NS)
    v={"vid":vid,"title":en.find("a:title",NS).text.strip(),"published":en.find("a:published",NS).text,"desc":(d.text or "") if d is not None else ""}
    new+=vid not in vids
    vids[vid]=v   # يحدّث العنوان والوصف لو اتغيروا على يوتيوب
data["videos"]=sorted(vids.values(),key=lambda v:v["published"],reverse=True)
json.dump(data,open("data.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("videos:",len(data["videos"]),"new:",new)
