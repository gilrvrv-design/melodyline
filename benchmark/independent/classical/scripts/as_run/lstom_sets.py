"""LStoM on the sets. lstom_sets.py <released|bidirectional> <set> ...; for lakh it prints the recorded scores beside its own."""
import sys
from cnn_sets import *
import lstom as L
def picks(it,m):
    n=it['n']; u=4/it['sig'][1]; o=np.lexsort((n.pitch,np.round(n.start*u,4))); return [score(it,[int(o[i]) for i in s]) if len(s) else 0. for s in m.select(n.pitch[o],n.start[o]*u,n.dur[o]*u)]
if __name__=='__main__':
    v=sys.argv[1]; m=L.Model(v)
    for st in sys.argv[2:]:
        t=time.time(); R=[(it['name'],it['players'],it['unit'],picks(it,m)) for it in items(st)]; pickle.dump(R,open(f'{OUT}/lstom_{v}_{st}.pkl','wb')); print(v,st,len(R),'all, one',np.mean([r[3] for r in R],0).round(1),'%.0fs'%(time.time()-t),flush=True)
        if st=='lakh':
            B={r['lakh_md5']:r for r in csv.DictReader(open(BM+'/independent/random_scores.csv'))}; q=[(r[3],[float(B[r[0]][f'lstom_{v}_pitch'+x]) for x in('','_mono')]) for r in R if r[0] in B]; a=np.array(q); print('  recorded',a[:,1].mean(0).round(1),'mean gap per song',np.abs(a[:,0]-a[:,1]).mean(0).round(1),'agreement',[round(float(np.corrcoef(a[:,0,i],a[:,1,i])[0,1]),2) for i in(0,1)],flush=True)
