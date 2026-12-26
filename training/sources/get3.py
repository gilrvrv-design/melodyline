"""Other versions of the songs whose melody is known: ver/<index of the source>__<slug>.mid, one request a second."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import urllib.request,urllib.parse,re,time,os,sys,json
src=json.load(open('src.json')); g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read()
STOP=set('the a an of and in to is it i you me my la le el il de di che non un una les te se mid midi karaoke spanish italian french german brazil russian version live remix feat ver kar'.split()); done=set(); n=0
have={x.split('__')[-1].split('-')[0] for d in('f','big','big2') for x in os.listdir(d)}
for i,(name,artist,slug) in enumerate(src):
    t=[w for w in slug.split('-')[1:] if not w.isdigit()]; a=set(re.split(r'[_\W]+',artist)); w=[x for x in t if x not in a and len(x)>1]; key=[x for x in w if x not in STOP]
    if not key or (len(key)==1 and len(key[0])<6): continue
    q=' '.join(w[:5])
    if q in done: continue
    done.add(q)
    try: s=g('https://midis101.com/search/'+urllib.parse.quote(q)).decode('utf8','replace')
    except Exception as e: print(q,repr(e)[:50],flush=True); time.sleep(3); continue
    time.sleep(1); k=0
    for x in dict.fromkeys(re.findall(r'href="/free-midi/([\w\-]+)"',s)):
        toks=set(x.split('-')[1:])
        if x.split('-')[0]==slug.split('-')[0] or not set(key[:4])<=toks or k==5: continue
        if x.split('-')[0] in have: open('ver_have.txt','a').write(f"{i} {x}\n"); k+=1; continue
        try: d=g('https://midis101.com/download/'+x)
        except Exception as e: time.sleep(3); continue
        time.sleep(1); k+=1
        if d[:4]==b'MThd' and len(d)<2_000_000: open(f'ver/{i}__{x[:80]}.mid','wb').write(d); n+=1
    if i%10==0: print(i,q,k,n,flush=True)
print('ALLDONE',n)
