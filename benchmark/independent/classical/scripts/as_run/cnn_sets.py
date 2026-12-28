"""The CNN on the sets where the benchmark has no score for it. cnn_sets.py <set> ..."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tests import *
import cnn19 as C,time
def picks(it,N):
    n=it['n']; u=4/it['sig'][1]; o=np.argsort(n.start,kind='stable'); return [score(it,[int(o[i]) for i in s]) for w in('mozart','pop') for s in C.select(N[w],n.pitch[o],n.start[o]*u,n.dur[o]*u)]
def items(st):
    if st=='themes':
        import themes_test as TT; TT.init()
        for k,X in sorted(pickle.load(open(TT.D+'/setA.pkl','rb')).items()): yield TT.build(k,X)
    else: yield from (pickle.load(open(OUT+'/cmu.pkl','rb'))[0] if st=='cmu' else [x for x in pickle.load(open(OUT+'/tests2.pkl','rb')) if x['set'].startswith(st)])
if __name__=='__main__':
    N={w:C.Net(w) for w in('mozart','pop')}
    for st in sys.argv[1:]:
        t=time.time(); R=[(it['name'],it['players'],it['unit'],picks(it,N)) for it in items(st)]; pickle.dump(R,open(f'{OUT}/cnn_{st.replace(" ","_")}.pkl','wb')); print(st,len(R),dict(zip(['mozart','mozart_mono','pop','pop_mono'],np.mean([r[3] for r in R],0).round(1))),'%.0fs'%(time.time()-t),flush=True)
