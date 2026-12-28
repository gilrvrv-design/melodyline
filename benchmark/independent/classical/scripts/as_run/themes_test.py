"""Confirms the candidates and scores every system. themes_test.py confirm|score <A|B>"""
from themes_scan import *
from tests import item,tscore,score
from melodyline import find_melody
import random
sys.path[:0]=[ROOT+'/melodyline/training/sources',ROOT+'/melodyline/training']; os.environ['MELODYLINE_WORK']=ROOT+'/data/songs/files'
def lay(M,T,tops):
    """Every place in the file where the whole melody lies: (times, pitch classes, fit)."""
    c=codes_at(M[:,2]); out=[]; pcs=[np.sort(T[T[:,2].astype(int)%12==k,0]) for k in range(12)]
    def there(t,k): a=pcs[k]; i=np.searchsorted(a,t); return min([abs(a[x]-t) for x in(i-1,i) if 0<=x<len(a)],default=9)<.13
    for q,p in tops:
        d=fast(p)
        for i in np.flatnonzero(np.isin(d,list(c))):
            for j in c[int(d[i])]:
                a,b=q[i:i+K+1],M[j:j+K+1,0]; f=(a[-1]-a[0])/(b[-1]-b[0])
                if not .2<f<5 or np.abs((a-a[0])-(b-b[0])*f).max()>.13: continue
                ts=a[0]+(M[:,0]-b[0])*f; k=(M[:,2].astype(int)+int(p[i]-M[j,2]))%12
                if any(abs(ts[0]-o[0][0])<.5 for o in out): continue
                h=np.array([there(t,x) for t,x in zip(ts,k)])
                if h.mean()>=.86: out.append((ts,k,float(h.mean()),h))
    return out
def codes_at(p):
    r=collections.defaultdict(list); d=np.clip(np.diff(np.asarray(p,np.int64)),-24,24)+24
    for i in range(len(d)-K+1):
        if len(set(d[i:i+K].tolist()))>=5: r[int(d[i:i+K]@(49**np.arange(K,dtype=np.int64)))].append(i)
    return r
def read(k):
    from match import notes
    c,sig=notes(f'{D}/hits/{k}.mid'); P=[sorted(v) for v in c.values() if len(v)]; return P,sig
def conf(a):
    k,H=a
    try:
        P,sig=read(k); T=np.array([(*n,i) for i,x in enumerate(P) for n in x],float)
        if not 150<=len(T)<=12000: return k,'length',None
        tops=[]
        for x in P:
            x=np.array(x); q=np.round(x[:,0]*24).astype(int); o=np.lexsort((-x[:,2],q)); q=q[o]; u=np.r_[True,np.diff(q)>0]; tops.append((x[o][u,0],x[o][u,2].astype(np.int64)))
        S=hash(tuple(sorted((round(n[0]*8),int(n[2])) for n in T.tolist()))[:400]); return k,(S,len(P)),[(j,L) for j in H if (L:=lay(M[j][3],T,tops))]
    except Exception as e: return k,'error '+repr(e)[:50],None
def init(): global M; M=pickle.load(open(D+'/lib.pkl','rb'))
def confirm(w):
    init(); t=time.time(); A=[(k,[j for j in h if M[j][0]==w]) for k,h in pickle.load(open(D+'/scan.pkl','rb'))]; A=[a for a in A if a[1]]; import csv as c_
    used={r['lakh_md5'] for f in('random_songs.csv','hymn_files.csv') for r in c_.DictReader(open(ROOT+'/melodyline/benchmark/independent/'+f,encoding='utf8'))}; A=[a for a in A if a[0] not in used]
    with Pool(6,init) as p: R=p.map(conf,A,chunksize=8)
    print('files',len(A),collections.Counter(r[1] if isinstance(r[1],str) else 'found' if r[2] else 'not confirmed' for r in R)); V=collections.defaultdict(dict)
    for k,i,L in R:
        for j,l in L or[]: V[j].setdefault(i[0],(k,i[1],l))
    rng=random.Random(20261228); F=collections.defaultdict(list)
    for j in sorted(V): v=sorted(V[j].values(),key=lambda x:x[0]); [F[k].append((j,l)) for k,_,l in rng.sample(v,min(5,len(v)))]
    pickle.dump(dict(F),open(f'{D}/set{w}.pkl','wb')); pl={k:i[1] for k,i,L in R if L}
    print('melodies found',len(V),'works',len({M[j][2] for j in V}),'files taken',len(F),'by parts',sorted(collections.Counter(min(pl[k],6) for k in F).items()),'%.0fs'%(time.time()-t)); print(collections.Counter(M[j][2].split()[0] for v in F.values() for j,_ in v).most_common(15))
def build(k,X):
    P,sig=read(k); n=Notes.of(P,sig); u=4/sig[1]; T=np.array([(P[p][i][0],P[p][i][1],P[p][i][2],P[p][i][3],p) for p,i in n.source],float); y=np.full(len(T),-1); key=[]
    # beats of the signature for the model, quarters for the judge
    Pm=[[(s/u,d/u,p,v) for s,d,p,v in x] for x in P]; n=Notes.of(Pm,sig); T=np.array([P[p][i][:4]+(p,) if isinstance(P[p][i],tuple) else (*P[p][i][:4],p) for p,i in n.source],float)
    for j,L in X:
        for ts,pc,_,h in L:
            y[(T[:,0]>=ts[0]-.13)&(T[:,0]<=ts[-1]+.13)&(y<0)]=0
            for t,c,o in zip(ts,pc,h):
                if o: key.append((float(t),int(c)))
    for t,c in key: y[(np.abs(T[:,0]-t)<.13)&(T[:,2].astype(int)%12==c)]=1
    top={}
    for i in range(len(T)):
        g=round(T[i,0]*24)
        if g not in top or T[top[g],2]<T[i,2]: top[g]=i
    return dict(set='themes',name=k,unit=k,P=Pm,sig=sig,n=n,players=n.players,J=dict(rule='tune',T=T,y=y,key=key,at=np.arange(len(T)),high=sorted(top.values())))
def one(a):
    k,X=a
    try:
        it=build(k,X); n=it['n']; pos={s:i for i,s in enumerate(n.source)}; sys.path.append(ROOT+'/melodyline/benchmark/independent/scripts'); import partsys as PS
        N=np.column_stack([n.start,n.dur,n.pitch,n.vel,n.player]); r=[score(it,[pos[s] for s in find_melody(it['P'],it['sig'])]),*[score(it,[int(i) for i in s]) for s in PS.picks(N,n.bar,PM)]]
        import review_checks as RC; r+=RC.chosen(it,JD,False) if n.players>1 else [np.nan]*2; r.append(tscore(it['J'],it['J']['high'])); return k,n.players,[M[j][2] for j,_ in X],r
    except Exception as e: return k,repr(e)[:80],None,None
def init2(): global PM,JD; init(); PM=pickle.load(open(OUT+'/picker.pkl','rb')); JD=pickle.load(open(OUT+'/jd.pkl','rb'))[0]
NM=['melodyline','song all','song top','bar all','bar top','J&D all','J&D top','highest']
def run(w):
    t=time.time(); F=pickle.load(open(f'{D}/set{w}.pkl','rb'))
    with Pool(6,init2) as p: R=p.map(one,sorted(F.items()),chunksize=2)
    pickle.dump(R,open(f'{OUT}/themes{w}.pkl','wb')); print('bad',[r[:2] for r in R if r[3] is None][:5]); report(w); print('%.0fs'%(time.time()-t))
def report(w):
    R=[r for r in pickle.load(open(f'{OUT}/themes{w}.pkl','rb')) if r[3] is not None]; g=np.random.default_rng(0)
    for nm,f in(('1 part',lambda p:p==1),('2 parts',lambda p:p==2),('3+ parts',lambda p:p>2),('  3-4',lambda p:3<=p<=4),('  5-11',lambda p:5<=p<=11),('  12+',lambda p:p>11)):
        Q=[r for r in R if f(r[1])]; 
        if not Q: continue
        A=np.array([r[3] for r in Q],float); u,i=np.unique([r[2][0] for r in Q],return_inverse=True); D_=g.integers(0,len(u),(10000,len(u))); m=A.mean(0)
        print(f'{nm:9} files {len(Q)} works {len(u)}',dict(zip(NM,m.round(1))))
        for j in range(1,8):
            if np.isnan(m[j]): continue
            d=A[:,0]-A[:,j]; q=np.bincount(i,d)[D_].sum(1)/np.bincount(i)[D_].sum(1); print('      ahead of %-9s %+.1f (%.1f to %.1f)'%(NM[j],d.mean(),*np.percentile(q,[2.5,97.5])))
if __name__=='__main__': dict(confirm=confirm,score=run,report=report)[sys.argv[1]](sys.argv[2])
