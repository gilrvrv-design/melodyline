"""Changes that should not matter, on the final exam's versions: same.py -> same.pkl, a table."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,glob,os,pickle,numpy as np
from multiprocessing import Pool
HERE=WORK+'/final'; sys.path.insert(0,HERE); import final as X; from final import F,read,match,known
TS=['now',WORK+'/sh/r14.npz']; VAR=['as is','up 3','down 3','all as loud','parts shuffled','parts reversed']
def variants(P,pos,seed):
    r=np.random.default_rng(seed); n=len(P); sh=r.permutation(n); tr=lambda k:[[(a,b,p+k,v) for a,b,p,v in q] for q in P]
    return [(P,pos),(tr(3),pos),(tr(-3),pos),([[(a,b,p,80) for a,b,p,v in q] for q in P],pos),([P[j] for j in sh],[pos[j] for j in sh]),(P[::-1],pos[::-1])]
def version(q):
    k=os.path.basename(q).split('__')[0]
    try: ks,T,P,pos,sig=read(q)
    except Exception as e: return None
    if not 60<=len(T)<=12000: return None
    r=match(known(k),T)
    if r is None or r[1]['fit']<.88: return None
    y=r[0]; Y=np.where(y==1)[0]; key=[(T[i,0],int(T[i,2])%12) for i in Y]
    def judge(sel):
        hit=set();ex=0
        for i in sel:
            h=[j for j,(a,p) in enumerate(key) if abs(a-T[i,0])<.13 and p==int(T[i,2])%12]
            if h: hit.update(h)
            elif y[i]==0: ex+=1
        return 2*len(hit)/(len(key)+len(hit)+ex)
    o={}
    for t in TS:
        X.use(t); base=None
        for nm,(P2,pos2) in zip(VAR,variants(P,pos,len(T))):
            sel={int(pos2[p][i]) for p,i in F.find_melody(P2,sig)}; inY=np.array([i in sel for i in Y]); base=inY if base is None else base; o[t,nm]=(judge(sel),float((inY!=base).mean()),len(Y))
    return q,len([x for x in P if x]),(len(T),round(T[-1,0]),int(T[:,2].sum())%997),o
if __name__=='__main__':
    os.chdir(HERE); R=[]
    with Pool(2) as p:
        for r in p.imap_unordered(version,sorted(glob.glob(HERE+'/v/*.mid')),chunksize=1):
            if r: R.append(r); print(len(R),file=sys.stderr,flush=True)
    os.chdir(WORK+'/over'); R.sort(key=lambda r:r[0])
    seen=set(); K=[]
    for r in R:
        if r[2] not in seen: seen.add(r[2]); K.append(r)
    pickle.dump(K,open('same.pkl','wb')); print(len(K),'versions')
    for g,ok in(('all',lambda n:True),('1-2 players',lambda n:n<=2),('3+ players',lambda n:n>2)):
        v=[r for r in K if ok(r[1])]; print(g,len(v))
        for nm in VAR: print(f"  {nm:16}"+' | '.join(f"score {np.mean([r[3][t,nm][0] for r in v]):6.1%} changed {np.mean([r[3][t,nm][1] for r in v]):5.1%}" for t in TS))
