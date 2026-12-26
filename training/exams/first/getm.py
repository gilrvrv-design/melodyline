import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import urllib.request,urllib.parse,re,time,os,sys
sys.path[:0]=[WORK+'/final']; from pieces import P
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read(); n=0
for k,(src,qs,pat) in P.items():
    seen=set()
    for q in qs[:2]:
        try: s=g('https://midis101.com/search/'+urllib.parse.quote(q)).decode('utf8','replace')
        except Exception as e: print(q,repr(e)[:50],flush=True); time.sleep(2); continue
        time.sleep(1)
        for x in dict.fromkeys(re.findall(r'href="/free-midi/([\w\-]+)"',s)):
            if x in seen or not re.search(pat,x) or len(seen)>=14: continue
            seen.add(x)
            try: d=g('https://midis101.com/download/'+x)
            except Exception as e: time.sleep(2); continue
            time.sleep(1)
            if d[:4]==b'MThd' and len(d)<2_000_000: open(f'v/{k}__m101_{x[:60]}.mid','wb').write(d); n+=1
    print(k,len(seen),n,flush=True)
