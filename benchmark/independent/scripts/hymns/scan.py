"""Finds hymn tunes in Lakh by the tune: 7-interval patterns, repeated notes joined, in any track (or the top line of the file). scan.py <scratch> [max files]"""
import sys,site,os,tarfile,pickle,collections,time,re; sys.path.append(site.getusersitepackages()); S=sys.argv[1]; MAX=int(sys.argv[2]) if len(sys.argv)>2 else 10**9; import numpy as np
from multiprocessing import Pool
K=7
def codes(p):
    p=np.asarray(p,np.int64)
    if len(p)<K+2: return np.zeros(0,np.int64)
    p=p[np.r_[True,np.diff(p)!=0]]; d=np.clip(np.diff(p),-24,24)+24
    if len(d)<K: return np.zeros(0,np.int64)
    w=np.lib.stride_tricks.sliding_window_view(d,K); return np.unique(w@(49**np.arange(K,dtype=np.int64)))
def table():
    keep=[k for k in pickle.load(open(S+'/w/pd/keep.pkl','rb')) if k[2]=='hymn']; H=[(k[0],codes(k[3][:,2])) for k in keep]; c=np.concatenate([h for _,h in H]); o=np.concatenate([np.full(len(h),i) for i,(_,h) in enumerate(H)]); s=np.argsort(c,kind='stable'); return H,c[s],o[s]
T=None
def topline(t,p):
    q=t//60; o=np.lexsort((-p,q)); q,p=q[o],p[o]; return p[np.r_[True,np.diff(q)>0]]
def job(L):
    global T
    if T is None: T=table()
    import symusic; H,C,O=T; n=np.array([len(h) for _,h in H]); out=[];bad=0
    for name,b in L:
        try: s=symusic.Score.from_midi(b); tb=s.ticks_per_quarter
        except Exception: bad+=1; continue
        A=[]
        for t in s.tracks:
            if t.is_drum or len(t.notes)<12: continue
            a=t.notes.numpy(); A.append((a['time'].astype(np.int64)*480//max(tb,1),a['pitch'].astype(np.int64)))
        if not A: continue
        best=collections.Counter()
        for x,p in A+([(np.concatenate([a[0] for a in A]),np.concatenate([a[1] for a in A]))] if len(A)>1 else []):
            c=codes(topline(x,p)); l,r=np.searchsorted(C,c),np.searchsorted(C,c,side='right'); hit=[O[i:j] for i,j in zip(l[r>l],r[r>l])]
            if hit:
                for i,k in zip(*np.unique(np.concatenate(hit),return_counts=True)): best[i]=max(best[i],k)
        g=[(int(i),int(k),float(k/n[i])) for i,k in best.items() if k>=6 and k/n[i]>=.3]
        if g: out.append((name,max(g,key=lambda v:v[2]),b,len(A)))
    return out,bad
def chunks():
    n=0;L=[]
    with tarfile.open(S+'/src/lmd/lmd_full.tar.gz','r|gz') as z:
        for m in z:
            if m.isfile() and m.name.endswith('.mid') and m.size<2_000_000:
                L.append((os.path.basename(m.name),z.extractfile(m).read())); n+=1
                if len(L)==200: yield L; L=[]
                if n>=MAX: break
    if L: yield L
if __name__=='__main__':
    t=time.time(); H=table()[0]; R=[];N=bad=0; from threading import Semaphore; sem=Semaphore(40)
    def feed():
        for c in chunks(): sem.acquire(); yield c
    with Pool(4) as P:
        for o,b in P.imap_unordered(job,feed()):
            sem.release(); N+=200; bad+=b
            for name,g,data,k in o:
                if re.fullmatch(r'[0-9a-f]{32}\.mid',name): open(f'{S}/w/pd/hits/{name}','wb').write(data); R.append((name,*g,k))
            if N%30000==0: print(N,len(R),round(time.time()-t),flush=True)
    c=collections.Counter(r[1] for r in R); print('files about',N,'unreadable',bad,'hits',len(R),'tunes',len(c),'with 3+',sum(v>=3 for v in c.values()),round(time.time()-t),'s'); print([(H[i][0][:45],v) for i,v in c.most_common(45)]); pickle.dump(([h[0] for h in H],R),open(S+'/w/pd/scan.pkl','wb'))
