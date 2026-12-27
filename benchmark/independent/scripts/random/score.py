"""Scores one system on the random Lakh songs with Melodyline's own band rule (final.band, unchanged). score.py <scratch> <me|cnn|lstom> <out.csv> [first n]"""
import sys,site,os,pickle,csv; sys.path.append(site.getusersitepackages()); A=(sys.argv+['']*4)[1:5]; S,WHO,OUT=A[:3]; NF=int(A[3] or 10**9); REPO=S+'/src/melodyline'; sys.path[:0]=[S+'/w/val',REPO+'/src',REPO+'/training',REPO+'/training/sources',REPO+'/training/exams/first']; import numpy as np
from multiprocessing import Pool
NETS=None; CN=['cnn_mozart','cnn_mozart_mono','cnn_pop','cnn_pop_mono']
def one(b,S=S,WHO=WHO):
    global NETS
    import final as X
    X.HERE=os.environ['MELODYLINE_WORK']+'/final'; me=globals().setdefault('_me',X.picks)
    def picks(ts,T,P,pos,sig):
        global NETS
        if WHO=='me': return me(['now'],T,P,pos,sig)
        if WHO=='lstom': import lstom_pick as LP; return LP.picks(T,os.environ['LSTOM'],os.environ['LSTOM_NETS'])+[X.highest(T)]
        import cnn19 as C,torch; torch.set_num_threads(1); NETS=NETS or [C.Net(f'{S}/src/cnn/nn_kernels_{m}.pkl') for m in('mozart','pop')]; o=np.argsort(T[:,0],kind='stable'); return [o[s] for n in NETS for s in C.select(n,T[o,2],T[o,0],T[o,1])]+[X.highest(T)]
    X.picks=picks
    rd=globals().setdefault('_rd',X.read); X.read=lambda q:rd(f'{S}/w/big/cand/'+os.path.basename(q))
    try: r=X.band((b[0].replace('\\','/'),b[1],b[2],['now'])); return [os.path.basename(b[0])[:-4],r[1],b[2]]+[round(100*x,2) for x in r[3]]
    except Exception as e: return [os.path.basename(b[0])[:-4],-1,repr(e)[:90]]
if __name__=='__main__':
    B=[b for _,b in pickle.load(open(S+'/w/big/draw.pkl','rb'))][:NF]
    n={'me':['melodyline'],'cnn':CN,'lstom':[]}[WHO]
    if WHO=='lstom': import lstom_pick; n=lstom_pick.COLS
    with Pool(2 if WHO=='cnn' else 4) as p: O=p.map(one,B,chunksize=1)
    w=csv.writer(open(OUT,'w',newline='')); w.writerow(['file','parts','label']+n+['highest']); w.writerows(o for o in O if o[1]>=0); print(WHO,'scored',sum(o[1]>=0 for o in O),'failed',[o for o in O if o[1]<0][:5])
