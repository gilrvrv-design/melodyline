"""Short pieces: a few bars cut from the songs already learned from, so that a song of a few bars is nothing new. d15_<n>.pkl, kinds short:<kind>."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import warnings; warnings.filterwarnings('ignore')
import pickle,sys,glob,numpy as np
from multiprocessing import Pool
from base import feats2
TAKE={'d.pkl':(1,2),'d2.pkl':(1,2),'d5.pkl':(.5,1),'d6.pkl':(.5,1),'d8.pkl':(1,1)}   # share of a file's songs, cuts of each; the rest .15, 1
def cut(a):
    i,kind,N,y,b,seed=a; r=np.random.default_rng(seed); bars=int(N[-1,0]//b)+1; n=int(r.integers(2,7))
    if bars<=n: return None
    for _ in range(8):
        t=b*int(r.integers(0,bars-n)); w=(N[:,0]>=t)&(N[:,0]<t+n*b); m=y[w]
        if (m==1).sum()>=5 and (m==0).sum()>=3: break
    else: return None
    M=N[w].copy(); M[:,0]-=t; M[:,1]=np.minimum(M[:,1],n*b-M[:,0]); M[:,4]=np.unique(M[:,4],return_inverse=True)[1]
    return i,'short:'+kind.split(':')[0],M,m,b,feats2(M,b).astype(np.float32)
if __name__=='__main__':
    files=sorted(glob.glob('d.pkl')+glob.glob('d2.pkl')+glob.glob('d5.pkl')+glob.glob('d6.pkl')+glob.glob('d8.pkl')+glob.glob('d10_*.pkl')); r=np.random.default_rng(15); out=[]; k=0
    with Pool(3) as p:
        for f in files:
            share,cuts=TAKE.get(f,(.15,1)); jobs=[(d[0],d[1],np.asarray(d[2],float),np.asarray(d[3]).astype(int),d[4],int(r.integers(1<<30))) for d in pickle.load(open(f,'rb')) if d[1][:3]!='dev' and r.random()<share for _ in range(cuts)]
            out+=[x for x in p.map(cut,jobs,chunksize=16) if x]; print(f,len(jobs),len(out),flush=True)
            while len(out)>=3000: pickle.dump(out[:3000],open(f'd15_{k}.pkl','wb'),4); out=out[3000:]; k+=1
    pickle.dump(out,open(f'd15_{k}.pkl','wb'),4); print('BUILT',flush=True)
