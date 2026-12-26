"""The new songs again, so that playing one note at a time does not give the melody away: d5.pkl, and exam5.pkl of the songs kept apart."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
from clas import *
import synth
def thin(r,N,y):
    """The accompaniment as one line: of the notes that start together, one."""
    how=str(r.choice(['low','high','any'])); G=collections.defaultdict(list); [G[round(N[i,0]*12)].append(i) for i in np.where(~y)[0]]
    keep=[(max(g,key=lambda i:N[i,2]) if how=='high' else min(g,key=lambda i:N[i,2]) if how=='low' else int(r.choice(g))) for g in G.values()]
    k=y.copy(); k[keep]=True; return N[k].copy(),y[k]
def second(r,N,y,bar):
    """One pianist has it all; the other player a line of its own, and the melody at times."""
    N=N.copy(); N[:,4]=0
    if r.random()<.75: N,y=hand(r,N,y,0,1,bar)
    T=N[y][:,:3]; nb=int(N[-1,0]/bar)+1; A=synth.layer(r,T,synth.chords(T,bar,nb,r),bar,nb,T[:,2].mean()+r.choice([-5,-3,3,7,12]),str(r.choice(['arp','held','motif','fill','echo','third']))); O=N[N[:,4]==1]; last=-1; B=[]
    for s,d,p in sorted(A):
        if s>last+.05 and not ((O[:,0]<s+d-.05)&(O[:,0]+O[:,1]>s+.05)).any(): B.append((s,d,p,80,1)); last=s
    if B: y=np.r_[y,np.zeros(len(B),bool)]; N=np.vstack([N,np.array(B,float)]); N,y=order(N,y)
    return N,y
def dress(a):
    i,nm,N,y,b,how=a; r=np.random.default_rng(i*17+3); N=N.copy(); N[:,4]=(~y).astype(float); k=how or str(r.choice(['thin','second']))
    try:
        if k=='second': N,y=second(r,N,y,b)
        else:
            N,y=thin(r,N,y); h='bar' if how else str(r.choice(['bar','phrase','half','note','plain'])); u=N.copy(); u[:,0]*=4/b
            if h=='note': N,y=hand(r,N,y,0,1,b)
            elif h!='plain': N[:,4]=share(u,h,r)[:,4]
        return (i,nm.split(':')[0]+':'+k,N,y,b,feats2(N,b)) if y.sum()>=20 and len(N)>=60 else None
    except Exception as e: return repr(e)[:60]
if __name__=='__main__':
    D=pickle.load(open('d3.pkl','rb'))+pickle.load(open('d4.pkl','rb')); r=np.random.default_rng(5); swap=r.random(len(D))<.65
    J=[(d[0],*d[1:5],'') for d,s in zip(D,swap) if s]; K=[d for d,s in zip(D,swap) if not s]; del D
    E=[(d[0],*d[1:5],h) for d in pickle.load(open('exam3.pkl','rb')) if d[1].endswith(':plain') for h in('thin','second')]
    for A,f,X in((J,'d5.pkl',K),(E,'exam5.pkl',[])):
        with Pool(4) as p: R=p.map(dress,A,chunksize=8)
        print('failed',collections.Counter(x for x in R if isinstance(x,str)).most_common(3),sum(x is None for x in R)); R=[x for x in R if x and not isinstance(x,str)]+X
        print(f,len(R),sum(len(d[2]) for d in R),collections.Counter(d[1].split(':')[0]+':'+('one line' if d[1].split(':')[1] in('thin','second') else 'as before') for d in R),flush=True); pickle.dump(R,open(f,'wb'),protocol=4)
