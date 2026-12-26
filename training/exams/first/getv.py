import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import json,subprocess,urllib.parse,concurrent.futures as cf,re,sys
sys.path[:0]=[WORK+'/final']; from pieces import P
KEEP='tetris mountainking cancan'.split()
get=lambda u:subprocess.run(['curl','-sL','-m','20','-A','Mozilla/5.0',u],capture_output=True).stdout
def find(a):
    k,q,pg=a; o=[]
    try:
        for x in json.loads(get('https://bitmidi.com/api/midi/search?'+urllib.parse.urlencode(dict(q=q,page=pg))))['result']['results']:
            if re.search(P[k][2],x['name'].lower()): o.append((x['downloadUrl'],k,x['name']))
    except Exception as e: print(q,pg,repr(e)[:60],flush=True)
    return o
def dl(a):
    u,k,n=a; b=get('https://bitmidi.com'+u); f=f"v/{k}__bit{re.sub(r'[^0-9]','',u)}_{re.sub(r'[^A-Za-z0-9]+','-',n[:-4])[:40]}.mid"
    if b[:4]==b'MThd' and len(b)<2_000_000: open(f,'wb').write(b); return f
with cf.ThreadPoolExecutor(4) as p:
    J={}
    for o in p.map(find,[(k,q,pg) for k in KEEP for q in P[k][1] for pg in(0,1,2)]):
        for u,k,n in o: J.setdefault(u,(u,k,n))
    R=[x for x in p.map(dl,J.values()) if x]
import collections; print(len(J),len(R),collections.Counter(r[2:].split('__')[0] for r in R))
