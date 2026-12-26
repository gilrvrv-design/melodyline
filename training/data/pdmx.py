"""PDMX songs of one sung part and one accompaniment, read from their MusicXML: pdmx.pkl"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,json,zipfile,pickle,os,collections; import xml.etree.ElementTree as ET
from multiprocessing import Pool
STEP={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def part(p):
    out=[];at=0.;div=1.;tr=0;sig=None;ly=0;op={};last=0.
    for m in p.findall('measure'):
        t=at;end=at
        for e in m:
            if e.tag=='attributes':
                if e.findtext('divisions'): div=float(e.findtext('divisions'))
                x=e.find('time')
                if x is not None and x.findtext('beats') and sig is None: sig=eval_(x.findtext('beats'))*4/int(x.findtext('beat-type'))
                x=e.find('transpose')
                if x is not None: tr=int(x.findtext('chromatic') or 0)+12*int(x.findtext('octave-change') or 0)
            elif e.tag=='backup': t-=float(e.findtext('duration'))/div
            elif e.tag=='forward': t+=float(e.findtext('duration'))/div
            elif e.tag=='note':
                if e.find('grace') is not None: continue
                d=float(e.findtext('duration') or 0)/div; ch=e.find('chord') is not None; s=last if ch else t; last=s; q=e.find('pitch')
                if q is not None and d>0:
                    n=STEP[q.findtext('step')]+int(float(q.findtext('alter') or 0))+12*(int(q.findtext('octave'))+1)+tr; ties={x.get('type') for x in e.findall('tie')}; k=op.pop(n,None) if 'stop' in ties else None
                    if k is not None and abs(out[k][0]+out[k][1]-s)<.01: out[k][1]+=d
                    else: k=len(out); out.append([s,d,n])
                    if 'start' in ties: op[n]=k
                    ly+=e.find('lyric') is not None
                if not ch: t+=d
            end=max(end,t)
        at=end
    return out,sig or 4.,ly
def eval_(b): return sum(int(x) for x in b.split('+'))
def one(a):
    f,title,who=a
    try:
        z=zipfile.ZipFile(f); n=[x for x in z.namelist() if x.endswith('.xml') and 'META' not in x][0]
        if z.getinfo(n).file_size>30_000_000: return 'big'
        P=[part(p) for p in ET.fromstring(z.read(n)).findall('part')]
    except Exception as e: return 'unread '+type(e).__name__
    if len(P)!=2: return 'parts'
    sung=[p for p in P if p[2]>=.45*len(p[0]) and p[2]>20]; rest=[p for p in P if p[2]<=.1*len(p[0])]
    if len(sung)!=1 or len(rest)!=1: return 'both or neither sung'
    V,B=sung[0][0],rest[0][0]; on=collections.Counter(round(s*24) for s,_,_ in V); ob=collections.Counter(round(s*24) for s,_,_ in B)
    if len(on)<.95*len(V): return 'sung in chords'
    if len(V)<40 or len(B)<60: return 'short'
    if len(B)<1.25*len(ob): return 'accompaniment is one line'
    return title,who,V,B,sung[0][1]
if __name__=='__main__':
    J=[(sys.argv[1]+'/'+f,t,w) for f,t,w in json.load(open(sys.argv[2]))]
    with Pool(2) as p: R=p.map(one,J,chunksize=16)
    K=[r for r in R if not isinstance(r,str)]; print(len(J),'kept',len(K),collections.Counter(r for r in R if isinstance(r,str)).most_common()); pickle.dump(K,open(sys.argv[3],'wb')); print([k[0][:40] for k in K[::max(1,len(K)//25)]])
