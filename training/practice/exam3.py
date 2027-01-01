"""The models side by side on music neither learned from: exam3.py <part> <model.pkl> ... ; parts: new, pop, piano, lied, hub"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
from songs import *
from fit2 import ctx2,P1
import music21
MS=[]; MORE=[]   # the models, and for each what its second trees are given beside the chances around (None: nothing)
def load(ms):
    """The models; one with a file of axes beside it (<model>.axes, tried/songwide) is told each song's place on them."""
    MS[:]=[pickle.load(open(m,'rb')) for m in ms]
    MORE[:]=[None]*len(ms)
    for i,m in enumerate(ms):
        if os.path.exists(m+'.sure'): sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tried','sure')); from sure import against_sure; MORE[i]=against_sure   # tried/sure
    for i,m in enumerate(ms):
        if os.path.exists(m+'.axes'):
            sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tried','songwide')); from wide import told; MS[i]=told(MS[i],pickle.load(open(m+'.axes','rb')))
def high(N):
    t={}
    for i in range(len(N)):
        g=round(N[i,0]*12)
        if g not in t or N[t[g],2]<N[i,2]: t[g]=i
    return list(t.values())
def judge(N,y,b,X=None,within=False):
    X=feats2(N,b) if X is None else X; o=[]; bb=(N[:,0]/b).astype(int); known=np.asarray(y).astype(int)>=0; y=np.asarray(y).astype(int)==1; sing=set(bb[y]); c=lambda k:f1(N,y,[i for i in k if (not within or bb[i] in sing) and known[i]])
    for (m1,m2),more in zip(MS,MORE): p=P1(m1,X); p=m2.predict_proba(ctx2(N,b,p) if more is None else np.hstack([ctx2(N,b,p),more(N[:,0],N[:,1],N[:,2],b,p)]))[:,1]; o.append(c(path(N,p,.5,.05,0)))
    return o+[c(high(N))]
def do(a):
    k=a[0]
    try:
        if k=='new': _,(i,nm,N,y,b,X)=a; return nm,i,judge(N,y,b,X,True)
        if k=='pop':
            _,i,q,h=a; T=read(q); r=np.random.default_rng(5000+i); N,y=two(T); N,y=order(clean(N,1,1,1),y)
            if h=='note': N,y=hand(r,N,y,0,1,4.)
            elif h!='plain': N=share(N,h,r)
            return 'pop:'+h,i,judge(N,y,4.)
        if k=='piano':
            _,i,q,h=a; r=np.random.default_rng(7000+i); N,y,b=make(q,h,r); return ('rag:' if i<6 else 'classical:')+h,i,judge(N,y,b)
        if k=='lied':
            _,i,N,y,b,h=a; r=np.random.default_rng(i); N=N.copy(); u=N.copy(); u[:,0]*=4/b
            if h!='plain': N[:,4]=share(u,h,r)[:,4]
            return 'art songs:'+h,i,judge(N,y,b,None,True)
        if k=='hub': _,nm,N,y,b=a; return 'hub:'+nm,0,judge(N,y,b)
    except Exception as e: return k,0,repr(e)[:80]
def lied(a):
    from music21 import converter
    i,q=a; s=converter.parse(q,format='musicxml'); ps=list(s.parts); nm=[(p.partName or '').lower() for p in ps]; v=[p for p,n in zip(ps,nm) if 'piano' not in n]; pi=[p for p,n in zip(ps,nm) if 'piano' in n]
    if len(v)!=1 or not pi: return None
    bar=float(s.recurse().getElementsByClass('TimeSignature').first().barDuration.quarterLength); g=lambda p,c:[(float(n.offset),float(n.quarterLength),x.midi,80,c) for n in p.flatten().stripTies().notes if n.quarterLength>0 and 'Harmony' not in n.classes and 'ChordSymbol' not in n.classes for x in n.pitches]
    N=np.array(sorted(set(g(v[0],0)+[x for p in pi for x in g(p,1)])),float); y=N[:,4]==0; N,y=order(N,y); a=np.floor(N[y][0,0]/bar)*bar; k=(N[:,0]>=a)&(N[:,0]<a+160); N,y=N[k],y[k]; N[:,0]-=a
    return None if y.sum()<30 or bar>12 else (i,N,y,2*bar if bar<2 else bar)
if __name__=='__main__':
    part=sys.argv[1]; ms=sys.argv[2:]
    if part in('new','one','band','eight','eightb','lakh','ten'): J=[('new',d) for d in pickle.load(open({'new':'exam3.pkl','one':'exam5.pkl','band':'exam6.pkl','eight':'exam8.pkl','eightb':'exam8.pkl','lakh':'exam9.pkl','ten':'exam10.pkl'}[part],'rb'))]
    if part=='pop': J=[('pop',i,q,h) for h in('plain','bar','note') for i,q in enumerate(SEALED[:50])]
    if part=='piano': J=[('piano',i,q,h) for h in('one','shared','fills') for i,q in enumerate(RSEAL+CSEAL)]
    if part=='lied':
        with Pool(4) as p: Z=[x for x in p.map(lied,list(enumerate(sorted(glob.glob(S+'/lied/x/*.mxl')))),chunksize=1) if x]
        J=[('lied',*z,h) for h in('plain','phrase','bar') for z in Z]
    if part=='hub': J=[('hub',nm,N,y,b) for nm,N,y,b in ours() if nm!='night-walk']
    with Pool(4,load,(ms,)) as p: R=p.map(do,J,chunksize=2)
    bad=[r for r in R if isinstance(r[2],str)]; print(part,'left out',len(bad),bad[:2]); g=collections.defaultdict(list); [g[r[0]].append(r[2]) for r in R if not isinstance(r[2],str)]
    for k,v in g.items(): v=np.array(v); s=v.sum(0); print(f"{k:26}{len(v):4} "+' '.join(f"{score(x):6.1%}" for x in s),'| songs better/worse than the first:',[(sum(score(x[j])>score(x[0])+.01 for x in v),sum(score(x[j])<score(x[0])-.01 for x in v)) for j in range(1,len(ms))])
    if part=='hub': print('mean',[f"{np.mean([score(np.array(v[0][j])) for v in g.values()]):.1%}" for j in range(len(ms)+1)])
