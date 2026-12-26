"""Real versions of practice songs: each downloaded file's melody told by matching a practice song's known melody onto it.
label.py -> ../sh/d14_<n>.pkl, records as build10.py's (song id, kind, notes, y, bar, clues); kinds real:few (1-2 players), real:mid (3-4), real:many (5+)."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import glob,pickle,sys,os,collections,hashlib,warnings,time; warnings.filterwarnings('ignore')
HERE=WORK+'/real'; SH=HERE+'/../sh'; os.chdir(SH); sys.path[:0]=[SH,SH+'/../m101']
import numpy as np,mido
from multiprocessing import Pool
from build6 import norm,order,feats2
from match import notes,match
gr=lambda p,k=8:(lambda iv:{tuple(iv[i:i+k]) for i in range(len(iv)-k+1) if len(set(iv[i:i+k]))>2})(np.diff(p).astype(int))
def top(N):
    d={}
    for s,l,p,v in N:
        z=round(s*12)
        if z not in d or d[z]<p: d[z]=p
    return [d[z] for z in sorted(d)]
def allruns(N): return np.unique(np.array([hash(g) for g in gr(N[np.lexsort((-N[:,2],N[:,0]))][:,2])],np.int64))
def start():
    global L,IDX,AWAY,COPY
    L=pickle.load(open(HERE+'/lib.pkl','rb')); IDX=collections.defaultdict(list)
    for i,(M,s,k) in L.items():
        for g in s: IDX[g].append(i)
    AWAY=collections.defaultdict(list)
    for j,s in enumerate(pickle.load(open(HERE+'/away.pkl','rb'))):
        for g in s: AWAY[g].append((j,len(s)))
    COPY=pickle.load(open(HERE+'/copies.pkl','rb'))
def drums(q): return any(x.type=='note_on' and x.channel==9 and x.velocity for t in mido.MidiFile(q,clip=True).tracks for x in t)
def one(q):
    import signal
    def late(*a): raise TimeoutError
    signal.signal(signal.SIGALRM,late); signal.alarm(40)
    try: return one_(q)
    except TimeoutError: return q,'took too long'
    finally: signal.alarm(0)
def one_(q):
    try:
        if os.path.getsize(q)>400_000: return q,'too short or too long'
        if '/lakh/' in q and drums(q): return q,'a Lakh file with drums (bands were had before)'
        c,sig=notes(q)
    except Exception as e: return q,'unreadable'
    ks=sorted([x for x in c if len(c[x])],key=lambda x:-len(c[x]))[:15]; T=np.array([(*n,p) for p,x in enumerate(ks) for n in c[x] if n[2]>=21],float)
    if not 60<=len(T)<=12000 or T[:,0].max()>4000: return q,'too short or too long'
    S=[gr(top(c[x])) for x in ks]+([gr(top(T[:,:4]))] if len(ks)>1 else [])   # each part's top line, and the top line of them all
    for s in S:                                                   # an exam song, a Hub song, a final exam piece: left alone
        a=collections.Counter(j for g in s for j in AWAY.get(g,()))
        if any(n>=8 and n>.2*min(len(s),m) for (j,m),n in a.items()): return q,'kept away: an exam or Hub song'
    cand=collections.Counter()
    for s in S:
        for i,n in collections.Counter(i for g in s for i in IDX.get(g,())).items():
            if n>=12 and n>.25*len(L[i][1]): cand[i]=max(cand[i],n/len(L[i][1]))
    if not cand: return q,'no practice song in it'
    best=None
    for i,_ in cand.most_common(3):
        r=match(L[i][0],T)
        if r is not None and r[1]['fit']>=.88 and r[1]['known']>=.3 and (best is None or r[1]['n']>best[1][1]['n']): best=(i,r)
    if best is None: return q,'the melody was not matched well'
    i,(y,info)=best; mine=allruns(T)
    if any(np.isin(v,mine).mean()>.5 for v in COPY[i]): return q,'a copy of the practice version'
    bar=sig[0]*4/sig[1]; k=norm(bar,None); b=bar*k
    if not 2<=b<=6: return q,'an odd bar'
    N=T.copy(); N[:,:2]*=k; N,y=order(N,np.asarray(y)); g=np.random.default_rng(int(hashlib.md5(q.encode()).hexdigest(),16)%2**32); t=N[y==1][:,0]; span=t[-1]-t[0]; out=[]
    for a0,a1 in([(t[0],t[0]+span/2),(t[0]+span/2,t[-1])] if span>=320 else [(t[0],t[-1])]):
        a=np.floor((a0+g.random()*max(0,a1-a0-160))/b)*b; m=(N[:,0]>=a)&(N[:,0]<a+160); n,z=N[m].copy(),y[m]; n[:,0]-=a; n[:,2]+=int(g.integers(-4,5)); ok=(n[:,2]>=21)&(n[:,2]<=108); n,z=n[ok],z[ok]
        u=np.unique(n[:,4]); n[:,4]=np.searchsorted(u,n[:,4])
        if (z==1).sum()<20 or len(n)>6000: continue
        out.append((i,'real:'+('few' if len(u)<=2 else 'mid' if len(u)<=4 else 'many'),n,z.astype(int),b,feats2(n,b).astype(np.float32)))
    if not out: return q,'too little melody in the stretch'
    return q,out,dict(song=i,kind=L[i][2],players=len(ks),drums=drums(q),fit=info['fit'],known=round(info['known'],2),runs=mine)
if __name__=='__main__':
    t0=time.time(); seen={hashlib.md5(open(f,'rb').read()).hexdigest() for d in('final/v','final/b','fresh/v','fresh') for f in glob.glob(HERE+'/../'+d+'/*.mid')}; Q=[]
    for f in sorted(glob.glob(HERE+'/v/*.mid'))+sorted(glob.glob(HERE+'/../lakh/g/*.mid'))+sorted(glob.glob(HERE+'/../lakh/x/**/*.mid',recursive=True)):
        h=hashlib.md5(open(f,'rb').read()).hexdigest()
        if h not in seen: seen.add(h); Q.append(f)
    print('files',len(Q),flush=True); why=collections.Counter(); kept=[]; by={}; n=0; tab=collections.Counter(); src=collections.Counter(); chunk=[]; info=[]; done=0
    with Pool(3,start) as p:
        for r in p.imap(one,Q,chunksize=8):
            done+=1
            if done%2000==0: print(done,'files',len(info),'kept',round(time.time()-t0),flush=True)
            if isinstance(r[1],str): why[r[1]]+=1; continue
            q,out,d=r
            if any(len(np.intersect1d(d['runs'],v))>.8*min(len(v),len(d['runs'])) for v in by.get(d['song'],[])): why['a second copy among the downloads']+=1; continue
            if d['drums'] and sum(v for k,v in tab.items() if k[1]=='drums')>=800: why['with drums, beyond the 800 taken (to spare the disk)']+=1; continue
            if d['drums']: out=out[:1]
            by.setdefault(d['song'],[]).append(d['runs']); chunk+=out; pl=d['players']; tab['1' if pl==1 else '2' if pl==2 else '3-4' if pl<=4 else '5+','drums' if d['drums'] else 'no drums']+=1; src[d['kind']]+=1; info.append((os.path.relpath(q,HERE),d['song'],d['kind'],pl,d['drums'],d['fit'],d['known'],len(out)))
            if len(chunk)>=400: pickle.dump(chunk,open(SH+'/d14_%d.pkl'%n,'wb'),4); n+=1; chunk=[]; print(n,'chunks',round(time.time()-t0),flush=True)
    if chunk: pickle.dump(chunk,open(SH+'/d14_%d.pkl'%n,'wb'),4)
    pickle.dump(info,open(HERE+'/info.pkl','wb'))
    print('left out',dict(why)); print('versions kept',len(info),'records',sum(x[7] for x in info),'songs',len(by)); print('by players and drums',sorted(tab.items())); print('matched from kinds',dict(src)); print('BUILT',round(time.time()-t0),'s',flush=True)
