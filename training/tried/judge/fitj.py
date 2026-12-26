"""The judge learned from the lessons (t_*.pkl): fitj.py [check]  ->  judge.pkl (trees over a line's numbers in a window, giving how right the line is there).
With 'check': two judges, each from half the songs, choose among the models' lines on the other half; printed by kind."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,glob,pickle,hashlib,time,collections,numpy as np
import warnings; warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingRegressor as HG
HERE=WORK+'/judge/'; fold=lambda i:int(hashlib.md5(str(i).encode()).hexdigest(),16)%2
MODS=['now','r14','paper']
def lessons():
    T=[t for f in sorted(glob.glob(HERE+'t_*.pkl')) for t in pickle.load(open(f,'rb'))]
    return T
def trees(F,R,seed=0,n=400):
    k=R[:,1]>0; y=2*R[k,0]/(R[k,1]+R[k,2]); return HG(max_iter=n,learning_rate=.06,max_leaf_nodes=31,min_samples_leaf=100,l2_regularization=5,max_features=.5,random_state=seed,early_stopping=False).fit(F[k],y)
def song_score(pred,F,how):
    """A line's score over its windows with notes of the piece."""
    w={'even':np.ones(len(pred)),'onsets':F[:,4],'line':F[:,0]+1e-9}[how]; return float((pred*w).sum()/w.sum())
sc=lambda r:2*r[0]/max(r[1]+r[2],1)
def choose(t,J,how='onsets',margin=0.,base='paper',mods=MODS):
    """For a song's lessons: each model's line's truth (tp, true, line), the whole line picked, the windows picked."""
    K,F,R,win=t[2],t[3],t[4],t[5]; P={m:J.predict(F[K==m]) for m in mods}; T={m:R[K==m] for m in mods}; S={m:song_score(P[m],F[K==m],how) for m in mods}
    best=max(mods,key=S.get); pick=best if S[best]>S[base]+margin else base
    A=np.array([P[m] for m in mods]); A[mods.index(base)]+=margin; j=A.argmax(0); span=sum(T[mods[j[w]]][w] for w in range(len(j)))
    return {m:T[m].sum(0) for m in mods},pick,T[pick].sum(0),span
if __name__=='__main__':
    T=lessons(); t0=time.time(); print(len(T),'songs',sum(len(t[2]) for t in T),'rows',collections.Counter(t[1].split(':')[0] for t in T),flush=True)
    if len(sys.argv)>1:
        H=[[t for t in T if fold(t[0])==h] for h in(0,1)]; J=[trees(np.vstack([t[3] for t in H[1-h]]),np.vstack([t[4] for t in H[1-h]]),h) for h in(0,1)]; print('fitted',round(time.time()-t0),'s',flush=True)
        for how in('even','onsets','line'):
            for margin in(0,.01,.03):
                G=collections.defaultdict(list)
                for h in(0,1):
                    for t in H[h]:
                        if all((t[2]==m).any() for m in MODS): one,pick,got,span=choose(t,J[h],how,margin); G[t[1].split(':')[0]].append(([one[m] for m in MODS]+[got,span],pick,max(sc(one[m]) for m in MODS),sc(one[pick])))
                print(f'\n{how} margin {margin}: kind, songs | '+' '.join(MODS)+' | whole pick, span pick | best of each song | picked the best | picks')
                tot=[]
                for k,v in sorted(G.items()):
                    s=np.sum([x[0] for x in v],0); ce=np.sum([max(x[0][:3],key=sc) for x in v],0); tot.append((s,ce,len(v)))
                    print(f"{k:8}{len(v):5} | "+' '.join(f'{sc(x):6.1%}' for x in s[:3])+' | '+' '.join(f'{sc(x):6.1%}' for x in s[3:])+f' | {sc(ce):6.1%} | {np.mean([x[3]>=x[2]-1e-9 for x in v]):5.0%} |',dict(collections.Counter(x[1] for x in v)))
                print('mean of kinds   | '+' '.join(f'{np.mean([sc(s[j]) for s,_,_ in tot]):6.1%}' for j in range(3))+' | '+' '.join(f'{np.mean([sc(s[j]) for s,_,_ in tot]):6.1%}' for j in(3,4))+f' | {np.mean([sc(c) for _,c,_ in tot]):6.1%}',flush=True)
    else:
        J=trees(np.vstack([t[3] for t in T]),np.vstack([t[4] for t in T])); pickle.dump(J,open(HERE+'judge.pkl','wb')); print('judge.pkl',os.path.getsize(HERE+'judge.pkl'),'bytes',round(time.time()-t0),'s')
