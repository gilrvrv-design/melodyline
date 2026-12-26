"""The second pop collection, asked the same: gen.pkl"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import glob,pickle,collections
from multiprocessing import Pool
from lakh import one
if __name__=='__main__':
    Q=sorted(glob.glob('../lakh/g/*.mid'))
    with Pool(2) as p: R=dict(p.imap_unordered(one,Q,chunksize=16))
    pickle.dump(R,open('gen.pkl','wb')); print(collections.Counter(r if isinstance(r,str) else r[0].split(':')[0] for r in R.values()),'parts',sorted(collections.Counter(min(r[4],6) for r in R.values() if not isinstance(r,str)).items()),'SCANNED')
