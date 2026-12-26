"""Where a file has both: is the part named melody the one the words fit?"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import glob,random,sys,collections,mido
from multiprocessing import Pool
import keep; from lakh import MEL,NOT
def one(q):
    try:
        m=mido.MidiFile(q,clip=True); names={}; parts=collections.Counter()
        for i,t in enumerate(m.tracks):
            for x in t:
                if x.type=='track_name': names.setdefault(i,x.name.strip())
                if x.type=='note_on' and x.velocity and x.channel!=9: parts[i,x.channel]+=1
        c=[k for k in parts if MEL.search(names.get(k[0],'')) and not NOT.search(names[k[0]]) and parts[k]>=60]
        if len(c)!=1: return None
        w=keep.one(q)[1]
        return None if isinstance(w,str) else (c[0] in w[1],names[c[0][0]][:30],names.get(w[1][0][0],'')[:30],q[-50:])
    except Exception: return None
if __name__=='__main__':
    Q=glob.glob('../lakh/g/*.mid'); random.Random(3).shuffle(Q)
    with Pool(1) as p: R=[r for r in p.imap_unordered(one,Q[:2500],chunksize=16) if r]
    print(len(R),'have both; agree',sum(r[0] for r in R)); print(collections.Counter(r[1].lower() for r in R).most_common(12)); [print(r[1:]) for r in R if not r[0]][:10]
