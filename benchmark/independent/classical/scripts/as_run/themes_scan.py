"""Finds melodies in Lakh. themes_scan.py lib|scan"""
from common import *
import csv,glob,json,pickle,collections,re,tarfile
from multiprocessing import Pool
D=ROOT+'/data/themes'; K=10; MIN=14
def codes(p,k=K):
    d=np.clip(np.diff(np.asarray(p,np.int64)),-24,24)+24
    if len(d)<k: return np.zeros(0,np.int64)
    w=np.lib.stride_tricks.sliding_window_view(d,k); w=w[[len(set(x))>=5 for x in w.tolist()]] if k==K else w[[len(set(x))>2 for x in w.tolist()]]; return w@(49**np.arange(k,dtype=np.int64)) if len(w) else np.zeros(0,np.int64)
def mtd():
    for f in sorted(glob.glob(D+'/mtd/S_*.csv')):
        R=[(float(r['Start']),float(r['Duration']),int(r['Pitch'])) for r in csv.DictReader(open(f,encoding='utf8'),delimiter=';')]; b={}
        for s,d,p in R: b[round(s,3)]=max(b.get(round(s,3),(s,d,p)),(s,d,p),key=lambda x:x[2])
        i=os.path.basename(f)[2:-4]; q=json.load(open(f'{D}/mtd/{i}.json',encoding='utf8')); yield 'A',i,q['ComposerID']+' '+q['WorkID'],np.array([b[k] for k in sorted(b)])
KEY={'major':0,'ionian':0,'mixolydian':-1,'dorian':-2,'minor':-3,'aeolian':-3,'phrygian':-4,'locrian':-5,'lydian':1}
def abc(t):
    """A plain ABC body as (start, length, pitch); None if anything unusual is met."""
    m=re.match(r'([A-G])([b#]?)(\w+)',t['mode']); F='FCGDAEB'
    if not m or m[3].lower() not in KEY: return None
    k=F.index(m[1])-1+7*(m[2]=='#')-7*(m[2]=='b')+KEY[m[3].lower()]; acc={n:0 for n in F}
    for i in range(abs(k)):
        if k>0: acc[F[i%7]]+=1
        else: acc[F[::-1][i%7]]-=1
    s=re.sub(r'"[^"]*"|![^!]*!|\{[^}]*\}|\+[^+]*\+|%.*','',t['abc']); a=eval(t['meter'].replace('C|','4/4').replace('C','4/4')) if re.fullmatch(r'\d+/\d+',t['meter']) else 1; u=.25 if a<.75 else .5
    if re.search(r'\n[A-Zwm]:|\[[A-Z]:',s): return None
    out=[];now=0;bar={};tup=0;f=1;br=1; mul=1; B=dict(C=60,D=62,E=64,F=65,G=67,A=69,B=71)
    for x in re.finditer(r"\((\d)(?::\d*)*|([_^=]*)([A-Ga-gzx])([,']*)(\d*)(/*)(\d*)|([<>]+)|(\|)|(\[)|(-)",s):
        if x[1]: tup=int(x[1]); f={3:2/3,2:1.5,4:.75}.get(tup,1); continue
        if x[8]: br=x[8]; n=len(br); o=out[-1] if out else None; r=1.5 if br[0]=='>' else .5
        if x[8]:
            if o: d=o[1]*(r-1); o[1]+=d; now+=d; mul=2-r
            continue
        if x[9]: bar={}; continue
        if x[10] or x[11]: continue
        L=u*(int(x[5]) if x[5] else 1)/((int(x[7]) if x[7] else 2**len(x[6])) if x[6] else 1)*mul; mul=1
        if tup: L*=f; tup-=1
        n=x[3]
        if n in 'zx': out.append([now,L,-1]); now+=L; continue
        N=n.upper()
        if x[2]: bar[N]=x[2].count('^')-x[2].count('_')
        out.append([now,L,B[N]+12*(n.islower())+12*(x[4].count("'")-x[4].count(','))+bar.get(N,acc[N])]); now+=L
    return np.array([o for o in out if o[2]>0],float)
def session():
    seen=set()
    for t in json.load(open(D+'/session/tunes.json',encoding='utf8')):
        if t['tune_id'] in seen: continue
        try: m=abc(t)
        except Exception: m=None
        if m is not None and len(m)>=30: seen.add(t['tune_id']); yield 'B',t['tune_id']+' '+t['name'],t['tune_id'],m
def lib():
    M=[m for g in(mtd,session) for m in g() if len(m[3])>=MIN and len(codes(m[3][:,2]))]; print('melodies',collections.Counter(m[0] for m in M)); G=[set(codes(m[3][:,2],7).tolist()) for m in M]
    ix=collections.defaultdict(list); [ix[c].append(j) for j,g in enumerate(G) for c in g]; bad={}
    def test(p,why):
        c=collections.Counter(j for x in set(codes(p,7).tolist()) for j in ix.get(x,()))
        for j,n in c.items():
            if n>=2 and n>=.2*len(G[j]): bad.setdefault(j,why)
    T,_=pickle.load(open(OUT+'/plan.pkl','rb')); fs=sorted({t['file'] for t in T}); top=lambda N:(lambda N:N[np.r_[True,np.diff(N[:,0])>1e-6]] if len(N) else N)(N[np.lexsort((-N[:,2],N[:,0]))])
    for f in fs:
        z=np.load(f'{LAB}/{f}.npz'); F,N,Y=z['first'],z['notes'],z['melody']
        for i in range(len(F)-1): a,b=F[i],F[i+1]; test(top(N[a:b][Y[a:b]==1])[:,2],'training '+str(z['kinds'][i]).split(':')[0])
    from cmu_items import items
    for x in items():
        n=x['n']; J=x['J']
        if J['rule']=='tune': N=J['T'][J['y']==1]
        elif J['rule']=='band': N=J['T'][J['true']]
        else: k=[i for i in range(len(n)) if J['keys'][i] in J['truth']]; N=np.column_stack([n.start,n.dur,n.pitch])[k]
        if len(N): test(top(N)[:,2],'test')
    print('left out',collections.Counter((M[j][0],w) for j,w in bad.items())); M=[m for j,m in enumerate(M) if j not in bad]; pickle.dump(M,open(D+'/lib.pkl','wb')); print('kept',collections.Counter(m[0] for m in M),'works',len({m[2] for m in M if m[0]=='A'}))
def start():
    global M,C,O; M=pickle.load(open(D+'/lib.pkl','rb')); L=[np.unique(codes(m[3][:,2])) for m in M]; C=np.concatenate(L); O=np.concatenate([np.full(len(c),j) for j,c in enumerate(L)]); s=np.argsort(C,kind='stable'); C=C[s];O=O[s]
def fast(p):
    d=np.clip(np.diff(p),-24,24)+24
    return np.lib.stride_tricks.sliding_window_view(d,K)@(49**np.arange(K,dtype=np.int64)) if len(d)>=K else np.zeros(0,np.int64)
def job(L):
    import symusic; R=[]
    for name,b in L:
        try: s=symusic.Score.from_midi(b)
        except Exception: continue
        H=set()
        for t in s.tracks:
            if t.is_drum or len(t.notes)<12: continue
            a=t.notes.numpy(); q=a['time'].astype(np.int64)*24//max(s.ticks_per_quarter,1); p=a['pitch'].astype(np.int64); o=np.lexsort((-p,q)); q,p=q[o],p[o]; c=fast(p[np.r_[True,np.diff(q)>0]])
            l=np.searchsorted(C,c); r=np.searchsorted(C,c,side='right')
            for i,j in zip(l[r>l],r[r>l]): H.update(O[i:j].tolist())
        if H: R.append((name,sorted(H),b))
    return R
def scan():
    os.makedirs(D+'/hits',exist_ok=True); t=time.time(); n=0
    def chunks():
        nonlocal n; c=[]
        with tarfile.open(ROOT+'/data/lmd/lmd_full.tar.gz','r|gz') as z:
            for m in z:
                if m.isfile() and m.name.endswith('.mid') and m.size<=400_000:
                    n+=1; c.append((os.path.basename(m.name)[:-4],z.extractfile(m).read()))
                    if len(c)==200: yield c; c=[]
        yield c
    A=[]
    with Pool(6,start) as p:
        for r in p.imap_unordered(job,chunks()):
            for k,h,b in r: open(f'{D}/hits/{k}.mid','wb').write(b); A.append((k,h))
    pickle.dump(sorted(A),open(D+'/scan.pkl','wb')); start(); print('files',n,'with a melody',len(A),collections.Counter(M[j][0] for _,h in A for j in h),'%.0fs'%(time.time()-t))
if __name__=='__main__': globals()[sys.argv[1]]()
