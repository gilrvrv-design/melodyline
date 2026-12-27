"""Stricter: local alignment-free check on 5-interval grams of the melody without repeated notes, plus titles; then versions by title in the archived collections."""
import sys,site,os,re,pickle,collections,unicodedata,glob; sys.argv=[sys.argv[0],sys.argv[1]]; S=sys.argv[1]; sys.path.insert(0,S+'/w/pd'); sys.path.append(site.getusersitepackages()); import count as C,numpy as np
from multiprocessing import Pool
def g5(p,k=5):
    p=np.asarray(p)
    if not len(p): return set()
    p=p[np.r_[True,np.diff(p)!=0]]; iv=np.diff(p).astype(int).tolist(); return {tuple(iv[i:i+k]) for i in range(len(iv)-k+1) if len(set(iv[i:i+k]))>2}
def train5(f):
    z=np.load(f); N,m,F=z['notes'],z['melody'],z['first']; out=[]
    for i in range(len(F)-1):
        n=N[F[i]:F[i+1]]; n=n[m[F[i]:F[i+1]]==1]; o=np.lexsort((-n[:,2],n[:,0])); n=n[o]
        if len(n)>9: out.append(('train',g5(n[:,2])))
    return out
if __name__=='__main__':
    keep=pickle.load(open(S+'/w/pd/keep.pkl','rb'))
    with Pool(5) as P: TR=[x for l in P.map(train5,sorted(glob.glob(S+'/src/songs/labelled/d*.npz'))) for x in l]
    os.chdir(os.environ['MELODYLINE_WORK']+'/final'); import pieces
    TR+=[('test '+k,g5(np.asarray(pieces.known(k))[:,2])) for k in pieces.P]+[('test '+k,g5(np.asarray(s[4])[:,2])) for k,v in pickle.load(open(S+'/w/src.pkl','rb')).items() for s in v]
    print('compared melodies with nothing in them:',collections.Counter(t[0] for t in TR if not t[1]).most_common(6))
    idx=collections.defaultdict(list); [idx[g].append(j) for j,t in enumerate(TR) for g in t[1]]
    D=[]
    for name,s,kind,m in keep:
        a=g5(m[:,2]); c=collections.Counter(j for g in a for j in idx.get(g,())); D.append(max(((n/max(min(len(a),len(TR[j][1])),1),TR[j][0]) for j,n in c.items() if n>=4),default=(0,'')))
    print('known test tunes among the hymns:',[(k[0][:40],round(d[0],2),d[1]) for k,d in zip(keep,D) if re.search('Angels_We|Joy_To|God_Rest|Adeste|O_Come_All|Silent|Hark_The_H|First_N|Old_Rugged|Finlandia|Amazing',k[0])])
    for th in(.2,.3,.4,.5): print('limit',th,{kd:sum(d[0]<=th for k,d in zip(keep,D) if k[2]==kd) for kd in('hymn','nott')})
    nz=lambda s:re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFKD',s.lower().replace('_',' ').replace('-',' ')).encode('ascii','ignore').decode()).strip()
    G=[nz(re.sub(r'\.mid$','',q.strip().split('/')[-1].split('__')[-1])) for q in open(S+'/w/names.txt',encoding='utf8',errors='replace') if q.startswith('files/lakh/')]
    abc=collections.OrderedDict()
    for f in glob.glob(S+'/src/cand/nott/ABC_cleaned/*.abc'):
        for b in re.split(r'\n(?=X:)',open(f,encoding='utf8',errors='replace').read()):
            x=re.search(r'X:\s*(\d+)',b); t=re.search(r'T:\s*(.+)',b)
            if x and t: abc[os.path.basename(f)[:-4]+x[1]]=t[1]
    for kind in('hymn','nott'):
        R=[]
        for (name,s,kd,m),d in zip(keep,D):
            if kd!=kind: continue
            ts=[nz(x) for x in (name.split('.',1)[1].split('-')[:1] if kind=='hymn' else [abc.get(name,name).split(',')[0]])]; t=ts[0]
            if len(t)<8 or ' ' not in t: continue
            n=sum(t in g for g in G); R.append((n,t,round(d[0],2),d[1]))
        print(kind,'titles with 1+ files',sum(r[0]>=1 for r in R),'3+',sum(r[0]>=3 for r in R),'| 3+ and unlike training (.4)',sum(r[0]>=3 and r[2]<=.4 for r in R)); print(sorted([r for r in R if r[0]>=3],reverse=True)[:40])
