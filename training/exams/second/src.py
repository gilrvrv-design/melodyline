"""For each piece, the part of one downloaded version that plays the written-out melody (pitches in order, any rhythm, any key): its line becomes the known melody.  src.py -> src.pkl"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,glob,os,pickle,numpy as np
from multiprocessing import Pool
sys.path[:0]=[WORK+'/m101',WORK+'/over/mini']; import mp; from match import notes
def line(N):
    """The top note at each start, and how much of the part is one note at a time."""
    d={}
    for s,l,p,v in N:
        k=round(s*12)
        if k not in d or d[k][2]<p: d[k]=(s,l,p)
    L=np.array([d[k] for k in sorted(d)]); return L,len(L)/len(N)
def fits(h,q):
    """How much of h, in order, each place of q ends (h whole, q from anywhere), best over keys: (score per end, key)."""
    best=None
    for tr in range(12):
        same=((q[None,:]-h[:,None]-tr)%12==0); D=np.zeros(len(q)+1); idx=np.arange(len(q)+1)
        for i in range(len(h)):
            c=np.empty(len(q)+1); c[0]=D[0]-.6; c[1:]=np.maximum(D[:-1]+np.where(same[i],1,-.8),D[1:]-.6); D=np.maximum.accumulate(c+.35*idx)-.35*idx
        if best is None or D.max()>best[0].max(): best=(D.copy(),tr)
    return best
def piece(k):
    h=mp.known(k)[:,2].astype(int); cand=[]
    for q in sorted(glob.glob(f'v/{k}__*.mid')):
        try: c,_=notes(q)
        except Exception: continue
        if not 40<=sum(map(len,c.values()))<=12000: continue
        for key,N in c.items():
            if len(N)<len(h): continue
            L,mono=line(N); p=L[:,2].astype(int); D,tr=fits(h,p); s=D.max()/len(h)
            if s>=.8: cand.append((mono>=.9,round(s,2),q,key,mono,D,L))
    if not cand: return k,None
    one={}
    for c in sorted(cand,key=lambda a:a[:2],reverse=True): one.setdefault(c[2],c)       # a file's best part
    return k,[span(h,*c) for c in list(one.values())[:8]]
def span(h,m,s,q,key,mono,D,L):
    ends=np.where(D[1:]>=.8*len(h))[0]; D2,_=fits(h[::-1],L[::-1,2].astype(int)); starts=len(L)-1-np.where(D2[1:]>=.8*len(h))[0]
    if m and len(L)<=4*len(h)+40: keep=np.ones(len(L),bool)       # a short song, one line: all of it
    else:
        keep=np.zeros(len(L),bool)
        for e in ends:
            if e+1<len(D)-1 and D[e+2]>D[e+1]: continue
            st=starts[starts<=e-len(h)//2]
            if len(st): keep[int(st.max()):int(e)+1]=True
    return q,key,s,mono,L[keep]
if __name__=='__main__':
    with Pool(1) as p: R=dict(p.map(piece,open('ok_all.txt').read().split(),chunksize=1))
    pickle.dump(R,open('src.pkl','wb'))
    for k,v in R.items(): print(f'{k:13}','no part plays it' if v is None else [(os.path.basename(x[0])[len(k)+2:30],x[2],len(x[4])) for x in v])
