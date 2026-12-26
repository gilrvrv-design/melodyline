"""Lieder and orchestral movements for practice (d3.pkl), and those kept apart for the exam (exam3.pkl): whole composers, whole works."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
from songs import *
def ln(N,y): return gr(N[y][:,2])
OSEAL=('Beach','Schubert_D','Haydn','Boulanger','Beethoven_Op.55','Beethoven_Op.92','Brahms_Op.98','BWV.1049')
def first(q):
    try: r=song(q); return (q,view(q)) if not isinstance(r,str) and len(r[0])>=40 and len(r[1])>=60 and r[2]<=12 else (q,r if isinstance(r,str) else 'short')
    except Exception as e: return q,repr(e)[:60]
def orch(r,i,n,g):
    """A stretch of a movement: the marked melody one player's, the rest, thinned as a pianist would, the other's."""
    q,A,B,bar,_=r; k=norm(bar,None); A=A.copy();B=B.copy();A[:,:2]*=k;B[:,:2]*=k;bar*=k
    a=A[0,0]+(A[-1,0]-A[0,0])*i/n; a=np.floor(a/bar)*bar; T=A[(A[:,0]>=a)&(A[:,0]<a+120)]; O=B[(B[:,0]>=a)&(B[:,0]<a+120)]
    if len(T)<40: return None
    top=collections.defaultdict(int)
    for s,_,p in T: top[round(s*24)]=max(top[round(s*24)],p)
    T=np.array([t for t in T if t[2]==top[round(t[0]*24)]])  # one line: the higher where two were marked
    m={(round(s*24),int(p)%12) for s,_,p in T}; G=collections.defaultdict(dict)
    for s,d,p in O:
        if (round(s*24),int(p)%12) not in m: c=G[round(s*24)]; c[int(p)]=max(c.get(int(p),(0,0))[0],d),s
    P=[]
    for z in G.values():
        ps=sorted(z); keep=[ps[0]]; seen={ps[0]%12}
        for p in reversed(ps[1:]):
            if p%12 not in seen and len(keep)<5: keep.append(p); seen.add(p%12)
        P+=[(z[p][1],z[p][0],p,80,1) for p in keep]
    if len(P)<40: return None
    N=np.vstack([np.c_[T,np.full(len(T),80),np.zeros(len(T))],np.array(P,float)]); y=N[:,4]==0; N,y=order(N,y); N[:,0]-=a; return N,y,bar
def dress(a):
    i,nm,N,y,b,exam=a; r=np.random.default_rng(i*13+5); N=N.copy(); u=N.copy(); u[:,0]*=4/b
    if exam: h=exam
    else:
        h=str(r.choice(['bar','phrase','half','note','plain'])); N[:,2]+=int(r.integers(-5,6))
        if r.random()<.4: N[:,3]=np.clip(80+r.integers(-15,16,2)[N[:,4].astype(int)]+r.normal(0,4,len(N)),20,120)
    if h=='note': from_=hand(r,N,y,0,1,b); N,y=from_
    elif h!='plain': N[:,4]=share(u,h,r)[:,4]
    return i,nm+':'+h,N,y,b,feats2(N,b)
if __name__=='__main__':
    from data import hand
    old={'/'.join(l.strip().split('/')[-4:-1]) for l in open(S+'/lied/pick.txt')}
    with Pool(4) as p: R=p.map(first,L,chunksize=8)
    print(collections.Counter(r if isinstance(r,str) else 'read' for _,r in R).most_common(8)); R=[(q,v) for q,v in R if not isinstance(v,str)]
    who=lambda q:where(q).split('/')[0]
    C=sorted({who(q) for q,_ in R}-{o.split('/')[0] for o in old}); r=np.random.default_rng(77); sealed=set(); n=0
    for c in r.permutation(C):
        k=sum(who(q)==c for q,_ in R)
        if n+k<=100: sealed.add(c); n+=k
    X=[(q,v) for q,v in R if who(q) in sealed]; bad=set().union(*[ln(v[0],v[1]) for _,v in X],*[ln(v[0],v[1]) for q,v in R if where(q) in old]); hub=set().union(*[ln(N,y) for _,N,y,_ in ours()])
    def ok(q,v): g=ln(v[0],v[1]); return who(q) not in sealed and where(q) not in old and 'Reichardt' not in q and len(g&bad)<=.03*max(len(g),1)+1 and len(g&hub)<=2
    P=[(q,v) for q,v in R if ok(q,v)]; print('lieder: practice',len(P),'exam',len(X),'by',len(sealed),'composers')
    O=[o for o in pickle.load(open('orch.pkl','rb')) if len(o)==5 and o[4][0]>.9]; sl=lambda q:any(x in q for x in OSEAL); print('orchestra: practice',sum(not sl(o[0]) for o in O),'exam',sum(sl(o[0]) for o in O))
    J=[(20000+i,'lied',*v,'') for i,(q,v) in enumerate(P)]; E=[(30000+i,'lied',*v,h) for i,(q,v) in enumerate(X) for h in('plain','phrase','bar')]; z=40000
    for o in O:
        n=2 if sl(o[0]) else 4
        for i in range(n):
            v=orch(o,i,n,None); z+=1
            if v: (E.extend if sl(o[0]) else J.extend)([(z,'orch',*v,h) for h in(('plain','phrase','bar') if sl(o[0]) else ('',))])
    for A,f in((J,'d3.pkl'),(E,'exam3.pkl')):
        with Pool(4) as p: D=p.map(dress,A,chunksize=8)
        print(f,len(D),sum(len(d[2]) for d in D),collections.Counter(d[1] for d in D),D[0][5].shape,flush=True); pickle.dump(D,open(f,'wb'),protocol=4)
