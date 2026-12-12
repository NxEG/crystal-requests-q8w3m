# -*- coding: utf-8 -*-
import json, sys, datetime
from data import TRACKS, ITEMS, BUILDS, ROADMAP
REV = sys.argv[1] if len(sys.argv) > 1 else "1"
WHEN = sys.argv[2] if len(sys.argv) > 2 else ""
TODAY = sys.argv[3] if len(sys.argv) > 3 else ""
rows = json.load(open('/tmp/msgs2.json'))['rows'] + json.load(open('/tmp/msgs3.json'))['rows'] + json.load(open('/tmp/msgs4.json'))['rows'] + json.load(open('/tmp/msgs6.json'))['rows'] + json.load(open('/tmp/msgs7.json'))['rows'] + json.load(open('/tmp/msgs8.json'))['rows'] + json.load(open('/tmp/msgs9.json'))['rows']
def find(sub):
    for mid, t, b in rows:
        if sub in b:
            return mid, t, b
    raise SystemExit("quote not found: " + sub)
MON = {"11": "نوفمبر", "12": "ديسمبر"}
def when(t):
    m, rest = t.split(" ")[0], t.split(" ")[1]
    mm, dd = m.split("-")
    return "%d %s %s" % (int(dd), MON[mm], rest)
NOTE = " بانتظار تجربتك على الجهاز. نجاح فحص الجودة وحده لا يُحسب إنجازا."
out = []
for (iid, tr, title, st, qs, ql, build, op) in ITEMS:
    quotes = []
    for q, n in (zip(qs.split("||"), str(ql).split("||")) if qs else []):
        mid, t, b = find(q)
        i = b.index(q)
        txt = " ".join(b[i:i + int(n)].split())
        if i + int(n) < len(b): txt += " ..."
        quotes.append({"t": txt, "w": when(t), "id": mid})
    if st == "d":  # nothing counts as done until confirmed on his own phone
        st = "t"
        op = (op + NOTE).strip()
    out.append({"id": iid, "tr": tr, "ti": title, "st": st, "q": quotes, "b": build, "o": op})
data = {"tracks": TRACKS, "items": out, "builds": BUILDS, "road": ROADMAP, "rev": REV, "when": WHEN}
js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
html = open('/tmp/reg/tpl.html', encoding='utf-8').read().replace("/*DATA*/", js).replace("__REV__", REV).replace("__TODAY__", TODAY)
open('/tmp/reg/out/index.html', 'w', encoding='utf-8').write(html)
open('/tmp/reg/out/sw.js', 'w').write("""const C='crystal-reg-%s';
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(['./','./index.html','./manifest.webmanifest'])).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match('./index.html'))))});
""" % REV)
open('/tmp/reg/out/manifest.webmanifest', 'w').write(json.dumps({"name": "سجل طلبات كريستال", "short_name": "طلبات كريستال", "lang": "ar", "dir": "rtl", "start_url": "./", "display": "standalone", "background_color": "#ffffff", "theme_color": "#7c3aed", "icons": [{"src": "icon.svg", "sizes": "any", "type": "image/svg+xml"}]}, ensure_ascii=False))
open('/tmp/reg/out/icon.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c3aed"/><stop offset="1" stop-color="#ec4899"/></linearGradient></defs><rect width="100" height="100" rx="22" fill="url(#g)"/><path d="M50 18 78 42 50 84 22 42Z" fill="#fff" opacity=".92"/></svg>')
c = {s: sum(1 for i in out if i["st"] == s) for s in "dpn"}
print(len(out), c)
