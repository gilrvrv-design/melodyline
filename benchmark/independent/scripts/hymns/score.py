"""Scores systems on the drawn Lakh files with the judge of Melodyline's own exams. score.py <scratch> <me|cnn> <out.csv>"""
import sys,site,os,pickle,csv; sys.path.append(site.getusersitepackages()); S,WHO,OUT=sys.argv[1:4]; REPO=S+'/src/melodyline'; sys.path[:0]=[S+'/w/val',REPO+'/src',REPO+'/training',REPO+'/training/sources',REPO+'/training/exams/first']; import numpy as np
from multiprocessing import Pool
KEEP=NETS=None
def one(r):
    global KEEP,NETS
    import final as X; from match import match
    if KEEP is None: KEEP={k[0]:k[3] for k in pickle.load(open(S+'/w/pd/keep.pkl','rb'))}
    ks,T,P,pos,sig=X.read(f"{S}/w/pd/hits/{r['lakh_md5']}.mid"); y,info=match(KEEP[r['tune']],T); Y=np.where(y==1)[0]; key=[(T[i,0],int(T[i,2])%12) for i in Y]
    def judge(sel):
        hit=set();ex=0
        for i in sel:
            h=[j for j,(a,p) in enumerate(key) if abs(a-T[i,0])<.13 and p==int(T[i,2])%12]
            if h: hit.update(h)
            elif y[i]==0: ex+=1
        return 200*len(hit)/(len(key)+len(hit)+ex)
    if WHO=='me': L=X.picks(['now'],T,P,pos,sig)
    else:
        import cnn19 as C,torch; torch.set_num_threads(1); NETS=NETS or [C.Net(f'{S}/src/cnn/nn_kernels_{m}.pkl') for m in('mozart','pop')]; o=np.argsort(T[:,0],kind='stable'); L=[o[s] for n in NETS for s in C.select(n,T[o,2],T[o,0],T[o,1])]+[X.highest(T)]
    return [r['tune'],r['lakh_md5'],r['parts']]+[round(judge(s),2) for s in L]
if __name__=='__main__':
    R=list(csv.DictReader(open(S+'/w/pd/draw.csv')))
    with Pool(3 if WHO=='me' else 2) as p: O=p.map(one,R,chunksize=1)
    w=csv.writer(open(OUT,'w',newline='')); w.writerow(['tune','file','parts']+(['melodyline','highest'] if WHO=='me' else ['cnn_mozart','cnn_mozart_mono','cnn_pop','cnn_pop_mono','highest'])); w.writerows(O); print(WHO,len(O))
