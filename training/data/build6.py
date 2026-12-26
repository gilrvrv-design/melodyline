"""Bands with a singer, from karaoke files: d6.pkl to practise on, exam6.pkl (whole artists, and those of the nine songs) kept apart."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import warnings; warnings.filterwarnings('ignore')
from clas import *
from build2 import gr
from truth import ours
NINE={'mariah_carey','abba','elvis_presley','beatles','roberto_carlos','christmas'}
def whole(r):
    ch,same,sig,f=r[1]; bar=sig[0]*4/sig[1]; k=norm(bar,None) if bar>0 else 1; ks=sorted(ch,key=lambda c:-len(ch[c]))[:15]; ks+=[same[0]] if same[0] not in ks else []
    N=np.array([(s*k,d*k,p,v,i) for i,c in enumerate(ks) for s,d,p,v in ch[c]],float); y=np.array([c in same for c in ks for _ in ch[c]]); N,y=order(N,y); return N,y,bar*k
def cut(N,y,b,a,w=160):
    m=(N[:,0]>=a)&(N[:,0]<a+w); N,y=N[m].copy(),y[m]; N[:,0]-=a; u=np.unique(N[:,4]); N[:,4]=np.searchsorted(u,N[:,4]); return N,y,b
def job(a):
    i,nm,r,exam=a; g=np.random.default_rng(i); out=[]
    try:
        N,y,b=whole(r)
        if not 2<=b<=6: return []
        t=N[y][:,0]; first,last=t[0],t[-1]
        for j in range(1 if exam else 2):
            a=np.floor((first+(0 if exam else g.random()*max(0,last-first-160)))/b)*b; M,z,_=cut(N,y,b,a)
            if z.sum()<40 or len(M)<100: continue
            if not exam:
                M[:,2]+=int(g.integers(-5,6))
                if g.random()<.35: M[z,2]+=12*int(g.choice([-1,-1,1]))
                if g.random()<.4: M[:,3]=80
                M,z=order(M,z)
            out.append((i,'band:'+nm,M,z,b,feats2(M,b)))
    except Exception as e: return [repr(e)[:70]]
    return out
if __name__=='__main__':
    K=pickle.load(open('../m101/big.pkl','rb')); K2=pickle.load(open('../m101/big2.pkl','rb')); who=lambda r:r[0].split('__')[0]; A=sorted({who(r) for r in K}-NINE); g=np.random.default_rng(11); n=round(len(A)/3); ex={A[i] for i in g.permutation(len(A))[:n]}
    ln=lambda r:(lambda w:gr(w[0][w[1]][:,2]))(whole(r)); nine=pickle.load(open('../m101/nine.pkl','rb')); kept=[ln(r) for r in nine]; copy=lambda g:any(len(g&e)>.2*max(min(len(g),len(e)),1) for e in kept); E=[r for r in K if who(r) in ex|NINE]; E9=[r for r in E if copy(ln(r))]; print('exam songs also among the nine, left out',[r[0][:50] for r in E9]); E=[r for r in E if r not in E9]
    kept+=[ln(r) for r in E]; hub=set().union(*[gr(N[y][:,2]) for _,N,y,_ in ours()])
    T=[r for r in K+K2 if who(r) not in ex|NINE|{'wham'}]; P=[r for r in T if not copy(ln(r)) and len(ln(r)&hub)<=8]; print('practice',len(P),'too like an exam song',len(T)-len(P),'exam',len(E),'artists',len({who(r) for r in P}),len({who(r) for r in E}))
    for J,f in(([(60000+i,'p',r,False) for i,r in enumerate(P)],'d6.pkl'),([(70000+i,'e',r,True) for i,r in enumerate(E)],'exam6.pkl')):
        with Pool(2) as p: R=[x for o in p.imap_unordered(job,J,chunksize=2) for x in o]
        print('failed',[x for x in R if isinstance(x,str)][:3]); R=[x for x in R if not isinstance(x,str)]; print(f,len(R),sum(len(d[2]) for d in R),flush=True); pickle.dump(R,open(f,'wb'),protocol=4)
