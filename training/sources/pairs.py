"""Every song's files in both collections, copies taken out; the melody of the best-told one found in the others. songs.pkl: a song -> its files with how each was told; labels go in lab/<n>.pkl"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import pickle,re,os,sys,collections,hashlib,unicodedata,time,numpy as np
from multiprocessing import Pool
from match import notes,match
def norm(s): s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower(); s=re.sub(r'\(.*?\)|\[.*?\]','',s); return re.sub(r'[^a-z0-9]','',re.sub(r'\b(the|a|an|and|feat.*|ft.*)\b','',s))
def key(q):
    b=os.path.basename(q)[:-4]
    if '/g/' in q: _,a,t=b.split('__',2)
    else: a,t=q.split('/')[-2],re.sub(r'\.\d+$','',b)
    return norm(a),norm(t)
def top(N):
    d={}
    for s,l,p,v in N:
        if p>=21 and (round(s*8) not in d or d[round(s*8)][2]<p): d[round(s*8)]=(s,l,p)
    return np.array([d[k] for k in sorted(d)])
def one(a):
    """A song: its files' notes and what is known of each note. -> [(file, how, sig, N, y, info)]"""
    k,F=a; got=[]; seen=set(); src=[]
    for q,r in sorted(F,key=lambda f:{'words':0,'name':1,'unsaid':2}[f[1][0].split(':')[0]]):
        try: tc,sig=notes(q)
        except Exception: continue
        n=sum(map(len,tc.values()))
        if not 100<=n<=12000: continue
        h=hashlib.md5(repr(sorted((round(x[0]*4),x[2]) for v in tc.values() for x in v)[:400]).encode()).hexdigest()
        if h in seen: continue
        seen.add(h); ks=sorted(tc,key=lambda c:-len(tc[c])); how=r[0].split(':')[0]
        if how!='unsaid':
            if r[1] not in tc: continue
            ks=[c for c in ks if c in r[2]]+[c for c in ks if c not in r[2]]
        T=np.array([(*x,j) for j,c in enumerate(ks[:15]) for x in tc[c] if x[2]>=21],float)
        if how!='unsaid':
            y=np.isin(T[:,4],range(len(r[2]))).astype(int); M=top(tc[r[1]]); src.append((q,M,how)); got.append((q,how,sig,T,y,None))
        else: got.append((q,None,sig,T,None,None))
    out=[]
    for q,how,sig,T,y,_ in got:
        info=None
        o=[s for s in src if s[0]!=q]
        if o and T.shape[0]:                       # another file of the song tells it
            for sq,M,sh in o[:3]:
                try: m=match(M,T)
                except Exception: m=None
                if m and m[1]['fit']>=.9 and m[1]['known']>=.35: info=dict(m[1],by=sh,src=sq); break
            if info:
                if how is None: y=m[0]; how='version'
                else:                              # both told: do they agree?
                    kn=m[0]>=0; f=lambda z:{(round(t*8),int(p)%12) for t,p in T[z][:,[0,2]]}; A,B=f((y==1)&kn),f(m[0]==1); info['agree']=2*len(A&B)/max(1,len(A)+len(B))
        if y is not None: out.append((q,how,sig,T,np.asarray(y,np.int8),info))
    return k,out
if __name__=='__main__':
    R={**pickle.load(open('lakh.pkl','rb')),**pickle.load(open('gen.pkl','rb'))}; S=collections.defaultdict(list)
    for q,r in R.items():
        if not isinstance(r,str) and key(q)[1]: S[key(q)].append((q,r))
    J=[(k,v) for k,v in sorted(S.items()) if any(r[1] for _,r in v)]; J=J[:int(sys.argv[1])] if len(sys.argv)>1 else J; os.makedirs('lab',exist_ok=True); print('songs told',len(J),'of',len(S),flush=True); t=time.time(); c=collections.Counter(); ag=[]; buf=[]; part=0; pt=collections.Counter()
    with Pool(3) as p:
        for k,o in p.imap_unordered(one,J,chunksize=4):
            for x in o:
                c[x[1]]+=1; pt[x[1],min(4,len(np.unique(x[3][:,4])))]+=1
                if x[5] and 'agree' in x[5]: ag.append((x[1],x[5]['by'],x[5]['agree'],x[0]))
            if o: buf.append((k,o))
            if len(buf)==500: pickle.dump(buf,open(f'lab/{part}.pkl','wb'),4); part+=1; buf=[]
    pickle.dump(buf,open(f'lab/{part}.pkl','wb'),4); pickle.dump(ag,open('agree.pkl','wb')); print(c,'by parts',sorted(pt.items()),round(time.time()-t),'s')
    for a in('words','name'):
        for b in('words','name'):
            v=[x[2] for x in ag if x[0]==a and x[1]==b]; print(a,'against',b,len(v),'median',np.median(v).round(3) if v else '','>=.9:',np.mean(np.array(v)>=.9).round(3) if v else '','<.3:',np.mean(np.array(v)<.3).round(3) if v else '')
    print('PAIRED')
