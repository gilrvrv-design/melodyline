"""Draws the random benchmark by RULES.md. draw.py <scratch> <songs> -> draw.pkl, draw.csv"""
import sys,site,os,glob,collections,pickle,csv,re,time,random; sys.path.append(site.getusersitepackages()); S,NS=sys.argv[1],int((sys.argv+['0'])[2]); REPO=S+'/src/melodyline'; sys.path[:0]=[S+'/w/pd',S+'/w/big',REPO+'/src',REPO+'/training',REPO+'/training/sources',REPO+'/training/exams/first']; import numpy as np
from multiprocessing import Pool
from count import gr
from count2 import g5
def lab(q):
    t=time.time(); os.chdir(os.environ['MELODYLINE_WORK']+'/final')
    try:
        import prepb; from match import notes
        r=prepb.one(q)
        if r[1] is None: return q,None,r[2],time.time()-t
        c,_=notes(q); n=np.array(sorted([x for x in c[list(r[1][1])[0]]]),float); return q,r[1],(r[2],g5(n[:,2])),time.time()-t
    except Exception as e: return q,None,'unreadable',time.time()-t
def tr(f):
    z=np.load(f); N,m,F=z['notes'],z['melody'],z['first']; o=[]
    for i in range(len(F)-1):
        n=N[F[i]:F[i+1]]; n=n[m[F[i]:F[i+1]]==1]; n=n[np.lexsort((-n[:,2],n[:,0]))]
        if len(n)>9: o.append((gr(n[:,2]),g5(n[:,2])))
    return o
if __name__=='__main__':
    t=time.time(); ALL,C=pickle.load(open(S+'/w/big/pre.pkl','rb')); C=set(C); order=list(ALL); random.Random(20261227).shuffle(order); place={n:i for i,n in enumerate(order)}
    W=os.environ['MELODYLINE_WORK']; bands=[f"{W}/final/b/{r['file']}.mid" for r in csv.DictReader(open(REPO+'/benchmark/versions.csv',encoding='utf8')) if r['exam']=='bands']
    with Pool(4) as P:
        T=[x for l in P.map(tr,sorted(glob.glob(S+'/src/songs/labelled/d*.npz'))) for x in l]; T+=[r[2] for r in P.map(lab,bands) if r[1]]
        os.chdir(W+'/final'); import pieces; T+=[(gr(k[:,2]),g5(k[:,2])) for k in (np.asarray(pieces.known(p)) for p in pieces.P) if len(k)]+[(gr(np.asarray(s[4])[:,2]),g5(np.asarray(s[4])[:,2])) for v in pickle.load(open(S+'/w/src.pkl','rb')).values() for s in v]
        ix=[collections.defaultdict(list),collections.defaultdict(list)]
        for j,x in enumerate(T):
            for k in(0,1): [ix[k][g].append(j) for g in x[k]]
        print('compared with',len(T),'melodies %.0fs'%(time.time()-t),flush=True); OK=[];why=collections.Counter();seen=0;slow=0
        def far(s,k,lo): c=collections.Counter(j for g in s for j in ix[k].get(g,())); return max((n/max(min(len(s),len(T[j][k])),1) for j,n in c.items() if n>=lo),default=0)
        for q,b,s,dt in P.imap(lab,(f'{S}/w/big/cand/{n}' for n in order if n in C),chunksize=2):
            seen+=1; slow=max(slow,dt)
            if seen%500==0: print(seen,len(OK),dict(why),'slowest %.0fs'%slow,'%.0fs'%(time.time()-t),flush=True)
            if b is None: why[s]+=1; continue
            if len(s[0])<20: why['melody too plain']+=1; continue
            if far(s[0],0,3)>.2 or far(s[1],1,4)>.3: why['like a training or earlier test song']+=1; continue
            if any(len(s[0]&u[2][0])>.2*min(len(s[0]),len(u[2][0])) for u in OK): why['song already in']+=1; continue
            OK.append((q,b,s))
            if len(OK)>=NS: break
        P.terminate()
    last=place[os.path.basename(OK[-1][0])]+1; print('accepted',len(OK),'after',last,'files of the random order (',seen,'candidates );',dict(why),'%.0fs'%(time.time()-t))
    pickle.dump([(q,b) for q,b,_ in OK],open(S+'/w/big/draw.pkl','wb')); w=csv.writer(open(S+'/w/big/draw.csv','w',newline='')); w.writerow(['lakh_md5','parts','label','singer_track','singer_channel']); [w.writerow([os.path.basename(q)[:-4],b[4],b[2],b[1][0][0],b[1][0][1]]) for q,b,_ in OK]
    print('label',collections.Counter(b[2] for _,b,_ in OK),'parts',sorted(collections.Counter('3-4' if b[4]<5 else '5-8' if b[4]<9 else '9+' for _,b,_ in OK).items())); print([re.sub(r'[^ -~]','',b[3])[:28] for _,b,_ in OK][:40])
