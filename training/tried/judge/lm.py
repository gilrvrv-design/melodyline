"""How melodies move, counted: for a step of a line (its interval, the time since the last note, how much of that time the last note sounded) how much likelier it is in a true melody than in a line that is none. lm.py -> lm.pkl from the lines kept (s_*.pkl): one table from each half of the songs, one from all."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,glob,pickle,hashlib,numpy as np
HERE=WORK+'/judge/'; fold=lambda i:int(hashlib.md5(str(i).encode()).hexdigest(),16)%2
def steps(N,L):
    """A line's steps as three small numbers each: interval, time class, sounding class."""
    L=np.sort(np.asarray(L,int)); s,d,p=N[L,0],N[L,1],N[L,2]; io=np.maximum(s[1:]-s[:-1],1e-3)
    return (np.clip(p[1:]-p[:-1],-12,12)+12).astype(int),np.digitize(io,[.3,.6,1.1,2.1,4.1]),np.digitize(d[:-1]/io,[.6,1.05])
def counted(lines):
    """Counts of the steps of (notes, line) pairs: alone, and after the step before."""
    U=np.ones(25*6*3); I=np.ones((25,25)); R=np.ones((6,6))
    for N,L in lines:
        if len(L)<3: continue
        iv,r,q=steps(N,L); np.add.at(U,iv*18+r*3+q,1); np.add.at(I,(iv[:-1],iv[1:]),1); np.add.at(R,(r[:-1],r[1:]),1)
    return np.log(U/U.sum()),np.log(I/I.sum(1,keepdims=True)),np.log(R/R.sum(1,keepdims=True))
def table(songs):
    """From songs (notes, answers, lines by name): the melodies' counts less those of the lines that are not it."""
    mel=[];non=[]
    for N,y,C in songs:
        t=set(np.where(y==1)[0].tolist()); mel.append((N,C['true']))
        for k,L in C.items():
            if (k[0]=='p' or k=='high') and len(L) and len(t&set(L.tolist()))<.2*len(L): non.append((N,L))
    return [a-b for a,b in zip(counted(mel),counted(non))]
def likely(T,N,L):
    """For each note of the line (the first one 0): its step's three numbers from table T."""
    o=np.zeros((len(L),3))
    if len(L)>2: iv,r,q=steps(N,L); o[1:,0]=T[0][iv*18+r*3+q]; o[2:,1]=T[1][iv[:-1],iv[1:]]; o[2:,2]=T[2][r[:-1],r[1:]]
    return o
if __name__=='__main__':
    S=[(t[0],t[2],np.asarray(t[3]).astype(int),t[5]) for f in sorted(glob.glob(HERE+'s_*.pkl')) for t in pickle.load(open(f,'rb'))]
    pickle.dump({h:table([s[1:] for s in S if h=='all' or fold(s[0])==h]) for h in(0,1,'all')},open(HERE+'lm.pkl','wb')); print(len(S),'songs counted')
