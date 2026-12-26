"""OpenScore Lieder (MuseScore 3 files) as a singer's notes and a pianist's."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from clas import *
from truth import ours
from build2 import gr
from data import hand
L=sorted(glob.glob(S+'/more/L/*/scores/**/*.mscx',recursive=True))
D={'long':16,'breve':8,'whole':4,'half':2,'quarter':1,'eighth':F(1,2),'16th':F(1,4),'32nd':F(1,8),'64th':F(1,16),'128th':F(1,32),'256th':F(1,64)}
GR={'acciaccatura','appoggiatura','grace4','grace8','grace16','grace32','grace8after','grace16after','grace32after'}
def dur(e,bar):
    t=e.findtext('durationType')
    if t=='measure': return F(e.findtext('duration') or str(bar/4))*4
    d=F(D[t]); n=int(e.findtext('dots') or 0); return d*(2-F(1,2**n))
def staff(st):
    out=[];at=F(0);bar=F(4);sig=None;words=0;open_={}
    for m in st.findall('Measure'):
        ts=m.find('.//TimeSig')
        if ts is not None:
            bar=F(int(ts.findtext('sigN')),int(ts.findtext('sigD')))*4; sig=sig or bar
        ln=F(m.get('len'))*4 if m.get('len') else bar
        for vi,v in enumerate(m.findall('voice')):
            t=at; tup=[]
            for e in v:
                if e.tag=='location': t+=F(e.findtext('fractions') or '0')*4
                elif e.tag=='Tuplet': tup.append(F(int(e.findtext('normalNotes')),int(e.findtext('actualNotes'))))
                elif e.tag=='endTuplet': tup.pop()
                elif e.tag in('Rest','Chord'):
                    if any(c.tag in GR for c in e): continue
                    d=dur(e,bar)
                    for r in tup: d*=r
                    if e.tag=='Chord':
                        words+=e.find('Lyrics') is not None
                        for n in e.findall('Note'):
                            p=int(n.findtext('pitch')); tie=[s for s in n.findall('Spanner') if s.get('type')=='Tie']
                            k=open_.pop(p,None) if any(s.find('prev') is not None for s in tie) else None
                            if k is not None and abs(out[k][0]+out[k][1]-t)<F(1,100): out[k][1]+=d
                            else: k=len(out); out.append([t,d,p])
                            if any(s.find('next') is not None for s in tie): open_[p]=k
                    t+=d
        at+=ln
    return [(float(a),float(b),c) for a,b,c in out],float(sig or 4),words
def song(q):
    """(sung notes, piano notes, bar), or why not."""
    r=ET.parse(q).getroot()
    if not r.get('version').startswith('3'): return 'old file'
    sc=r.find('Score'); st={s.get('id'):s for s in sc.findall('Staff')}; one=[];pi=[]
    for p in sc.findall('Part'):
        R=[staff(st[s.get('id')]) for s in p.findall('Staff')]
        if len(R)==1 and R[0][2]>20: one.append(R[0])
        elif len(R)==2: pi.append(R)
        else: return 'parts'
    if len(one)!=1 or len(pi)!=1: return 'parts'
    return np.array(one[0][0]),np.array(sorted(set(pi[0][0][0]+pi[0][1][0]))),one[0][1]
def view(q,start=0):
    """Two bars before the voice comes in (or ``start`` of the way through), and 160 beats on."""
    V,P,bar=song(q); k=norm(bar,None); V[:,:2]*=k;P[:,:2]*=k;bar*=k
    N=np.vstack([np.c_[V,np.full(len(V),80),np.zeros(len(V))],np.c_[P,np.full(len(P),80),np.ones(len(P))]]); y=N[:,4]==0; N,y=order(N,y)
    a=N[y][0,0]+start*max(0,N[y][-1,0]-N[y][0,0]-160); a=max(0,np.floor(a/bar)*bar-(2*bar if start else 0)); w=(N[:,0]>=a)&(N[:,0]<a+160); N,y=N[w],y[w]; N[:,0]-=a; return N,y,bar
where=lambda q:'/'.join(q.split('/scores/')[1].split('/')[:3])
