"""The judge inside melodyline's own path, for the harnesses that name models as final.py does (hubblend.py, fresh.py, toys.py, final.py).
A name 'judge' (the whole line picked) or 'spans' (window by window), with ':16' to add round 16's lines, and 'paper:<x.npz>' for a model with the paper's step alone.
runj.py <script.py> <names...> runs a script of sh/ with these names understood."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,numpy as np
S=WORK+'/'; sys.path[:0]=[S+'final',SRC,S+'m101',S+'sh',S+'judge']
import melodyline.finder as F
from melodyline.notes import Notes
from melodyline.trees import Trees
from paperbars import carried
import jpick as pick
_find=F.find_melody; _T={}
def _trees(t):
    if t not in _T: z=np.load(SRC+'/melodyline/trees.npz' if t=='now' else t); _T[t]=(Trees.kept(z,'first'),Trees.kept(z,'second'))
    return _T[t]
def _chance(notes,clues,t): a,b=_trees(t); return b.chance(F.chances_around(notes,a.chance(clues)))
def lines(notes,r16=False):
    """The models' lines through ``notes``, by name."""
    clues=np.nan_to_num(F.note_clues(notes),nan=F.MISSING); q=_chance(notes,clues,S+'sh/r14.npz'); pap=lambda q:F.best_line(notes,carried(notes.start,notes.player,notes.bar,q,3,1.5))
    C={'now':F.best_line(notes,_chance(notes,clues,'now')),'r14':F.best_line(notes,q),'paper':pap(q)}
    if r16: q=_chance(notes,clues,S+'sh/r16.npz'); C['r16']=F.best_line(notes,q); C['paper16']=pap(q)
    return {k:np.array(sorted(v),int) for k,v in C.items()}
def finder(spec):
    how,*more=spec.split(':')
    def find(players,time_signature=(4,4)):
        if not any(players): return []
        notes=Notes.of(players,time_signature)
        if notes.alone.all(): return notes.source
        if how=='paper': a=_chance(notes,np.nan_to_num(F.note_clues(notes),nan=F.MISSING),more[0]); line=F.best_line(notes,carried(notes.start,notes.player,notes.bar,a,3,1.5))
        else:
            C=lines(notes,'16' in more); N=np.column_stack([notes.start,notes.dur,notes.pitch,notes.vel,notes.player]).astype(float)
            line=C[pick.whole(N,notes.bar,C)] if how=='judge' else pick.spans(N,notes.bar,C)
        return [notes.source[i] for i in sorted({*map(int,line),*np.flatnonzero(notes.alone).tolist()})]
    return find
def wrap(X):
    """Makes X.use (final.py's) understand the judge's names."""
    plain=X.use
    def use(t):
        if t.split(':')[0] in('judge','spans','paper'): X.F.find_melody=finder(t)
        else: X.F.find_melody=_find; plain(t)
    X.use=use
