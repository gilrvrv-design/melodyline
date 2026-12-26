"""The songs of the two big collections: d9_<n>.pkl to practise on and exam9.pkl, whole songs kept apart. Left out: songs like any exam song or the Hub's, those told two ways that disagree, and those where another part moves with the singer."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import warnings; warnings.filterwarnings('ignore')
import glob,hashlib,collections,sys
from build6 import *
sys.path.append('../m101')
W=112
def beats(sig): bar=sig[0]*4/sig[1]; return norm(bar,None),bar
def made(x):
    q,how,sig,T,y,info=x; k,bar=beats(sig); N=np.array(T,float); N[:,:2]*=k; y=np.asarray(y).astype(int); o=np.lexsort((-N[:,2],N[:,0])); return N[o],y[o],bar*k
def shadow(N,y):
    """How much of the melody another part moves with, a third to a sixth away."""
    t=np.round(N[:,0]*8).astype(int); m=y==1; at={}
    for a,p in zip(t[m],N[m,2]): at[a]=max(p,at.get(a,0))
    worst=0
    for j in np.unique(N[~m,4]):
        w=(N[:,4]==j)&~m; hit={a for a,p in zip(t[w],N[w,2]) if a in at and 3<=abs(at[a]-p)<=9}; worst=max(worst,len(hit)/max(1,len(at)) if len(set(t[w]))<1.4*len(at) else 0)
    return worst
def told(a):
    i,(k,L)=a; out=[]
    for x in L:
        try:
            q,how,sig,T,y,info=x
            if info and info.get('agree',1)<.7: continue
            N,y,b=made(x)
            if not 2<=b<=6 or (y==1).sum()<60 or (y!=1).sum()<60: continue
            s=shadow(N,y)
            if s>.6 and how!='name': continue
            out.append((len(np.unique(N[:,4])),{'words':0,'name':1,'version':2}[how],how,N,y,b))
        except Exception as e: out.append(repr(e)[:80])
    return i,k,[o for o in out if not isinstance(o,str)],[o for o in out if isinstance(o,str)],set().union(*[gr(o[3][o[4]==1][:,2]) for o in out if not isinstance(o,str)][:1])
def cutout(a):
    i,o,exam=a; n,_,how,N,y,b=o; g=np.random.default_rng(i); t=N[y==1][:,0]; s=np.floor((t[0]+(0 if exam else g.random()*max(0,t[-1]-t[0]-W)))/b)*b; m=(N[:,0]>=s)&(N[:,0]<s+W); N,y=N[m].copy(),y[m]; N[:,0]-=s; u=np.unique(N[:,4]); N[:,4]=np.searchsorted(u,N[:,4])
    if (y==1).sum()<30 or (y==0).sum()<30: return None
    if not exam:
        N[:,2]+=int(g.integers(-5,6)); z=y==1
        if g.random()<.25: N[z,2]+=12*int(g.choice([-1,1]))
        if g.random()<.4: N[:,3]=80
        N,y=order(N,y)
    return i,'lakh:'+('few' if len(u)<=3 else 'band'),N,y,b,feats2(N,b).astype(np.float32)
def songs():
    for f in sorted(glob.glob('../m101/lab/*.pkl')): yield from pickle.load(open(f,'rb'))
if __name__=='__main__':
    t=time.time() if 'time' in globals() else __import__('time').time(); now=__import__('time').time
    with Pool(4) as p: R=sorted(p.imap_unordered(told,enumerate(songs()),chunksize=8),key=lambda r:r[0])
    print('songs',len(R),'kept',sum(bool(r[2]) for r in R),'errors',[e for r in R for e in r[3]][:3],round(now()-t),flush=True); R=[r for r in R if r[2]]
    held=lambda k:int(hashlib.md5(k[1].encode()).hexdigest(),16)%100<4      # by title: every artist's version goes together
    far=[]                                                                  # the melodies of every exam so far, and the Hub's
    for f in('exam3.pkl','exam5.pkl','exam6.pkl','exam8.pkl'): far+=[gr(np.asarray(d[2])[np.asarray(d[3]).astype(int)==1][:,2]) for d in pickle.load(open(f,'rb'))]
    K=pickle.load(open('../m101/nine.pkl','rb')); far+=[(lambda w:gr(w[0][w[1]][:,2]))(whole(r)) for r in K]; hub=set().union(*[gr(N[y][:,2]) for _,N,y,_ in ours()])
    E=[r for r in R if held(r[1])]; far+=[r[4] for r in E]; idx=collections.defaultdict(list); [idx[g].append(j) for j,s in enumerate(far) for g in s]
    def like(s): c=collections.Counter(j for g in s for j in idx.get(g,())); return any(n>.2*max(min(len(s),len(far[j])),1) for j,n in c.items())
    P=[r for r in R if not held(r[1]) and not like(r[4]) and len(r[4]&hub)<=8]; print('practice',len(P),'too like an exam song or the Hub',len(R)-len(P)-len(E),'exam',len(E),round(now()-t),flush=True)
    pickle.dump([(r[1],r[4]) for r in E],open('sealed9.pkl','wb'))
    def picks(r): L=sorted(r[2],key=lambda o:(o[0]>3,o[1])); return L[:1]+[o for o in L[1:] if o[0]<=3][:1]
    J=[(200000+r[0]*10+n,o,False) for r in P for n,o in enumerate(picks(r))]; X=[(300000+r[0]*10,picks(r)[0],True) for r in E]; del R,P,E
    with Pool(4) as p:
        ex=[x for x in p.imap_unordered(cutout,X,chunksize=2) if x]; pickle.dump(ex,open('exam9.pkl','wb'),4); print('exam',collections.Counter(d[1] for d in ex),round(now()-t),flush=True)
        buf=[];n=0;c=collections.Counter();notes=0
        for x in p.imap_unordered(cutout,J,chunksize=4):
            if x: buf.append((x[0]//10,)+x[1:]); c[x[1]]+=1; notes+=len(x[2])
            if len(buf)==500: pickle.dump(buf,open(f'd9_{n}.pkl','wb'),4); n+=1; buf=[]; print(n*500,notes,round(now()-t),flush=True)
        pickle.dump(buf,open(f'd9_{n}.pkl','wb'),4)
    print(c,notes,round(now()-t),'BUILT',flush=True)
