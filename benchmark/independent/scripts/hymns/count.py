"""Which public-domain melodies are unlike everything Melodyline trained on and the 51 pieces it was tested on. count.py <scratch>"""
import sys,site,os,glob,collections,pickle,zipfile,re; sys.path.append(site.getusersitepackages()); S=sys.argv[1]; REPO=S+'/src/melodyline'; sys.path[:0]=[REPO+'/src',REPO+'/training',REPO+'/training/sources',REPO+'/training/exams/first']; import numpy as np
from multiprocessing import Pool
gr=lambda p,k=8:(lambda iv:{tuple(iv[i:i+k]) for i in range(len(iv)-k+1) if len(set(iv[i:i+k]))>2})(np.diff(p).astype(int).tolist())
def top(N):
    b={}
    for s,d,p,*_ in N:
        k=round(s*24)
        if k not in b or b[k][2]<p: b[k]=(s,d,p)
    return np.array([b[k] for k in sorted(b)],float).reshape(-1,3)
def mel(a):
    kind,q=a
    try:
        import match; c,sig=match.notes(q)
        if not c: return kind,q,None
        k=min(c); return kind,os.path.basename(q)[:-4],top(c[k])
    except Exception as e: return kind,q,None
def train(f):
    z=np.load(f); N,m,F=z['notes'],z['melody'],z['first']; out=[]
    for i in range(len(F)-1):
        n=N[F[i]:F[i+1]]; n=n[m[F[i]:F[i+1]]==1]; o=np.lexsort((-n[:,2],n[:,0])); n=n[o]
        if len(n)>9: out.append(('train '+str(z['kinds'][i]).split(':')[0],gr(n[:,2])))
    return out
if __name__=='__main__':
    z=zipfile.ZipFile(S+'/src/cand/oh/m.zip')
    for n in z.namelist():
        if re.fullmatch(r'[\w.,\'()&! -]+\.mid',n): open(S+'/src/cand/oh/mid/'+n,'wb').write(z.read(n))
        else: print('skipped name',n)
    J=[('hymn',q) for q in sorted(glob.glob(S+'/src/cand/oh/mid/*.mid'))]+[('nott',q) for q in sorted(glob.glob(S+'/src/cand/nott/MIDI/melody/*.mid'))]
    with Pool(5) as P: T=P.map_async(train,sorted(glob.glob(S+'/src/songs/labelled/d*.npz'))); M=P.map(mel,J,chunksize=20); TR=[x for l in T.get() for x in l]
    os.chdir(os.environ['MELODYLINE_WORK']+'/final'); import pieces
    bad=[]
    for k in pieces.P:
        try: TR.append(('test '+k,gr(np.asarray(pieces.known(k))[:,2])))
        except Exception as e: bad.append((k,repr(e)[:60]))
    for k,v in pickle.load(open(S+'/w/src.pkl','rb')).items(): TR+=[('test '+k,gr(np.asarray(s[4])[:,2])) for s in v]
    print('compared with',len(TR),'melodies; test pieces not loaded',bad); idx=collections.defaultdict(list); [idx[g].append(j) for j,t in enumerate(TR) for g in t[1]]
    def near(s,X,ix): c=collections.Counter(j for g in s for j in ix.get(g,())); return max(((n/max(min(len(s),len(X[j][1])),1),X[j][0]) for j,n in c.items() if n>=3),default=(0,''))
    keep=[]; W=collections.defaultdict(collections.Counter); ki=collections.defaultdict(list)
    for kind,name,m in M:
        if m is None or len(m)<24: W[kind]['unreadable or under 24 notes']+=1; continue
        s=gr(m[:,2])
        if len(s)<12: W[kind]['too plain to recognise']+=1; continue
        r=near(s,TR,idx)
        if r[0]>.2: W[kind]['seen: '+r[1].split(' ')[0]]+=1; continue
        if near(s,keep,ki)[0]>.2: W[kind]['same tune twice']+=1; continue
        [ki[g].append(len(keep)) for g in s]; keep.append((name,s,kind,m)); W[kind]['left']+=1
    for k,c in W.items(): print(k,sum(c.values()),dict(c))
    pickle.dump(keep,open(S+'/w/pd/keep.pkl','wb')); print([k[0] for k in keep if k[2]=='hymn'][:400])
