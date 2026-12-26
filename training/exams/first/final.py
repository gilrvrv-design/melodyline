"""The final exam, through the real melodyline code:  final.py [now|<trees.npz> ...]  -> a table by group; a line a song in final.log.
A: versions of well-known pieces whose melody is known (found in each version by match). B: band songs whose words or a part's name tell the singer."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,glob,os,pickle,numpy as np
from multiprocessing import Pool
HERE=WORK+'/final'; sys.path[:0]=[HERE,SRC,HERE+'/../m101']
import melodyline.finder as F; from match import notes,match; from melodyline.trees import Trees; from pieces import known
_around=F.chances_around
def _load(t): z=np.load(SRC+'/melodyline/trees.npz' if t=='now' else t); return Trees.kept(z,'first'),Trees.kept(z,'second')
class _First:
    def __init__(s,ms): s.ms=ms
    def chance(s,c): return [m.chance(c) for m in s.ms]
class _Second:
    def __init__(s,ms): s.ms=ms
    def chance(s,xs): p=[np.clip(m.chance(x),1e-6,1-1e-6) for m,x in zip(s.ms,xs)]; return 1/(1+np.exp(-np.mean([np.log(q/(1-q)) for q in p],0)))
def use(t):
    """Sets the trees find_melody runs: one model, or the even blend of several joined by +."""
    if '+' not in t: F.chances_around=_around; W=_load(t)
    else:
        L=[_load(x) for x in t.split('+')]; W=(_First([a for a,_ in L]),_Second([b for _,b in L])); F.chances_around=lambda n,cs:[_around(n,c) for c in cs]
    F._trees=type('c',(),{'__call__':lambda s:W,'cache_clear':lambda s:None})()
def _old_use(t):
    z=np.load(SRC+'/melodyline/trees.npz' if t=='now' else t); W=(Trees.kept(z,'first'),Trees.kept(z,'second')); F._trees=type('c',(),{'__call__':lambda s:W,'cache_clear':lambda s:None})()
def read(q):
    c,sig=notes(q); ks=[x for x in c if len(c[x])]; T=np.array([(*n,i) for i,x in enumerate(ks) for n in c[x]],float); T=T[T[:,2]>=21]; u=4/sig[1]
    P=[[(n[0]/u,n[1]/u,int(n[2]),int(n[3])) for n in T[T[:,4]==i]] for i in range(len(ks))]; pos=[np.where(T[:,4]==i)[0] for i in range(len(ks))]; return ks,T,P,pos,sig
def highest(T):
    b={}
    for i in range(len(T)):
        g=round(T[i,0]*12)
        if g not in b or T[b[g],2]<T[i,2]: b[g]=i
    return list(b.values())
def picks(ts,T,P,pos,sig):
    o=[]
    for t in ts: use(t); o.append([pos[p][i] for p,i in F.find_melody(P,sig)])
    return o+[highest(T)]
def version(a):
    q,ts=a; k=os.path.basename(q).split('__')[0]
    try: ks,T,P,pos,sig=read(q)
    except Exception as e: return q,repr(e)[:50]
    if not 60<=len(T)<=12000: return q,f'{len(T)} notes'
    r=match(known(k),T)
    if r is None: return q,'the melody was not matched'
    y,info=r
    if info['fit']<.88: return q,'poor fit %.2f'%info['fit']
    Y=np.where(y==1)[0]; key=[(T[i,0],int(T[i,2])%12) for i in Y]
    def judge(sel):
        hit=set();ex=0
        for i in sel:
            h=[j for j,(a,p) in enumerate(key) if abs(a-T[i,0])<.13 and p==int(T[i,2])%12]
            if h: hit.update(h)
            elif y[i]==0: ex+=1
        return 2*len(hit)/(len(key)+len(hit)+ex)
    return q,len([x for x in P if x]),info['fit'],info['known'],[judge(s) for s in picks(ts,T,P,pos,sig)],(len(T),round(T[-1,0]),int(T[:,2].sum())%997),len(key)
def band(a):
    q,same,how,ts=a; ks,T,P,pos,sig=read(HERE+'/'+q); u=4/sig[1]; bar=sig[0]; true=[i for i in range(len(T)) if ks[int(T[i,4])] in same]; sing={int(T[i,0]/u//bar) for i in true}
    K=lambda s:{(round(T[i,0]/u*8),int(T[i,2])%12) for i in s if int(T[i,0]/u//bar) in sing}; A=K(true)
    return q,len([x for x in P if x]),how,[2*len(A&K(s))/(len(A)+len(K(s))) for s in picks(ts,T,P,pos,sig)]
if __name__=='__main__':
    ts=sys.argv[1:]; L=open(HERE+'/final.log','w'); say=lambda *a:print(*a,file=L,flush=True); row=lambda v:' '.join(f'{x:6.1%}' for x in v); B=pickle.load(open(HERE+'/bands.pkl','rb')) if os.path.exists(HERE+'/bands.pkl') else []
    with Pool(3) as p: R=p.map(version,[(q,ts) for q in sorted(glob.glob(HERE+'/v/*.mid'))],chunksize=1); RB=p.map(band,[(b[0],b[1],b[2],ts) for b in B],chunksize=1)
    seen=set(); S={}; G={}
    for r in R:
        n=os.path.basename(r[0])[:-4]
        if len(r)==2: say(f'{n[:58]:58} left out: {r[1]}'); continue
        if r[5] in seen: say(f'{n[:58]:58} a copy'); continue
        seen.add(r[5]); S.setdefault(n.split('__')[0],[]).append(r[4]); G.setdefault('1' if r[1]==1 else '2' if r[1]==2 else '3-4' if r[1]<=4 else '5+',[]).append(r[4]); say(f'{n[:58]:58} {r[1]:2} players known {r[3]:4.0%} melody notes {r[6]:4} | '+row(r[4]))
    for r in RB: say(f'{r[0][:58]:58} {r[1]:2} players told by {r[2]:5} | '+row(r[3]))
    print(f"{'':34}"+' '.join(f'{os.path.basename(t)[:7]:>6}' for t in ts+['highest']))
    for k in sorted(S): say(f'{k:14}{len(S[k]):3} versions',row(np.mean(S[k],0)))
    for g in('1','2','3-4','5+'):
        if g in G: print(f"A versions, {g+' players':12}{len(G[g]):4}  ",row(np.mean(G[g],0)))
    if S: n=sum(map(len,S.values())); print(f"A all versions {n:15}  ",row(np.mean([s for v in S.values() for s in v],0))); print(f"A by piece ({len(S)} pieces){'':9}  ",row(np.mean([np.mean(v,0) for v in S.values()],0)))
    for h,nm in(('words','B songs told by words'),('name','B songs told by a part name')):
        v=[r[3] for r in RB if r[2]==h]
        if v: print(f"{nm:27}{len(v):3}  ",row(np.mean(v,0)))
    if RB: print(f"B all songs {len(RB):18}  ",row(np.mean([r[3] for r in RB],0)))
