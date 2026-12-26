"""The Hub's duets as notes, each with the melody its notes are scored against (truth.py):
hub.npz, which hubblend.py reads. Run from the work folder's sh/."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import numpy as np
from truth import ours
if __name__=='__main__':
    np.savez('hub.npz',d=np.array([x for x in ours() if x[0]!='night-walk'],dtype=object))
