"""The band songs of the final exam: bands.pkl = [(file, the singer's parts, how it is told, title)]. Told by words or by a part's name, as before; left out: any song whose melody was used before, a second copy, a harmony moving with the singer."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,glob,os,pickle,collections,numpy as np,mido
from multiprocessing import Pool
HERE=WORK+'/final'; sys.path[:0]=[HERE,HERE+'/../m101']
import lakh; from match import notes
gr=lambda p,k=8:(lambda iv:{tuple(iv[i:i+k]) for i in range(len(iv)-k+1) if len(set(iv[i:i+k]))>2})(np.diff(p).astype(int))
def shadow(N,m):
    t=np.round(N[:,0]*8).astype(int); at={}
    for a,p in zip(t[m],N[m,2]): at[a]=max(p,at.get(a,0))
    worst=0
    for j in np.unique(N[~m,4]):
        w=(N[:,4]==j)&~m; hit={a for a,p in zip(t[w],N[w,2]) if a in at and 3<=abs(at[a]-p)<=9}; worst=max(worst,len(hit)/max(1,len(at)) if len(set(t[w]))<1.4*len(at) else 0)
    return worst
def title(q):
    try:
        m=mido.MidiFile(q,clip=True); T=[x.text for t in m.tracks for x in t if x.type in('text','lyrics') and x.text[:2]=='@T']; return (T or [m.tracks[0].name])[0][:50]
    except Exception: return ''
def one(q):
    r=lakh.one(q)[1]
    if isinstance(r,str) or not r[1]: return q,None,r if isinstance(r,str) else 'unsaid'
    how,part,same,sig,n=r; c,_=notes(q); ks=[x for x in c if len(c[x])]
    if len(ks)<3 or part not in ks: return q,None,'too few parts'
    N=np.array([(*x,i) for i,k in enumerate(ks) for x in c[k]],float); o=np.lexsort((-N[:,2],N[:,0])); N=N[o]; m=np.isin(N[:,4],[ks.index(k) for k in same if k in ks]); me=N[:,4]==ks.index(part)
    if not 150<=len(N)<=12000: return q,None,'length'
    if me.sum()<60 or (~m).sum()<60: return q,None,'too little sung'
    if shadow(N,m)>.6 and not how.startswith('name'): return q,None,'a harmony moves with the singer'
    return q,(os.path.relpath(q,HERE),list(same),how.split(':')[0],title(q),len(ks)),gr(N[me][:,2])
if __name__=='__main__':
    with Pool(3) as p: R=p.map(one,sorted(glob.glob(HERE+'/b/*.mid')),chunksize=8)
    print(collections.Counter(r[2] for r in R if r[1] is None)); R=[r for r in R if r[1]]; print('told',len(R),collections.Counter(r[1][2] for r in R))
    U=pickle.load(open(HERE+'/used.pkl','rb'))
    for r in pickle.load(open(HERE+'/../m101/nine.pkl','rb')): ch,same=r[1][0],r[1][1]; U.append(gr(np.array(sorted(ch[same[0]]))[:,2]))
    idx=collections.defaultdict(list); [idx[g].append(j) for j,s in enumerate(U) for g in s]; out=[];why=collections.Counter()
    for q,b,s in R:
        c=collections.Counter(j for g in s for j in idx.get(g,()))
        if len(s)<20: why['melody too plain to tell']+=1; continue
        if any(n>.2*max(min(len(s),len(U[j])),1) for j,n in c.items()): why['used before' if max(c,key=c.get)<len(U)-len(out) else 'a second copy']+=1; continue
        out.append(b); U.append(s); [idx[g].append(len(U)-1) for g in s]
    print(why,'kept',len(out),collections.Counter(b[2] for b in out)); import random; W=[b for b in out if b[2]=='words']; Nn=[b for b in out if b[2]=='name' and b[4]>=4]; random.Random(7).shuffle(Nn); out=W+Nn[:70]; print('words',len(W),'named, 4+ parts',len(Nn),'of them taken',len(Nn[:70])); pickle.dump(out,open(HERE+'/bands.pkl','wb')); [print(b[0],b[2],b[3]) for b in out]
