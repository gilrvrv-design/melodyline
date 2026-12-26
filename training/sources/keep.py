"""Songs whose words name one channel as the singer's: that channel's notes and the lyrics start together. keep.py <folder> <out.pkl>"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import mido,glob,sys,collections,os,bisect,pickle,re,numpy as np
from multiprocessing import Pool
def one(q):
    try: m=mido.MidiFile(q,clip=True)
    except Exception as e: return os.path.basename(q),'unread'
    ch=collections.defaultdict(list); ly=collections.defaultdict(set); tb=m.ticks_per_beat; sig=None
    for i,t in enumerate(m.tracks):
        now=0;on={}
        for x in t:
            now+=x.time
            if x.type in('lyrics','text') and now>0 and x.text.strip(' \\/\r\n') and x.text[:1]!='@': ly[x.type,i].add(now)
            if x.type=='time_signature' and sig is None: sig=(x.numerator,x.denominator)
            if x.type in('note_on','note_off') and x.channel!=9:
                k=x.channel,x.note
                if k in on: s,v=on.pop(k); ch[i,x.channel].append((s/tb,max(now-s,1)/tb,x.note,v))
                if x.type=='note_on' and x.velocity: on[k]=(now,x.velocity)
    if not ly: return os.path.basename(q),'no words'
    L=sorted(max(ly.values(),key=len)); 
    if len(L)<60: return os.path.basename(q),'few words'
    L=np.array(L)/tb; near=lambda a,b:np.array([np.abs(b[max(0,(j:=bisect.bisect(b,x))-1):j+1]-x).min()<=.13 for x in a]).mean(); R=[]
    for k,v in ch.items():
        on=np.array(sorted({n[0] for n in v})); R.append((min(near(L,on),near(on,L)),k,len(v)/len(on)))
    R.sort(reverse=True,key=lambda r:r[0]); f,k,c=R[0]
    if f<.85: return os.path.basename(q),'words fit no one part'
    if c>1.15: return os.path.basename(q),'sung in chords'
    same=[k]; mine={(round(a*8),p%12) for a,_,p,_ in ch[k]}   # its doubles, at any octave
    for o,v in ch.items():
        if o!=k and len({(round(a*8),p%12) for a,_,p,_ in v}&mine)>.85*max(len({(round(a*8),p%12) for a,_,p,_ in v}),.6*len(mine)): same.append(o)
    if len(ch)<3: return os.path.basename(q),'too few parts'
    return os.path.basename(q),(dict(ch),same,sig or (4,4),round(f,2))
if __name__=='__main__':
    with Pool(2) as p: R=p.map(one,sorted(glob.glob(sys.argv[1]+'/*.mid')),chunksize=4)
    K=[r for r in R if not isinstance(r[1],str)]; print(len(R),'kept',len(K),collections.Counter(r[1] for r in R if isinstance(r[1],str))); pickle.dump(K,open(sys.argv[2],'wb')); print(len({k[0].split('__')[0] for k in K}),'artists')
