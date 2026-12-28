"""The Lakh versions told by another version of the song, which round 14 left out: d17_<n>.pkl. See tried/carried/RULES.md."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
import glob,pickle,collections
import build9 as B
from multiprocessing import Pool
MOST=3
def left(a):
    """A song's versions told by another version, without those round 14 took."""
    i,s=a; r=B.told((i,s)); L=sorted(r[2],key=lambda o:(o[0]>3,o[1])); took=L[:1]+[o for o in L[1:] if o[0]<=3][:1]
    rest=sorted([o for o in L if o[2]=='version' and not any(o is t for t in took)],key=lambda o:o[0])[:MOST]
    return [B.cutout((200000+i*10+2+n,o,False)) for n,o in enumerate(rest)]
if __name__=='__main__':
    have={d[0]-20000 for f in glob.glob('d9_*.pkl') for d in pickle.load(open(f,'rb'))}
    J=[(i,s) for i,s in enumerate(B.songs()) if i in have]
    with Pool(3) as p: R=[x for r in p.imap(left,J,chunksize=8) for x in r if x]
    R=[(x[0]//10,)+x[1:] for x in R]; print('versions',len(R),'songs',len({x[0] for x in R}),collections.Counter(x[1] for x in R),'notes',sum(len(x[2]) for x in R))
    for n in range(0,len(R),500): pickle.dump(R[n:n+500],open(f'd17_{n//500}.pkl','wb'),4)
