import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,numpy as np; sys.path[:0]=[SRC]
from melodyline.notes import Notes; from melodyline.clues import note_clues; from melodyline.context import chances_around; from melodyline.trees import Trees; from melodyline.finder import MISSING
TW=[60,60,67,67,69,69,67,65,65,64,64,62,62,60,60,60]*2; BASS=[48,52,53,52,50,48,47,48]*2
def notes(p,l=1.0,s=0.0): return [(s+i*l,l*0.9,x,80) for i,x in enumerate(p)]
def show(name,pl):
    n=Notes.of(pl,(4,4)); print(name)
    for f in sys.argv[1:]:
        k=np.load(f); a,b=Trees.kept(k,'first'),Trees.kept(k,'second'); c1=a.chance(np.nan_to_num(note_clues(n),nan=MISSING)); c2=b.chance(chances_around(n,c1)); hi=n.pitch>=60
        print(f"  {f[-12:]:12} first: high {c1[hi].mean():.2f} low {c1[~hi].mean():.2f}   second: high {c2[hi].mean():.2f} low {c2[~hi].mean():.2f}")
show('3 held bass first',[notes(TW[:8],s=4.0),[(0.0,4.0,36,80),*notes(BASS[:4],2.0,4.0)]])
show('3 without held note',[notes(TW[:8],s=4.0),notes(BASS[:4],2.0,4.0)])
show('3 without held, from 0',[notes(TW[:8]),notes(BASS[:4],2.0)])
show('twinkle 4 bars',[notes(TW[:16]),notes(BASS[:8],2.0)])
show('twinkle 8 bars',[notes(TW),notes(BASS,2.0)])
show('twinkle 8 bars, loudness varied',[[(s,d,p,70+10*(i%3)) for i,(s,d,p,v) in enumerate(notes(TW))],[(s,d,p,60) for s,d,p,v in notes(BASS,2.0)]])
show('twinkle 8 bars, bass in quarter notes',[notes(TW),notes(BASS+BASS,1.0)])
