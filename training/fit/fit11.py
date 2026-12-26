"""Learns as fit3.py does, from any number of songs, a step a process so that memory is given back between them:
fit11.py rows|halves|first|second <out.pkl> <caps as kind=n,...> <data.pkl> ...   (in that order; each keeps what it made beside <out.pkl>)"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import fit2,gc,os,sys,pickle,hashlib
from fit2 import *
FULL=1_600_000   # rows the last trees learn from: what memory holds
def fold(i): return int(hashlib.md5(str(i).encode()).hexdigest(),16)%2      # a song's every version in one half
def picked(y,kind,r): j=np.where(y>=0)[0]; return np.sort(r.permutation(j)[:cap(kind)])
def used(f): return [d for d in pickle.load(open(f,'rb')) if d[1][:3]!='dev' and fit2.CAPS.get(d[1].split(':')[0])]
def clean(x): return np.nan_to_num(np.asarray(x,np.float32),nan=-99)
def trees(A,Y,seed): return HG(max_iter=320,learning_rate=.07,max_leaf_nodes=31,min_samples_leaf=60,l2_regularization=5,max_features=.25,random_state=seed,early_stopping=False).fit(A,Y)
def around(a):
    N,b,p,j=a; return ctx2(N,b,p)[j].astype(np.float32)
def columns(A,w):
    """The rows ``w`` of the table on disk, in memory."""
    X=np.empty((len(w),A.shape[1]),np.float64,order='F')
    for c in range(0,A.shape[1],16): X[:,c:c+16]=A[w,c:c+16]
    return X
if __name__=='__main__':
    t=time.time(); step,out=sys.argv[1:3]; fit2.CAPS.update({k:int(v) for k,v in(x.split('=') for x in sys.argv[3].split(','))}); files=sys.argv[4:]; tick=lambda *a:print(step,*a,round(time.time()-t),'s',flush=True); R=out+'.rows.npy'
    if step=='rows':
        r=np.random.default_rng(0); A=[];Y=[];F=[];T=[]
        for f in files:
            for d in used(f):
                y=np.asarray(d[3]).astype(np.int8); j=picked(y,d[1],r); A.append(clean(d[5][j])); Y.append(y[j]==1); F.append(np.full(len(j),fold(d[0]),np.int8)); T.append((d[0],d[1],d[2],d[4],j,y[j]==1))
            gc.collect()
        pickle.dump(T,open(out+'.songs','wb'),4); A=np.vstack(A); Y=np.concatenate(Y); F=np.concatenate(F); o=np.argsort(F,kind='stable'); np.save(out+'.y.npy',np.r_[int((F==0).sum()),Y[o]])
        M=np.lib.format.open_memmap(R,'w+',np.float64,A.shape,fortran_order=True)   # a column after another; the half that is fold 0 first
        for c in range(0,A.shape[1],16): M[:,c:c+16]=A[o,c:c+16]
        M.flush(); tick(len(T),'versions',len({d[0] for d in T}),'songs',A.shape,'rows; by kind',dict(collections.Counter(d[1].split(':')[0] for d in T))); sys.exit()
    y=np.load(out+'.y.npy'); n0,Y=int(y[0]),y[1:].astype(bool); A=np.load(R,mmap_mode='r')
    if step=='halves':
        half=[]
        for k,w in((0,np.arange(n0,len(Y))),(1,np.arange(n0))): half.append(trees(columns(A,w),Y[w],k)); gc.collect(); tick(k)
        pickle.dump(half,open(out+'.halves','wb'))
    if step=='first':
        w=np.sort(np.random.default_rng(3).permutation(len(Y))[:FULL]); pickle.dump(trees(columns(A,w),Y[w],2),open(out+'.first','wb')); tick(len(w),'rows')
    if step=='second':
        half=pickle.load(open(out+'.halves','rb')); T=pickle.load(open(out+'.songs','rb')); oof=[]
        for f in files:
            for d in used(f): oof.append(half[fold(d[0])].predict_proba(clean(d[5]))[:,1])
            gc.collect()
        tick('said')
        with Pool(4) as q: C=q.map(around,[(d[2],d[3],p,d[4]) for d,p in zip(T,oof)],chunksize=8)
        tick('around'); m2=HG(max_iter=250,learning_rate=.06,max_leaf_nodes=24,min_samples_leaf=80,l2_regularization=5,max_features=.4,random_state=0,early_stopping=False).fit(np.vstack(C),np.concatenate([d[5] for d in T]))
        pickle.dump((pickle.load(open(out+'.first','rb')),m2),open(out,'wb')); tick('done')
