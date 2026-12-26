"""PDMX songs for practice (d4.pkl), none like a song of any exam."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
from build3 import *
def pv(a):
    i,(t,w,V,B,bar)=a
    try:
        V=np.array(V,float);B=np.array(B,float); k=norm(bar,None); V[:,:2]*=k;B[:,:2]*=k;bar*=k
        N=np.vstack([np.c_[V,np.full(len(V),80),np.zeros(len(V))],np.c_[B,np.full(len(B),80),np.ones(len(B))]]); y=N[:,4]==0; N,y=order(N,y)
        a=np.floor(N[y][0,0]/bar)*bar; w=(N[:,0]>=a)&(N[:,0]<a+160); N,y=N[w],y[w]; N[:,0]-=a
        return (N,y,bar) if y.sum()>=40 and (~y).sum()>=40 and 2<=bar<=6 else 'short'
    except Exception as e: return repr(e)[:50]
if __name__=='__main__':
    K=pickle.load(open('pdmx.pkl','rb'))
    with Pool(2) as p: R=p.map(pv,list(enumerate(K)),chunksize=16)
    print(collections.Counter(r if isinstance(r,str) else 'read' for r in R)); E=pickle.load(open('exam3.pkl','rb'))
    bad=set().union(*[ln(d[2],d[3]) for d in E if d[1]=='lied:plain'],*[ln(N,y) for _,N,y,_ in ours()]); old={'/'.join(l.strip().split('/')[-4:-1]) for l in open(S+'/lied/pick.txt')}
    for q in L:
        if where(q) in old:
            v=first(q)[1]
            if not isinstance(v,str): bad|=ln(v[0],v[1])
    for q in SEALED[:50]:
        T=read(q)
        if 'MELODY' in T: bad|=gr(T['MELODY'][:,2])
    seen=set(); J=[]
    for i,r in enumerate(R):
        if isinstance(r,str): continue
        g=ln(r[0],r[1])
        if len(g&bad)>2 or len(g&seen)>.3*max(len(g),1): continue
        seen|=g; J.append((50000+i,'pdmx',*r,''))
    with Pool(2) as p: D=p.map(dress,J,chunksize=8)
    print('d4.pkl',len(D),sum(len(d[2]) for d in D),collections.Counter(d[1] for d in D),flush=True); pickle.dump(D,open('d4.pkl','wb'),protocol=4)
