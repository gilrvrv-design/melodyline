"""The melody known in one version of a song, found in another: match(source melody, target notes) -> each target note 1 (melody), 0 (not), -1 (not known)."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import mido,collections,bisect,numpy as np
def notes(q):
    m=mido.MidiFile(q,clip=True); ch=collections.defaultdict(list); tb=m.ticks_per_beat; sig=None
    for i,t in enumerate(m.tracks):
        now=0;on={}
        for x in t:
            now+=x.time
            if x.type=='time_signature' and sig is None: sig=(x.numerator,x.denominator)
            if x.type in('note_on','note_off') and x.channel!=9:
                k=x.channel,x.note
                if k in on: s,v=on.pop(k); ch[i,x.channel].append((s/tb,max(now-s,1)/tb,x.note,v))
                if x.type=='note_on' and x.velocity: on[k]=(now,x.velocity)
    return dict(ch),sig or (4,4)
G=8   # places in a beat
def grid(N):
    H=np.zeros((int(max(n[0] for n in N)*G)+3,12),np.float32)
    for n in N:
        i=int(round(n[0]*G)); H[i,int(n[2])%12]=1
    return H
def near(H): K=H.copy(); K[1:]=np.maximum(K[1:],.8*H[:-1]); K[:-1]=np.maximum(K[:-1],.8*H[1:]); return K
def phrases(M,n=14,hop=7): return [M[i:i+n] for i in range(0,max(1,len(M)-n+1),hop)]
def scores(ph,K,tr,f):
    """How well a phrase, moved by tr semitones and stretched f times, fits at each place."""
    s=np.round((ph[:,0]-ph[0,0])*f*G).astype(int); p=(ph[:,2].astype(int)+tr)%12; L=len(K)-s[-1]
    if L<2: return None
    o=np.zeros(L,np.float32)
    for a,b in zip(s,p): o+=K[a:a+L,b]
    return o/len(s)
def match(M,T,need=.86):
    """M: the melody's (start, dur, pitch), one at a time. T: target notes (start, dur, pitch, vel, player)."""
    T=np.asarray(T,float); K=near(grid(T)); dens=K.mean(); P=[p for p in phrases(M) if len(set(p[:,2]))>=3 and p[-1,0]-p[0,0]<=40]
    if len(P)<4: return None
    best=(0,)
    for f in(.5,1,2):
        for tr in range(12):
            v=[s.max() for p in P[::max(1,len(P)//14)] if (s:=scores(p,K,tr,f)) is not None]
            if v: best=max(best,(float(np.mean(v)),f,tr))
    if best[0]<.8: return None
    _,f,tr=best; hit=collections.defaultdict(list); cover=np.zeros(len(K),bool)
    on=collections.defaultdict(list); [on[int(round(t[0]*G)),int(t[2])%12].append(i) for i,t in enumerate(T)]
    at={}                                   # phrase, how far it is moved -> how well it fits there
    for j,ph in enumerate(P):
        s=scores(ph,K,tr,f)
        if s is None: continue
        c=max((x.max() for k in range(1,12) if (x:=scores(ph,K,tr+k,f)) is not None),default=0)
        if s.max()<need or c>s.max()-.1 or (s>=need).mean()>.02: continue
        z=int(round(ph[0,0]*f*G))
        for a in np.where(s>=need)[0]:
            if s[a]>=s[max(0,a-G):a+G+1].max(): at[j,a-z]=(s[a],a)
    runs=[]; used=set()                    # phrase after phrase, moved alike
    for j,o in sorted(at):
        if (j,o) in used: continue
        r=[(j,o)]; used.add((j,o))
        while True:
            j2,o2=r[-1]; nx=[(j2+h,o2+e) for h in(1,2) for e in(0,-1,1) if (j2+h,o2+e) in at and (j2+h,o2+e) not in used]
            if not nx: break
            r.append(nx[0]); used.add(nx[0])
        if len(r)>=3: runs.append((sum(at[x][0]**4 for x in r),r))
    owner=np.full(len(K),-1); placed=set()
    pc=[np.where(T[:,2].astype(int)%12==c)[0] for c in range(12)]; pc=[(i[np.argsort(T[i,0],kind='stable')],np.sort(T[i,0])) for i in pc]
    def by(t,c,w):                          # the notes of this name within w of this moment
        i,ts=pc[c]; return i[bisect.bisect_left(ts,t-w):bisect.bisect_right(ts,t+w)]
    def true_shift(r):                      # exactly how far the run is moved
        g=[]
        for j,o in r[::max(1,len(r)//12)]:
            for x in P[j]: t=x[0]*f+o/G; g+=[T[i,0]-x[0]*f for i in by(t,(int(x[2])+tr)%12,.3)]
        g=np.array(g); return max(g,key=lambda v:(np.abs(g-v)<.03).sum()) if len(g) else 0
    for n,(_,r) in enumerate(sorted(runs,key=lambda x:-x[0])):
        m=true_shift(r)
        for j,o in r:
            ph=P[j]; ts=ph[:,0]*f+m; a,e=max(0,int(round(ts[0]*G))),int(round(ts[-1]*G)); w=owner[a:e+1]
            if ((w>=0)&(w!=n)).mean()>.1: continue
            w[w<0]=n; cover[a:e+1]=True; placed.add(j)
            for t,p in zip(ts,ph[:,2]):
                if owner[min(len(owner)-1,max(0,int(round(t*G))))]!=n: continue
                c_=by(t,(int(p)+tr)%12,.13)
                if len(c_): d=np.abs(T[c_,0]-t); hit[round(float(t)*48),(int(p)+tr)%12]=list(c_[d<=d.min()+.04])
    found=len(placed)
    y=np.where(cover[np.round(T[:,0]*G).astype(int)],0,-1); ks=sorted(hit); C=[hit[k] for k in ks]   # of the octaves and players it may be, the smoothest line
    if len(ks)<30: return None
    cost=lambda i,j:abs(T[i,2]-T[j,2])/12+.6*(T[i,4]!=T[j,4]); D=[np.zeros(len(C[0]))];B=[]
    for a,b in zip(C,C[1:]):
        m=np.array([[D[-1][i]+cost(u,v) for i,u in enumerate(a)] for v in b]); B.append(m.argmin(1)); D.append(m.min(1))
    j=int(D[-1].argmin()); way=[j]
    for b in B[::-1]: j=int(b[j]); way.append(j)
    way=way[::-1]; true={int(c[w]) for c,w in zip(C,way)}
    for c in C:
        for i in c: y[i]=-1              # its doubles: neither
    for i in true:                          # another player's copy of it, a little early or late: neither
        for k in by(T[i,0],int(T[i,2])%12,.2):
            if k not in true: y[k]=-1
    y[list(true)]=1
    return y,dict(fit=round(best[0],2),stretch=f,shift=tr,phrases=found/len(P),known=float((y>=0).mean()),n=len(true))
