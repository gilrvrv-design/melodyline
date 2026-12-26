"""The lines kept (s_<data>.pkl) as the judge's lessons (t_<data>.pkl): each line's numbers in every window and how right it is there. feat.py [files...]"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,glob,pickle,numpy as np
from multiprocessing import Pool
HERE=WORK+'/judge/'; sys.path.insert(0,HERE)
from lines import Piece,seen,right
from lm import fold
LM=pickle.load(open(HERE+'lm.pkl','rb'))
def lesson(t):
    i,kind,N,y,b,C=t; P=Piece(N,b); lm=LM[1-fold(i)]; F=[];R=[];K=[]      # the table that did not count this song
    for k,L in C.items(): F.append(seen(P,L,lm)); R.append(right(P,y,L)); K+=[k]*P.nw
    return i,kind,np.array(K),np.vstack(F),np.vstack(R),np.tile(np.arange(P.nw),len(C)),C,P.w.astype(np.int32)
if __name__=='__main__':
    with Pool(3) as p:
        for f in sys.argv[1:] or sorted(glob.glob(HERE+'s_*.pkl')):
            T=p.map(lesson,pickle.load(open(f,'rb')),chunksize=8); pickle.dump(T,open(f.replace('/s_','/t_'),'wb'),4); print(os.path.basename(f),len(T),'songs',sum(len(t[2]) for t in T),'rows',flush=True)
