"""Where the other version has words of its own: does the melody found in it agree with them?"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
from match import *; import keep,json,glob,pickle,os,sys
from multiprocessing import Pool
S=json.load(open('src.json')); K=dict(r for f in('nine.pkl','big.pkl','big2.pkl') for r in pickle.load(open(f,'rb')))
def mel(ch,same):
    d={}
    for s,l,p,v in ch[same[0]]:
        if p>=21 and (round(s*8) not in d or d[round(s*8)][2]<p): d[round(s*8)]=(s,l,p)
    return np.array([d[k] for k in sorted(d)])
def one(a):
    i,q=a; ch,same,_,_=K[S[i][0]]
    try: tc,sig=notes(q)
    except Exception as e: return q,'unread',None,0
    ks=list(tc); T=[(*n,j) for j,k in enumerate(ks) for n in tc[k] if n[2]>=21]
    if not 80<=len(T)<=12000: return q,'size',None,0
    r=match(mel(ch,same),T)
    if r is None: return q,'no match',None,len(ks)
    y,info=r; w=keep.one(q)[1]
    if isinstance(w,str): return q,info,None,len(ks)
    N=np.array(T); true=np.isin(N[:,4],[ks.index(k) for k in w[1] if k in ks]); k=y>=0; got=y==1; key=lambda m:{(round(a*8),int(p)%12) for a,p in N[m][:,[0,2]]}; A,B=key(true&k),key(got); return q,info,(len(A&B),len(A),len(B)),len(ks)
if __name__=='__main__':
    J=[(int(os.path.basename(q).split('__')[0]),q) for q in sorted(glob.glob('ver/*.mid'))]+[(int(l.split()[0]),glob.glob(f'{d}/*{l.split()[1][:80]}.mid')[0]) for l in open('ver_have.txt') for d in('big','big2') if glob.glob(f'{d}/*{l.split()[1][:80]}.mid')]
    with Pool(3) as p: R=p.map(one,J,chunksize=2)
    print(len(J),collections.Counter(r[1] if isinstance(r[1],str) else 'matched' for r in R)); M=[r for r in R if not isinstance(r[1],str)]; print('parts',sorted(collections.Counter(r[3] for r in M).items()))
    C=[r for r in M if r[2]]; f=[2*r[2][0]/(r[2][1]+r[2][2]) for r in C]; print('checked by words',len(C),'agree',f"{2*sum(r[2][0] for r in C)/max(1,sum(r[2][1]+r[2][2] for r in C)):.1%}",'found right',f"{sum(r[2][0] for r in C)/max(1,sum(r[2][2] for r in C)):.1%}",'songs >=90%',sum(x>=.9 for x in f)); [print(round(x,2),r[0][4:60],r[1]) for x,r in sorted(zip(f,C),key=lambda z:z[0])[:6]]
    pickle.dump(R,open('match.pkl','wb'))
