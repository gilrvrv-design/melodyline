"""The judge's lessons: build.py <data.pkl> <share> [most songs]  ->  judge/s_<data>.pkl ; a file already there is left."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
from cands import *
from multiprocessing import Pool
if __name__=='__main__':
    f,share=sys.argv[1],float(sys.argv[2]); most=int(sys.argv[3]) if len(sys.argv)>3 else 10**9; out=S+'judge/s_'+f
    if os.path.exists(out): sys.exit()
    r=np.random.default_rng(int(hashlib.md5(f.encode()).hexdigest(),16)%2**32); D=pickle.load(open(f,'rb'))
    J=[(d[0],d[1],np.asarray(d[2],float),d[3],d[4],d[5],int(r.integers(1<<30))) for d in D if d[1][:3]!='dev' and 40<=len(d[3])<=5000 and (np.asarray(d[3]).astype(int)==1).sum()>=20 and r.random()<share][:most]; del D
    with Pool(3,load) as p: T=p.map(learned,J,chunksize=4)
    pickle.dump(T,open(out,'wb'),4); print(f,len(T),'songs',sum(len(t[5]) for t in T),'lines',flush=True)
