"""exam3.py with the judge choosing among the models' lines:  examj.py <part>   (columns: today, r14, r14+paper, [r16, r16+paper,] judge's whole pick, judge's window picks, highest note)"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os
S=WORK+'/'; sys.path[:0]=[S+'sh',S+'judge']; os.chdir(S+'sh')
src=open(CODE+'/practice/exam3.py').read(); head,main=src.split("if __name__=='__main__':")
exec(head)
import cands,jpick as pick
def load(ms): cands.load(False)
def judge(N,y,b,X=None,within=False):
    X=feats2(N,b) if X is None else X; bb=(N[:,0]/b).astype(int); known=np.asarray(y).astype(int)>=0; y=np.asarray(y).astype(int)==1; sing=set(bb[y]); c=lambda k:f1(N,y,[i for i in k if (not within or bb[i] in sing) and known[i]])
    C=cands.chosen(N,b,cands.said(N,b,X)); T=pick.tried(N,b,C,(.06,.12,.25,.5)); w=T[0][0]; o=[c(L) for L in C.values()]+[c(C[k]) for k,_ in T]+[c(s) for _,s in T]+[c(high(N))]; return o+[np.array([list(C).index(w),0,0])]
MAIN=main.replace('Pool(4','Pool(3').replace('\n    ','\n').replace("for k,v in g.items(): v=np.array(v); s=v.sum(0);","for k,v in g.items(): v=np.array(v); n=3; pk=v[:,-1,0].astype(int); v=v[:,:-1]; s=v.sum(0); best=[max(range(n),key=lambda j:score(x[j])) for x in v]; print(f'{k:26} best of each song {score(sum(x[j] for x,j in zip(v,best))):6.1%}; the judge picked a best one in {np.mean([score(x[p])>=score(x[j])-1e-9 for x,p,j in zip(v,pk,best)]):4.0%}; picks',np.bincount(pk,minlength=n).tolist());")
MAIN=MAIN.replace('range(len(ms)+1)','range(len(next(iter(g.values()))[0])-1)')
if __name__=='__main__': sys.argv=[sys.argv[0],sys.argv[1],'x']; exec(MAIN)
