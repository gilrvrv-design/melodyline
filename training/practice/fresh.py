"""The four songs in every version found: how much of the known melody each model finds, through the real code. fresh.py now r8.npz ..."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import os,melodyline_sw
import sys,glob,os,numpy as np,re
from multiprocessing import Pool
sys.path[:0]=[SRC,'../m101']
import melodyline.finder as F; from match import notes,match; from melodyline.trees import Trees
PC={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
ODE=['1E 2E 3F 4G','1G 2F 3E 4D','1C 2C 3D 4E','1E 2.5D 3D','1E 2E 3F 4G','1G 2F 3E 4D','1C 2C 3D 4E','1D 2.5C 3C','1D 2D 3E 4C','1D 2E 2.5F 3E 4C','1D 2E 2.5F 3E 4D','1C 2D 3G','1E 2E 3F 4G','1G 2F 3E 4D','1C 2C 3D 4E','1D 2.5C 3C']
def top(N):
    d={}
    for s,l,p,v in N:
        if round(s*12) not in d or d[round(s*12)][2]<p: d[round(s*12)]=(s,l,p)
    return np.array([d[k] for k in sorted(d)])
def known(k):
    if k=='ode': return np.array([(4*i+float(w[:-1])-1,.5,(55 if (i,j)==(11,2) else 60+PC[w[-1]])) for i,l in enumerate(ODE) for j,w in enumerate(l.split())])
    c,_=notes('../fresh/'+{'elise':'fur_Elise_WoO59','entertainer':'entertainer','lullaby':'LullabyBrahms-C'}[k]+'.mid'); return top(c[1,0])
def one(a):
    q,ts=a; k=os.path.basename(q).split('__')[0]
    try: c,sig=notes(q)
    except Exception as e: return q,repr(e)[:50]
    ks=[x for x in c if len(c[x])]; T=np.array([(*n,i) for i,x in enumerate(ks) for n in c[x]],float)
    if not 60<=len(T)<=12000: return q,f'{len(T)} notes'
    r=match(known(k),T[T[:,2]>=21])
    T=T[T[:,2]>=21]
    if r is None: return q,'the melody was not matched'
    y,info=r; 
    if info['fit']<.88: return q,'poor fit %.2f'%info['fit']
    t0,t1=T[y==1][0:1,0],0; u=4/sig[1]; P=[[(n[0]/u,n[1]/u,int(n[2]),int(n[3])) for n in T[T[:,4]==i]] for i in range(len(ks))]; pos=[np.where(T[:,4]==i)[0] for i in range(len(ks))]
    Y=np.where(y==1)[0]; key=[(T[i,0],int(T[i,2])%12) for i in Y]; o=[]
    def judge(sel):
        near=lambda i:[j for j,(a,p) in enumerate(key) if abs(a-T[i,0])<.13 and p==int(T[i,2])%12]
        hit=set();ex=0
        for i in sel:
            h=near(i)
            if h: hit.update(h)
            elif y[i]==0: ex+=1
        return len(hit),len(key),ex
    for t in ts:
        if t=='now': F._trees.cache_clear(); 
        sys.path.insert(0,'../final'); import final as X; X.F=F; X.use(t)
        o.append(judge([pos[p][i] for p,i in F.find_melody(P,sig)]))
    b={}
    for i in range(len(T)):
        g=round(T[i,0]*12)
        if g not in b or T[b[g],2]<T[i,2]: b[g]=i
    o.append(judge(b.values())); return q,len([x for x in P if x]),info['fit'],info['known'],o,(len(T),round(T[-1,0]),int(T[:,2].sum())%997)
if __name__=='__main__':
    ts=sys.argv[1:]; f1=lambda h,n,e:2*h/(n+h+e) if n else 0
    with Pool(2) as p: R=p.map(one,[(q,ts) for q in sorted(glob.glob('../fresh/v/*.mid'))],chunksize=1)
    seen=set(); S={}
    for r in R:
        n=os.path.basename(r[0])[:-4]
        if len(r)==2: print(f'{n[:58]:58} left out: {r[1]}'); continue
        if r[5] in seen: print(f'{n[:58]:58} a copy'); continue
        seen.add(r[5]); s=[f1(*x) for x in r[4]]; S.setdefault(n.split('__')[0],[]).append(s); print(f'{n[:58]:58} {r[1]:2} players known {r[3]:4.0%} melody notes {r[4][0][1]:4} | '+' '.join(f'{x:5.0%}' for x in s),'| extra',[x[2] for x in r[4]],flush=True)
    for k,v in S.items(): print(f'{k:12}{len(v):3} versions',' '.join(f'{x:6.1%}' for x in np.mean(v,0)))
    print('all',' '.join(f'{x:6.1%}' for x in np.mean([np.mean(v,0) for v in S.values()],0)))
