"""Shared pieces: notes from an archive row, clues with and without parts, decoding."""
import os,sys,time,hashlib
for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ.setdefault(k,'1')
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
sys.path.insert(0,ROOT+'/melodyline/src')
import warnings; warnings.filterwarnings('ignore')
import numpy as np
from dataclasses import replace
from melodyline.notes import Notes
from melodyline.clues import note_clues
from melodyline.context import chances_around
from melodyline.path import best_line
from melodyline.trees import Trees
import melodyline.carrier as CR
OUT=ROOT+'/data/work'; LAB=ROOT+'/data/songs/labelled'
MISSING=-99.
OLD={'pop','cmu','folk','rag','cla','real'}
CAPS=dict(pop=250,cmu=200,folk=120,rag=400,cla=350,lied=300,orch=300,pdmx=200,band=400,duo=250,pair=250,few=400,many=300,lakh=100,ens=150,flat=150,cho=400,real=700)
NAMES=['d','d2','d5','d6','d8']+sorted(f'd9_{i}' for i in range(14))+sorted(f'd10_{i}' for i in range(14))+['d14_0','d14_1']
def fold(i): return int(hashlib.md5(str(i).encode()).hexdigest(),16)%2
def song(N,y,bar):
    """An archive song as the package's Notes; the labels in the same order."""
    N=np.asarray(N,float); o=np.lexsort((-N[:,2],N[:,0])); N=N[o]
    if N[0,0]<0: N[:,0]-=np.floor(N[0,0]/bar)*bar
    p=np.unique(N[:,4],return_inverse=True)[1].ravel()
    return Notes(start=N[:,0],dur=N[:,1],pitch=N[:,2],vel=N[:,3],player=p,bar=float(bar),source=[(0,int(i)) for i in o]),(None if y is None else np.asarray(y)[o])
def merged(n):
    m=replace(n,player=np.zeros(len(n),int)); m.__dict__['voice']=n.shared_voice; m.__dict__['shared_voice']=n.shared_voice; return m
def clean(c): return np.nan_to_num(c,nan=MISSING)
def logit(p): p=np.clip(p,1e-3,1-1e-3); return np.log(p/(1-p))
def carrier(n,chance,change):
    e=logit(chance); bar=n.bar_of(n.bar); E=CR._by_bar(e,bar,n.player,n.players); old=CR.CHANGE; CR.CHANGE=change
    try: return CR._carriers(E),bar
    finally: CR.CHANGE=old
def decode(n,chance,how,change=3.,lift=1.5):
    """The melody's positions. how: none, soft (as released), hard (only the carrier's notes)."""
    alone=np.flatnonzero(n.alone).tolist()
    if how=='none' or n.players<3: return sorted({*best_line(n,chance),*alone})
    lead,bar=carrier(n,chance,change); c=lead[bar]; mine=n.player==c
    if how=='soft':
        plays=np.zeros((bar.max()+1,n.players),bool); plays[bar,n.player]=True
        e=logit(chance)+np.where(mine,lift,-lift*plays[bar,c]); return sorted({*best_line(n,1/(1+np.exp(-e))),*alone})
    plays=np.zeros((bar.max()+1,n.players),bool); plays[bar,n.player]=True
    k=np.flatnonzero(mine|~plays[bar,c])
    s=Notes(n.start[k],n.dur[k],n.pitch[k],n.vel[k],n.player[k],n.bar,[(0,int(i)) for i in k])
    return sorted({*k[best_line(s,chance[k])].tolist(),*alone})
def kept(model):
    """A scikit-learn model as the package's trees."""
    sys.path.append(ROOT+'/melodyline/training/fit'); os.environ.setdefault('MELODYLINE_WORK',ROOT+'/data/songs/files'); from keep_trees import arrays
    return Trees.kept({'m.'+k:v for k,v in arrays(model).items()},'m')
