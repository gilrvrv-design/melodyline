"""Confirms the hits with Melodyline's matcher (fit .88 as in its exams), drops copies, keeps unseen tunes with 3+ versions, draws 20 with seed 20261227. No system is scored here."""
import sys,site,os,pickle,collections,random,csv,glob,json; sys.path.append(site.getusersitepackages()); S=sys.argv[1]; sys.path[:0]=[S+'/w/pd']; import numpy as np, count as C
from multiprocessing import Pool
from count2 import g5,train5
KEEP=None
def one(a):
    global KEEP
    if KEEP is None: KEEP={k[0]:k[3] for k in pickle.load(open(S+'/w/pd/keep.pkl','rb'))}
    f,h=a
    try:
        from match import notes,match
        c,sig=notes(S+'/w/pd/hits/'+f); ks=[x for x in c if len(c[x])]; T=np.array([(*n,i) for i,x in enumerate(ks) for n in c[x]],float); T=T[T[:,2]>=21]
        if not 60<=len(T)<=12000: return f,h,'length'
        M=KEEP[h]; r=match(M,T)
        if r is None: return f,h,'not matched'
        y,i=r
        if i['fit']<.88: return f,h,'poor fit'
        return f,h,(len(np.unique(T[:,4])),float(i['fit']),float(i['known']),int((y==1).sum()),(len(T),round(T[-1,0]),int(T[:,2].sum())%997))
    except Exception as e: return f,h,'error '+repr(e)[:60]
if __name__=='__main__':
    H,R=pickle.load(open(S+'/w/pd/scan.pkl','rb')); keep=[k for k in pickle.load(open(S+'/w/pd/keep.pkl','rb')) if k[2]=='hymn']
    with Pool(4) as P:
        a=P.map_async(train5,sorted(glob.glob(S+'/src/songs/labelled/d*.npz'))); O=P.map(one,[(r[0],H[r[1]]) for r in R],chunksize=8); TR=[x for l in a.get() for x in l]
    cw=os.getcwd(); os.chdir(os.environ['MELODYLINE_WORK']+'/final'); import pieces
    TR+=[('test '+k,g5(np.asarray(pieces.known(k))[:,2])) for k in pieces.P if len(np.asarray(pieces.known(k)))]+[('test '+k,g5(np.asarray(s[4])[:,2])) for k,v in pickle.load(open(S+'/w/src.pkl','rb')).items() for s in v]
    idx=collections.defaultdict(list); [idx[g].append(j) for j,t in enumerate(TR) for g in t[1]]; far={}
    for k in keep: a=g5(k[3][:,2]); c=collections.Counter(j for g in a for j in idx.get(g,())); far[k[0]]=max((n/max(min(len(a),len(TR[j][1])),1) for j,n in c.items() if n>=4),default=0)
    print('hits',len(O),collections.Counter(o[2] if isinstance(o[2],str) else 'confirmed' for o in O).most_common(8)); V=collections.defaultdict(dict)
    for f,h,i in sorted(O,key=lambda o:o[0]):
        if not isinstance(i,str): V[h].setdefault(i[4],(f,i))
    for th in(.3,.4): ok=[h for h in V if len(V[h])>=3 and far[h]<=th]; print('unseen limit',th,'tunes with a confirmed file',sum(far[h]<=th for h in V),'with 3+ different files',len(ok),'files',sum(len(V[h]) for h in ok))
    E=sorted(h for h in V if len(V[h])>=3 and far[h]<=.3); D=sorted(random.Random(20261227).sample(E,min(20,len(E)))); w=csv.writer(open(S+'/w/pd/draw.csv','w',newline='')); w.writerow(['tune','lakh_md5','parts','fit','known','melody_notes'])
    for h in D: [w.writerow([h,f[:-4],i[0],round(i[1],3),round(i[2],3),i[3]]) for f,i in V[h].values()]
    print('drawn',len(D),[(h.split('.',1)[1][:40],len(V[h])) for h in D]); L=[i for h in D for _,i in V[h].values()]; print('files',len(L),'parts',collections.Counter('1' if i[0]==1 else '2' if i[0]==2 else '3-4' if i[0]<5 else '5+' for i in L),'share of the file whose melody is known, median',np.median([i[2] for i in L]).round(2))
