"""Two players: solo pieces with piano, band songs cut down to the singer and one other, and other versions of songs whose melody is known. d8.pkl, and exam8.pkl kept apart. A note's y is -1 where nobody said."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import os,sys,glob,collections,warnings; warnings.filterwarnings('ignore')
from build6 import *
M101=os.path.abspath('../m101'); sys.path.append(M101)
def unknown(N,y,b):
    bar=(N[:,0]/b).astype(int); q=y.astype(int); q[~np.isin(bar,np.unique(bar[y]))]=-1; return q
def window(N,y,b,g,exam,w=160):
    t=N[y][:,0]; a=np.floor((t[0]+(0 if exam else g.random()*max(0,t[-1]-t[0]-w)))/b)*b; m=(N[:,0]>=a)&(N[:,0]<a+w); N,y=N[m].copy(),y[m]; N[:,0]-=a; return N,y
def vary(N,y,g,exam):
    if exam: return N,y
    N[:,2]+=int(g.integers(-5,6)); m=y==1
    if g.random()<.2: N[m,2]+=12*int(g.choice([-1,1]))
    if g.random()<.6: N[:,3]=80
    return order(N,y)
def two(V,B,bar,i,exam,how,tag):
    g=np.random.default_rng(i); k=norm(bar,None); V=np.array(V,float)[:,:3];B=np.array(B,float)[:,:3]; V[:,:2]*=k;B[:,:2]*=k; b=bar*k
    if not 2<=b<=6: return []
    top={}
    for r in V:
        z=round(r[0]*12)
        if z not in top or top[z][2]<r[2]: top[z]=r
    V=np.array([top[z] for z in sorted(top)]); N=np.vstack([np.c_[V,np.full(len(V),80),np.zeros(len(V))],np.c_[B,np.full(len(B),80),np.ones(len(B))]]); y=N[:,4]==0; N,y=order(N,y); N,y=window(N,y,b,g,exam)
    if y.sum()<40 or (~y).sum()<40: return []
    if how=='pass': N,y=hand(g,N,y,0,1,b)
    elif how=='trade': u=N.copy(); u[:,0]*=4/b; N[:,4]=share(u,'phrase',g)[:,4]
    N,y=vary(N,y,g,exam); return [(i,tag+':'+how,N,unknown(N,y,b),b,feats2(N,b))]
def solo(a):
    i,(t,w,V,B,bar),how,exam=a
    try: return two(V,B,bar,i,exam,how or str(np.random.default_rng(i+1).choice(['pass','pass','trade','plain'])),'duo')
    except Exception as e: return [repr(e)[:70]]
def pair(a):
    i,r,how,exam=a; g=np.random.default_rng(i+9)
    try:
        ch,same,sig,_=r[1]; n=len(ch[same[0]]); C=[c for c in ch if c not in same and len(ch[c])>.5*n and np.mean([x[2] for x in ch[c]])>45]
        if not C: return []
        return two(ch[same[0]],ch[C[int(g.integers(len(C)))]],sig[0]*4/sig[1],i,exam,how or str(g.choice(['pass','pass','trade'])),'pair')
    except Exception as e: return [repr(e)[:70]]
def version(a):
    os.chdir(M101); from match import match,notes; from check import K,S,mel
    i,j,q,exam=a
    try:
        ch,same,_,_=K[S[j][0]]; tc,sig=notes('../m101/'+q); ks=sorted(tc,key=lambda c:-len(tc[c]))[:15]; T=[(*n,p) for p,c in enumerate(ks) for n in tc[c] if n[2]>=21]
        if not 80<=len(T)<=12000: return []
        r=match(mel(ch,same),T)
        if r is None or r[1]['fit']<.9 or r[1]['known']<.35: return []
        bar=sig[0]*4/sig[1]; k=norm(bar,None); N=np.array(T,float); N[:,:2]*=k; b=bar*k; y=r[0]
        if not 2<=b<=6: return []
        N,y=order(N,y)
        return [(i,('few' if len(ks)<=2 else 'many')+':version',*stretch(ks,T,r[0],k,b,i,exam))]
    except Exception as e: return [repr(e)[:70]]
def stretch(ks,T,y,k,b,i,exam):
    N=np.array(T,float); N[:,:2]*=k; N,y=order(N,y); g=np.random.default_rng(i); t=N[y==1][:,0]; a=np.floor((t[0]+(0 if exam else g.random()*max(0,t[-1]-t[0]-160)))/b)*b
    m=(N[:,0]>=a)&(N[:,0]<a+160); N,y=N[m].copy(),y[m]; N[:,0]-=a; u=np.unique(N[:,4]); N[:,4]=np.searchsorted(u,N[:,4]); N,y=vary(N,y,g,exam); return N,y,b,feats2(N,b)
if __name__=='__main__':
    import json; who=lambda r:r[0].split('__')[0]; ln=lambda r:(lambda w:gr(w[0][w[1]][:,2]))(whole(r))
    K1=pickle.load(open('../m101/big.pkl','rb')); K2=pickle.load(open('../m101/big2.pkl','rb')); nine=pickle.load(open('../m101/nine.pkl','rb')); A=sorted({who(r) for r in K1}-NINE); g=np.random.default_rng(11); ex={A[i] for i in g.permutation(len(A))[:round(len(A)/3)]}|NINE|{'wham',''}
    held=[r for r in K1+K2 if who(r) in ex]+nine; hg=[ln(r) for r in held]; copy=lambda g:any(len(g&e)>.2*max(min(len(g),len(e)),1) for e in hg); hub=set().union(*[gr(N[y][:,2]) for _,N,y,_ in ours()])
    P=[r for r in K1+K2 if who(r) not in ex and not copy(ln(r)) and len(ln(r)&hub)<=8]
    D=pickle.load(open('duo.pkl','rb')); dg=[gr(np.array(sorted(x[2]))[:,2]) for x in D]; o=np.random.default_rng(21).permutation(len(D)); X=[int(i) for i in o[:100]]; xg=[dg[i] for i in X]; old=[gr(d[2][d[3]][:,2]) for f in('exam3.pkl',) for d in pickle.load(open(f,'rb')) if d[1].endswith('plain')]
    alike=lambda g,L:any(len(g&e)>.2*max(min(len(g),len(e)),1) for e in L); Y=[int(i) for i in o[100:] if not alike(dg[i],xg) and not alike(dg[i],old) and len(dg[i]&hub)<=4]
    print('bands: practice',len(P),'exam',len(held),'| solo and piano: practice',len(Y),'exam',len(X),flush=True)
    SR=json.load(open('../m101/src.json')); okay={r[0] for r in P}; away={r[0] for r in held}; vj=[(int(os.path.basename(q).split('__')[0]),'ver/'+os.path.basename(q)) for q in sorted(glob.glob('../m101/ver/*.mid'))]
    jobs=[('solo',solo,[(80000+n,D[i],'',False) for n,i in enumerate(Y*2)],[(90000+n*2+k,D[i],h,True) for n,i in enumerate(X) for k,h in enumerate(('pass','plain'))]),
     ('pair',pair,[(100000+n,r,'',False) for n,r in enumerate(P)],[(110000+n,r,'pass',True) for n,r in enumerate(held)]),
     ('version',version,[(120000+n,j,q,False) for n,(j,q) in enumerate(vj) if SR[j][0] in okay],[(130000+n,j,q,True) for n,(j,q) in enumerate(vj) if SR[j][0] in away])]
    TR=[];EX=[]
    for nm,fn,a,b in jobs:
        for J,out in((a,TR),(b,EX)):
            with Pool(3) as p: R=[x for o in p.imap_unordered(fn,J,chunksize=4) for x in o]
            print(nm,len(J),'->',sum(not isinstance(x,str) for x in R),[x for x in R if isinstance(x,str)][:2],flush=True); out+=[x for x in R if not isinstance(x,str)]
    pickle.dump(TR,open('d8.pkl','wb'),protocol=4); pickle.dump([(i,n,N,y,b,X) for i,n,N,y,b,X in EX],open('exam8.pkl','wb'),protocol=4); print(collections.Counter(d[1] for d in TR),collections.Counter(d[1] for d in EX),'ALLDONE',flush=True)
