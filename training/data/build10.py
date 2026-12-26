"""Breaks the tie between how many parts there are and what kind of music it is: music without a singer played by three to eight parts, bands with a singer on one part or two, and Bach's chorales. d10.pkl, and exam10.pkl from pieces kept apart."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import warnings; warnings.filterwarnings('ignore')
import collections,sys,hashlib,time
from build6 import *
sys.path.insert(0,SRC); from melodyline.notes import _voices
def rows(N,y): o=np.lexsort((-N[:,2],N[:,0])); return N[o],y[o]
def ensemble(N,y,b,g):
    """The melody on a part of its own, or passed by phrases between two or three; what goes with it on as many more as it has voices, up to five; at times a part that doubles the melody or the bass an octave away."""
    N=N.copy(); m=y==1; hands=1 if g.random()<.6 else int(g.integers(2,4)); ph=(N[:,0]/(b*int(g.choice([2,4])))).astype(int); r=g.integers(0,hands,ph.max()+1); part=np.zeros(len(N),int); part[m]=r[ph[m]]
    a=np.where(~m)[0]; v=_voices(N[a,0],N[a,0]+N[a,1],N[a,2]); k=int(g.integers(2,6)); mean=np.array([N[a[v==i],2].mean() for i in range(v.max()+1)]); q=np.unique(np.quantile(mean,np.linspace(0,1,k+1))[1:-1]); part[a]=hands+np.searchsorted(q,mean)[v]
    if hands>1 and g.random()<.5:                       # who has no melody now plays something else
        for i in a[g.random(len(a))<.3]:
            part[i]=(r[ph[i]]+1)%hands
    N[:,4]=part; y=y.copy(); top=part.max()+1
    def double(sel,lab,n):
        D=N[sel].copy(); D[:,2]+=12*int(g.choice([-1,1])); D[:,4]=n; return D,np.full(len(D),lab)
    add=[]
    if g.random()<.4: add.append(double(m,-1,top)); top+=1
    if g.random()<.3: add.append(double(part==part[a].max(),0,top))
    if add: N=np.vstack([N]+[x[0] for x in add]); y=np.concatenate([y]+[x[1] for x in add])
    if g.random()<.5: N[:,3]=80
    else: N[:,3]=np.clip(80+g.integers(-20,21,int(N[:,4].max())+1)[N[:,4].astype(int)]+g.normal(0,4,len(N)),20,120)
    return shuffled(N,y,g)
def shuffled(N,y,g):
    u,i=np.unique(N[:,4],return_inverse=True); N[:,4]=g.permutation(len(u))[i]; ok=(N[:,2]>=21)&(N[:,2]<=108); return rows(N[ok],y[ok])
def flat(N,y,b,g):
    """A band on one part or two, as in a piano reduction, the singer's notes among the others."""
    N=N.copy()
    if g.random()<.5: N[:,4]=0
    else: cut=float(g.integers(55,65)); N[:,4]=N[:,2]<cut
    N[:,3]=80; k=np.unique(np.c_[np.round(N[:,0]*12),N[:,2],N[:,4]],axis=0,return_index=True)[1]; o=np.array(sorted(k,key=lambda i:N[i,0])); y=np.array([max(y[(np.abs(N[:,0]-N[i,0])<.04)&(N[:,2]==N[i,2])]) for i in o]); return shuffled(N[o],y,g)
def do(a):
    i,how,N,y,b,exam=a[:6]; g=np.random.default_rng(i); y=np.asarray(y).astype(int); N=np.asarray(N,float)
    try:
        if how!='cho':
            if not exam: N=N.copy(); N[:,2]+=int(g.integers(-4,5))
            N,y=(ensemble if how=='ens' else flat)(N,y,b,g)
        elif not exam:
            N=N.copy(); N[:,2]+=int(g.integers(-4,5))
            if g.random()<.4: D=N.copy(); D[:,2]+=12*int(g.choice([-1,1])); D[:,4]+=4; N=np.vstack([N,D]); y=np.concatenate([y,np.where(y==1,-1,0)])
            N,y=shuffled(N,y,g)
        if (y==1).sum()<20 or len(N)>6000: return None
        return i,how+':'+str(a[6]),N,y,b,feats2(N,b).astype(np.float32)
    except Exception as e: return repr(e)[:90]
def chorale(q):
    from music21 import corpus
    try:
        s=corpus.parse(q); P=list(s.parts); ts=s.recurse().getElementsByClass('TimeSignature').first(); bar=float(ts.barDuration.quarterLength)
        if len(P)!=4 or not 2<=bar<=6: return None
        N=np.array([(float(n.offset),float(n.quarterLength),x.midi,80,j) for j,p in enumerate(P) for n in p.flatten().stripTies().notes for x in n.pitches if n.quarterLength>0],float); y=(N[:,4]==0).astype(int); N,y=rows(N,y); return q,N,y,bar
    except Exception as e: return None
if __name__=='__main__':
    t0=time.time(); from music21 import corpus; from exam3 import make,RSEAL,CSEAL; from build2 import gr
    with Pool(4) as p: C=[c for c in p.imap_unordered(chorale,[str(x) for x in corpus.getComposer('bach')],chunksize=4) if c]
    hub=set().union(*[gr(N[y][:,2]) for _,N,y,_ in ours()]); seen=set(); D=[]
    for c in sorted(C,key=lambda c:c[0]):                        # many chorales share a melody: each melody once, and all of it in practice or exam
        g=frozenset(gr(c[1][c[2]==1][:,2])); 
        if len(g&hub)>4 or any(len(g&s)>.3*max(1,min(len(g),len(s))) for s in seen): continue
        seen.add(g); D.append(c)
    print('chorales',len(C),'different',len(D),round(time.time()-t0),flush=True); J=[];X=[]
    for n,(q,N,y,b) in enumerate(D): (X if n%6==0 else J).append((400000+n,'cho',N,y,b,n%6==0,'bach'))
    n=0; got=collections.Counter()
    for f in('d.pkl','d2.pkl','d5.pkl','d8.pkl','d6.pkl')+tuple(f'd9_{k}.pkl' for k in range(1,14,4)):
        R=pickle.load(open(f,'rb')); first={}
        for d in R:
            k=d[1].split(':')[0]
            if k[:3]!='dev' and k!='many' and k!='few': first.setdefault((d[0],k),d)
        for (i,k),d in sorted(first.items(),key=lambda x:str(x[0])):
            how='flat' if k in('band','lakh') else 'ens'
            if k=='lakh' and got[k]>=500: continue
            got[k]+=1; J.append((500000+n,how,np.asarray(d[2]),np.asarray(d[3]).astype(int),d[4],False,k)); n+=1
        del R,first
    print('practice',got,round(time.time()-t0),flush=True)
    for i,q in enumerate(RSEAL+CSEAL): N,y,b=make(q,'one',np.random.default_rng(7000+i)); X.append((600000+i,'ens',N,y,b,True,'rag' if i<6 else 'classical'))
    for i,d in enumerate(d for d in pickle.load(open('exam3.pkl','rb')) if d[1].endswith('plain')): X.append((601000+i,'ens',d[2],d[3],d[4],True,d[1].split(':')[0]))
    for i,d in enumerate(pickle.load(open('exam6.pkl','rb'))): X.append((602000+i,'flat',d[2],d[3],d[4],True,'band'))
    import os
    with Pool(3) as p:
        if not os.path.exists('exam10.pkl'):
            R=[x for x in p.imap_unordered(do,X,chunksize=4) if x and not isinstance(x,str)]; pickle.dump(R,open('exam10.pkl','wb'),4); print('exam',len(R),flush=True)
        buf=[];n=0;c=collections.Counter();pl=collections.Counter();bad=[]
        for x in p.imap_unordered(do,J,chunksize=4):
            if isinstance(x,str): bad.append(x)
            elif x: buf.append(x); c[x[1]]+=1; pl[int(x[2][:,4].max())+1]+=1
            if len(buf)==400: pickle.dump(buf,open(f'd10_{n}.pkl','wb'),4); n+=1; buf=[]
        pickle.dump(buf,open(f'd10_{n}.pkl','wb'),4); print('practice',sum(c.values()),c,'players',sorted(pl.items()),'bad',len(bad),bad[:2],round(time.time()-t0),flush=True)
    print('BUILT')
