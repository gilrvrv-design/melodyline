"""The mixture, through the real melodyline code: the generic model always, and the specialist the gate is sure of.
moemix.use('mix') or moemix.use('mix:<how much a sure specialist weighs>') sets what melodyline.finder.find_melody runs; any other name is as final/final.py reads it."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,numpy as np
S=WORK+'/'; sys.path[:0]=[SRC,S+'moe']
import melodyline.finder as F; from melodyline.trees import Trees; from gate import Gate,TYPES
_around=F.chances_around; NOW=SRC+'/melodyline/trees.npz'
FILES={'G':S+'sh/r14.npz','K':NOW,'B':S+'moe/B.npz','E':S+'moe/E.npz'}; SURE=1.0; LAST={}
def _load(t): z=np.load(NOW if t=='now' else t); return Trees.kept(z,'first'),Trees.kept(z,'second')
def weights(p,sure=SURE):
    """What each model weighs: the generic one 1; a specialist nothing while the gate is unsure (a third each), up to ``sure``."""
    return {'G':1.,**{t:sure*max(0.,(p[i]-1/3)*1.5) for i,t in enumerate(TYPES)}}
class _First:
    def chance(s,c): return c            # the clues go on: which models look at them is known once the notes are
class _Second:
    def __init__(s,M,gate,sure): s.M,s.gate,s.sure=M,gate,sure
    def around(s,notes,clues):
        w=weights(s.gate.chances(notes.start,notes.dur,notes.pitch,notes.player),s.sure); LAST.clear(); LAST.update(w)
        return [(w[k],k,_around(notes,s.M[k][0].chance(clues))) for k in s.M if w[k]>0]
    def chance(s,xs):
        L=0; W=0
        for w,k,x in xs: q=np.clip(s.M[k][1].chance(x),1e-6,1-1e-6); L=L+w*np.log(q/(1-q)); W+=w
        return 1/(1+np.exp(-L/W))
def use(t):
    if not t.startswith('mix'):
        if '+' in t: raise ValueError('use final.py for plain blends')
        F.chances_around=_around; W=_load(t)
    else:
        sure=float(t.split(':')[1]) if ':' in t else SURE; files=dict(FILES)
        for x in t.split(':')[2:]: k,f=x.split('='); files[k]=f      # mix:1:K=other.npz ; mix:1:E= leaves a specialist out
        M={k:_load(f) for k,f in files.items() if f}; sec=_Second(M,Gate(np.load(S+'moe/gate.npz')),sure); W=(_First(),sec); F.chances_around=sec.around
    F._trees=type('c',(),{'__call__':lambda s:W,'cache_clear':lambda s:None})()
def find_melody(players,time_signature=(4,4),spec='mix'): use(spec); return F.find_melody(players,time_signature)
