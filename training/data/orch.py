"""OpenScore Orchestra: the melody people marked, and the rest of the orchestra, as notes; kept in orch.pkl."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys; S=WORK
import glob,os,pickle,numpy as np
from multiprocessing import Pool
def notes(s):
    o=set()
    for p in s.parts:
        for n in p.flatten().stripTies().notes:
            if n.quarterLength>0 and 'Harmony' not in n.classes and 'ChordSymbol' not in n.classes and 'Unpitched' not in n.classes: o|={(float(n.offset),float(n.quarterLength),x.midi) for x in n.pitches}
    return np.array(sorted(o))
def one(q):
    from music21 import converter
    try:
        f=converter.parse(q.replace('_melody.mxl','.mxl'),format='musicxml'); f.toSoundingPitch(inPlace=True); m=converter.parse(q,format='musicxml')
        ts=f.recurse().getElementsByClass('TimeSignature').first(); A,B=notes(m),notes(f)
        best=max(((len({(round(a*24),int(p)+t) for a,_,p in A}&{(round(a*24),int(p)) for a,_,p in B})/len(A)),t) for t in (0,)); return q,A,B,float(ts.barDuration.quarterLength),best
    except Exception as e: return q,repr(e)[:100]
if __name__=='__main__':
    Q=sorted(glob.glob(S+'/more/H/*/data/**/*_melody.mxl',recursive=True),key=os.path.getsize); R=[]
    with Pool(3) as p:
        for r in p.imap_unordered(one,Q,chunksize=1):
            R.append(r); print(os.path.basename(r[0]),r[1] if len(r)==2 else (len(r[1]),len(r[2]),r[3],r[4]),flush=True); pickle.dump(R,open('orch.pkl','wb'))
    print('done')
