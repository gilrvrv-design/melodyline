"""The benchmark with a named track as a hint: bench.py out.pkl  (from $MELODYLINE_WORK/final; the second set beside it in over/mini)
Each file: 1.3.0, the boost (W=4), the checked name (trusted where 30% or more of 1.3.0's line lies in the named part), the highest note."""
import os,sys,glob,pickle,collections,numpy as np
W=os.environ['MELODYLINE_WORK']; sys.path[:0]=[W+'/final',W+'/over/mini',os.path.dirname(os.path.abspath(__file__))]
from multiprocessing import Pool
import final as X, mini as M, agree
import melodyline.finder as F
F.LEAD=4.; LEAD={}
_read=X.read
def read(q):
    ks,T,P,pos,sig=_read(q); c=agree.named(q)[0]; LEAD['i']=ks.index(c) if c in ks else None; return ks,T,P,pos,sig
def picks(ts,T,P,pos,sig):
    X.use('now'); lead=LEAD['i']; plain=F.find_melody(P,sig); a=[pos[p][i] for p,i in plain]
    if lead is None: return [a,a,a,X.highest(T)]
    b=[pos[p][i] for p,i in F.find_melody(P,sig,lead=lead)]; c=a
    if np.mean([p==lead for p,i in plain])>=.3:
        top={}
        for i in pos[lead]:
            g=round(T[i,0]*8)
            if g not in top or T[top[g],2]<T[i,2]: top[g]=i
        c=sorted(top.values())
    return [a,b,c,X.highest(T)]
X.read=read; X.picks=picks
def table(name,R):
    if not R: return
    v=np.array([r[0][:4] for r in R]); h=np.array([r[1] for r in R])
    print(f'{name:34}{len(R):4}  1.3.0 {100*v[:,0].mean():5.1f}  boost {100*v[:,1].mean():5.1f}  checked {100*v[:,2].mean():5.1f}  highest {100*v[:,3].mean():5.1f} | with a name {h.sum():3}: 1.3.0 {100*v[h,0].mean() if h.any() else 0:5.1f} boost {100*v[h,1].mean() if h.any() else 0:5.1f} checked {100*v[h,2].mean() if h.any() else 0:5.1f}; boost better/worse {(v[:,1]>v[:,0]+.005).sum()}/{(v[:,1]<v[:,0]-.005).sum()}, checked {(v[:,2]>v[:,0]+.005).sum()}/{(v[:,2]<v[:,0]-.005).sum()}')
def has(q):
    try: return agree.named(q)[0] is not None
    except Exception: return False
def wrap(r):
    """(scores, has a name) from a version's or a band's row."""
    s=r[4] if len(r)>4 else r[3]; q=r[0] if os.path.exists(r[0]) else W+'/final/'+r[0]; return list(s[:4]),has(q)
if __name__=='__main__':
    B=pickle.load(open(W+'/final/bands.pkl','rb'))
    with Pool(3) as p:
        R1=p.map(X.version,[(q,['now']) for q in sorted(glob.glob(W+'/final/v/*.mid'))],chunksize=1); RB=p.map(X.band,[(b[0],b[1],b[2],['now']) for b in B],chunksize=1)
        R2=p.map(M.version,[(q,['now']) for q in sorted(glob.glob(W+'/over/mini/v/*.mid')) if M.SRC.get(os.path.basename(q).split('__')[0])],chunksize=1)
    pickle.dump((R1,RB,R2),open(sys.argv[1],'wb'))
    for nm,R in(('First set',R1),('Second set',R2)):
        seen=set(); K=[]
        for r in R:
            if len(r)==2 or r[5] in seen: continue
            seen.add(r[5]); K.append((wrap(r),r[1]))
        table(nm+', all',[k for k,n in K])
        for lo,hi,g in((1,1,'1 player'),(2,2,'2 players'),(3,4,'3 or 4'),(5,99,'5 or more')): table(nm+', '+g,[k for k,n in K if lo<=n<=hi])
    for h in('words','name'): table('Band songs told by '+h,[wrap(r) for r in RB if r[2]==h])
