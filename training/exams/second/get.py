import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import json,subprocess,urllib.parse,concurrent.futures as cf,re,sys,time,collections
from mp import P
OK=open('ok.txt').read().split(); get=lambda u:subprocess.run(['curl','-sL','-m','25','-A','Mozilla/5.0',u],capture_output=True).stdout
safe=lambda n:re.sub(r'[^A-Za-z0-9]+','-',n)[:40]
def bit(k):
    o={}
    for q in P[k][1]:
        for pg in(0,1,2):
            try:
                for x in json.loads(get('https://bitmidi.com/api/midi/search?'+urllib.parse.urlencode(dict(q=q,page=pg))))['result']['results']:
                    if re.search(P[k][2],x['name'].lower()): o['https://bitmidi.com'+x['downloadUrl']]=f"v/{k}__bit{re.sub(r'[^0-9]','',x['downloadUrl'])}_{safe(x['name'][:-4])}.mid"
            except Exception as e: pass
    return o
def m101(k):
    o={}
    for q in P[k][1][:2]:
        s=get('https://midis101.com/search/'+urllib.parse.quote(q)).decode('utf8','replace'); time.sleep(1)
        for x in dict.fromkeys(re.findall(r'href="/free-midi/([\w\-]+)"',s)):
            if re.search(P[k][2],x) and len(o)<14: o['https://midis101.com/download/'+x]=f'v/{k}__m101_{x[:60]}.mid'
    return o
def world(k):
    o={}
    for q in P[k][1]:
        s=get('https://www.midiworld.com/search/?'+urllib.parse.urlencode(dict(q=q))).decode('utf8','replace')
        for nm,u in re.findall(r'<li>\s*([^<]*?)\s*-?\s*<a href="(https://www\.midiworld\.com/download/\d+)"',s):
            if re.search(P[k][2],nm.lower()): o[u]=f"v/{k}__mw{u.split('/')[-1]}_{safe(nm)}.mid"
    return o
def dl(a):
    u,f=a; b=get(u); time.sleep(.5 if 'midis101' in u else 0)
    if b[:4]==b'MThd' and len(b)<2_000_000: open(f,'wb').write(b); return f
with cf.ThreadPoolExecutor(3) as p:
    J={}
    for fn in(bit,world,m101):
        for o in p.map(fn,OK): J.update(o)
        print(fn.__name__,len(J),flush=True)
    R=[x for x in p.map(dl,J.items()) if x]
c=collections.Counter((r[2:].split('__')[0],re.match(r'(bit|mw|m101)',r.split('__')[1])[1]) for r in R); print(len(J),len(R)); [print(k,v) for k,v in sorted(c.items())]
