"""The judge at work: of several lines through a piece, the one it favours, whole or window by window. The judge compares two lines at a time where they differ (fitp.py)."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import pickle,numpy as np
from lines import Piece,seen
HERE=WORK+'/judge/'; J=[]
BASE,MARGIN='paper',.25      # the line kept unless another is favoured by more than MARGIN a window
def judge():
    if not J: J[:]=[pickle.load(open(HERE+'judgep.pkl','rb')),pickle.load(open(HERE+'lm.pkl','rb'))['all']]
    return J
def favours(N,b,C):
    """Each line's lead over the others in every window, and the piece."""
    from fitp import favour
    j,lm=judge(); P=Piece(N,b); return favour(j,{k:seen(P,L,lm) for k,L in C.items()},C,P.w),P
def whole(N,b,C,base=None,margin=None):
    """The name of the line chosen whole."""
    base=base or BASE; margin=MARGIN if margin is None else margin; D,P=favours(N,b,C); T={k:D[k].sum() for k in C}; best=max(T,key=T.get); return best if T[best]>T[base]+margin*P.nw else base
def spans(N,b,C,base=None,margin=None):
    """The line stitched of each window's favourite: positions in the piece."""
    base=base or BASE; margin=MARGIN if margin is None else margin; D,P=favours(N,b,C); ks=list(C); A=np.array([D[k]+(margin if k==base else 0) for k in ks]); j=A.argmax(0)
    return np.array(sorted({int(i) for n,k in enumerate(ks) for i in C[k] if j[P.w[i]]==n}),int)
def tried(N,b,C,margins,base=None):
    """For each margin: the whole line's name and the stitched line."""
    base=base or BASE; D,P=favours(N,b,C); ks=list(C); T={k:D[k].sum() for k in C}; best=max(T,key=T.get); o=[]
    for m in margins:
        A=np.array([D[k]+(m if k==base else 0) for k in ks]); j=A.argmax(0); o.append((best if T[best]>T[base]+m*P.nw else base,np.array(sorted({int(i) for n,k in enumerate(ks) for i in C[k] if j[P.w[i]]==n}),int)))
    return o
