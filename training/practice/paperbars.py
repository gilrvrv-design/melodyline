"""The paper's step (Jiang and Dannenberg, 2019) over the notes' chances: bar by bar one player carries the melody, and changing player costs. ``carried`` gives the chances with the carrying player's notes raised and the others' lowered."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import numpy as np
def carried(start,player,bar,chance,switch,lift):
    ps=np.unique(player)
    if len(ps)<3 or lift==0: return chance
    q=np.clip(chance,1e-3,1-1e-3); ev=np.log(q/(1-q)); b=(start//bar).astype(int); b-=b.min(); nb=b.max()+1; col=np.searchsorted(ps,player)
    tot=np.zeros((nb,len(ps))); cnt=np.zeros((nb,len(ps))); np.add.at(tot,(b,col),ev); np.add.at(cnt,(b,col),1)
    S=np.where(cnt>0,tot/np.maximum(cnt,1),-4.)            # a player's bar: its notes' mean evidence; silent, little
    best=S[0].copy(); back=np.zeros((nb,len(ps)),int)
    for i in range(1,nb):
        stay=best; top=stay.argmax(); move=stay[top]-switch; back[i]=np.where(stay>=move,np.arange(len(ps)),top); best=np.maximum(stay,move)+S[i]
    who=np.empty(nb,int); who[-1]=best.argmax()
    for i in range(nb-1,0,-1): who[i-1]=back[i,who[i]]
    ev=ev+np.where(col==who[b],lift,-lift); return 1/(1+np.exp(-ev))
