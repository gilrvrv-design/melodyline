"""Lakh files told by their words that also have one track named as the melody or the voice: is it the singer's? agree.py lakh.pkl out.pkl"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import pickle,collections,mido
from multiprocessing import Pool
from lakh import MEL,NOT
def named(q):
    """The one part (track, channel) named as the melody or the voice, or None; and every track's name."""
    m=mido.MidiFile(q,clip=True); parts=collections.Counter(); names={}
    for i,t in enumerate(m.tracks):
        for x in t:
            if x.type=='note_on' and x.velocity and x.channel!=9: parts[i,x.channel]+=1
            if x.type=='track_name': names.setdefault(i,x.name.strip())
    c=[k for k in parts if MEL.search(names.get(k[0],'')) and not NOT.search(names[k[0]]) and parts[k]>=60]
    return (c[0] if len(c)==1 and len(parts)>=2 else None),names,len(c)
def one(a):
    q,r=a
    try: c,names,n=named(q)
    except Exception: return None
    return q,c,n,(c in [tuple(x) for x in r[2]]) if c else None,names.get(c[0]) if c else None
if __name__=='__main__':
    R=pickle.load(open(sys.argv[1],'rb')); J=[(q,r) for q,r in R.items() if not isinstance(r,str) and r[0]=='words']
    with Pool(3) as p: O=[o for o in p.imap_unordered(one,J,chunksize=32) if o]
    pickle.dump(O,open(sys.argv[2],'wb')); H=[o for o in O if o[1]]
    print('told by words',len(O),'| no such name',sum(o[2]==0 for o in O),'| several',sum(o[2]>1 for o in O),'| one named track',len(H),'| it is the singer in',sum(o[3] for o in H),f'({sum(o[3] for o in H)/max(1,len(H)):.1%})')
    print('names that were wrong:',collections.Counter(o[4].lower()[:20] for o in H if not o[3]).most_common(12))
