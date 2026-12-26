"""The mini exam, scored as the final exam's group A is:  mini.py [now|<trees.npz> ...]  -> a table; a line a version in mini.log"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,glob,os,numpy as np
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,WORK+'/final']
import final as X, mp, pickle; SRC=pickle.load(open(HERE+'/src.pkl','rb'))
def version(a):
    """As final.version, the melody known from whichever source version fits this one best."""
    q,ts=a; k=os.path.basename(q).split('__')[0]
    try: ks,T,P,pos,sig=X.read(q)
    except Exception as e: return q,repr(e)[:50]
    if not 60<=len(T)<=12000: return q,f'{len(T)} notes'
    rs=[r for s in SRC[k] if len(s[4])>=36 and (r:=X.match(s[4],T)) is not None]
    if not rs: return q,'the melody was not matched'
    y,info=max(rs,key=lambda r:r[1]['fit'])
    if info['fit']<.88: return q,'poor fit %.2f'%info['fit']
    Y=np.where(y==1)[0]; key=[(T[i,0],int(T[i,2])%12) for i in Y]
    def judge(sel):
        hit=set();ex=0
        for i in sel:
            h=[j for j,(a,p) in enumerate(key) if abs(a-T[i,0])<.13 and p==int(T[i,2])%12]
            if h: hit.update(h)
            elif y[i]==0: ex+=1
        return 2*len(hit)/(len(key)+len(hit)+ex)
    return q,len([x for x in P if x]),info['fit'],info['known'],[judge(s) for s in X.picks(ts,T,P,pos,sig)],(len(T),round(T[-1,0]),int(T[:,2].sum())%997),len(key)
if __name__=='__main__':
    ts=sys.argv[1:]; L=open(HERE+'/mini.log','w'); say=lambda *a:print(*a,file=L,flush=True); row=lambda v:' '.join(f'{x:6.1%}' for x in v)
    with Pool(int(os.environ.get("PROCS","3"))) as p: R=p.map(version,[(q,ts) for q in sorted(glob.glob(HERE+'/v/*.mid')) if SRC.get(os.path.basename(q).split('__')[0])],chunksize=1)
    seen=set(); S={}; G={}; D={}
    for r in R:
        n=os.path.basename(r[0])[:-4]
        if len(r)==2: say(f'{n[:58]:58} left out: {r[1]}'); continue
        if r[5] in seen: say(f'{n[:58]:58} a copy'); continue
        seen.add(r[5]); S.setdefault(n.split('__')[0],[]).append(r[4]); g='1' if r[1]==1 else '2' if r[1]==2 else '3-4' if r[1]<=4 else '5+'; G.setdefault(g,[]).append(r[4]); say(f'{n[:58]:58} {r[1]:2} players known {r[3]:4.0%} melody notes {r[6]:4} | '+row(r[4]))
    print(f"{'':30}"+' '.join(f'{os.path.basename(t)[:7]:>6}' for t in ts+['highest']))
    for k in sorted(S): say(f'{k:14}{len(S[k]):3} versions',row(np.mean(S[k],0)))
    for g in('1','2','3-4','5+'):
        if g in G: print(f"{g+' players':12}{len(G[g]):4}  ",row(np.mean(G[g],0)))
    A=[s for v in S.values() for s in v]; print(f"all versions {len(A):3}  ",row(np.mean(A,0))); print(f"by piece ({len(S)})    ",row(np.mean([np.mean(v,0) for v in S.values()],0)))
    if ts: w=np.array(A); print('versions where the second model is better / worse than the first by a point:',int((w[:,1]>w[:,0]+.01).sum()),int((w[:,1]<w[:,0]-.01).sum()))
