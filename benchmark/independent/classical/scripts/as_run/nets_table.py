"""Networks on CMU, orchestra and symphonies, movements counted once, intervals by work."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from review_report import *
for k,m,f in(('cmu',s=='cmu','cmu'),('orchestra',hp,'hauptstimme'),('symphonies',s=='mctl','mctl')):
    nm=[x['name'] for x,q in zip(Z,m) if q]; C=pickle.load(open(f'{OUT}/cnn_{f}.pkl','rb')); L=pickle.load(open(f'{OUT}/lstom_released_{f}.pkl','rb')); assert [r[0] for r in C]==nm==[r[0] for r in L]
    A=np.column_stack([SH[m],np.array([r[3] for r in C]),np.array([r[3] for r in L])]); w=np.array([1/(mv[m]==a).sum() for a in mv[m]]) if k!='cmu' else np.ones(len(A)); print(k,len(A),'ours %.1f'%((A[:,0]*w).sum()/w.sum()))
    for i,n in enumerate(['cnn mozart','cnn mozart_mono','cnn pop','cnn pop_mono','lstom','lstom mono'],1): print('   %-16s %.1f  ours ahead %s'%(n,(A[:,i]*w).sum()/w.sum(),f_(ld(A[:,0]-A[:,i],u[m],w))) if 0 else '   %-16s %.1f  ours ahead %+.1f (%.1f to %.1f)'%(n,(A[:,i]*w).sum()/w.sum(),*ld(A[:,0]-A[:,i],u[m],w)))
