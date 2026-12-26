"""The melodies to look for and those to keep away from.  lib.pkl = {song id: (melody as start,dur,pitch; its runs of 8 steps; kind)} from the practice files alone;
away.pkl = the runs of every exam song, the final exam's pieces and band songs, the Hub's songs, the nine popular songs and the four fresh pieces."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import glob,pickle,sys,gc,os,numpy as np
SH=WORK+'/sh'; os.chdir(SH); sys.path[:0]=[SH,SH+'/../m101',SH+'/../final']
gr=lambda p,k=8:(lambda iv:{tuple(iv[i:i+k]) for i in range(len(iv)-k+1) if len(set(iv[i:i+k]))>2})(np.diff(p).astype(int))
def line(N,y):
    """The marked notes, the highest at a moment, in time order."""
    d={}
    for s,l,p in N[y][:,:3]:
        z=round(s*12)
        if z not in d or d[z][2]<p: d[z]=(s,l,p)
    return np.array([d[z] for z in sorted(d)])
L={}; C={}   # C: every practice version's notes, all of them, as hashed runs, to tell a copy
allruns=lambda N:np.unique(np.array([hash(g) for g in gr(N[np.lexsort((-N[:,2],N[:,0]))][:,2])],np.int64))
for f in sorted(glob.glob('d*.pkl')):
    if f=='duo.pkl': continue
    for d in pickle.load(open(f,'rb')):
        if d[1][:3]=='dev': continue
        y=np.asarray(d[3]).astype(int)==1; C.setdefault(d[0],[]).append(allruns(np.asarray(d[2],float)))
        if y.sum()>len(L.get(d[0],((),))[0]): M=line(np.asarray(d[2],float),y); L[d[0]]=(M,d[1].split(':')[0])
    gc.collect(); print(f,len(L),flush=True)
L={i:(M,gr(M[:,2]),k) for i,(M,k) in L.items() if len(M)>=40}; pickle.dump(L,open('../real/lib.pkl','wb'),4); pickle.dump(C,open('../real/copies.pkl','wb'),4); print('songs to look for',len(L),flush=True)
A=[]
for f in sorted(glob.glob('exam*.pkl')):
    for d in pickle.load(open(f,'rb')):
        N=np.asarray(d[2],float); y=np.asarray(d[3]).astype(int)==1; A.append(gr(N[y][np.argsort(N[y][:,0],kind='stable')][:,2]))
    gc.collect(); print(f,len(A),flush=True)
from match import notes
for r in pickle.load(open('../m101/nine.pkl','rb')): ch,same=r[1][0],r[1][1]; A.append(gr(np.array(sorted(ch[same[0]]))[:,2]))
os.chdir('../final'); import pieces
for k in pieces.P:
    try: A.append(gr(pieces.known(k)[:,2]))
    except Exception as e: print('piece',k,repr(e)[:60])
for q,same,*_ in pickle.load(open('bands.pkl','rb')):
    c,_=notes(q); A.append(gr(np.array(sorted(c[tuple(same[0])]))[:,2]))
os.chdir(SH); import fresh
for k in('ode','elise','entertainer','lullaby'): A.append(gr(fresh.known(k)[:,2]))
from build6 import ours
for _,N,y,_ in ours(): A.append(gr(N[y][:,2]))
pickle.dump(A,open('../real/away.pkl','wb'),4); print('to keep away from',len(A),'LIBDONE',flush=True)
