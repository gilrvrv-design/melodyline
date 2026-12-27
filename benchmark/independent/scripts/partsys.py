"""The baseline that sees the parts (see RULES.md). partsys.py <labelled dir> <model.pkl> trains it."""
import sys,site,os,glob,pickle,zlib,time; sys.path.append(site.getusersitepackages()); import numpy as np
from multiprocessing import Pool
K=13
def sums(T,p,n,bar):
    """Per part and bar: totals from which every feature is made. T: start, length, pitch, loudness."""
    o=np.lexsort((-T[:,2],T[:,0],p)); t=T[o]; q=p[o]; b=np.maximum((t[:,0]/bar+1e-6).astype(int),0); B=b.max()+1; g=np.round(t[:,0]*12).astype(int); new=np.r_[True,(q[1:]!=q[:-1])|(g[1:]!=g[:-1])]
    i=np.where(new)[0]; iv=np.zeros(len(t)); same=np.r_[False,q[i][1:]==q[i][:-1]]; iv[i]=np.where(same,np.abs(np.r_[0,np.diff(t[i,2])]),0); hs=np.zeros(len(t)); hs[i]=same
    G,inv=np.unique(g,return_inverse=True); hi=np.full(len(G),-1.); np.maximum.at(hi,inv,t[:,2]); lo=np.full(len(G),200.); np.minimum.at(lo,inv,t[:,2]); d=np.minimum(t[:,1],2*bar)
    C=[np.ones(len(t)),new,t[:,2],t[:,2]**2,d,d**2,t[:,3],iv,hs,(iv==0)&(hs>0),(iv>7),t[:,2]>=hi[inv],(g%12!=0)]; X=np.zeros((K,n,B))
    for k,c in enumerate(C): np.add.at(X[k],(q,b),np.asarray(c,float))
    return X
def make(X,bars,bar):
    """Sums over some bars -> features of each part: its own and compared with the other parts. X (K,parts,m), bars: how many bars were summed."""
    N=np.maximum(X[0],1e-9); O=np.maximum(X[1],1e-9); H=np.maximum(X[8],1e-9); s=X[0]>0; m=X[2]/N
    f=[X[0]/bars,X[1]/bars,X[0]/O,m,np.sqrt(np.maximum(X[3]/N-m*m,0)),X[4]/N,np.sqrt(np.maximum(X[5]/N-(X[4]/N)**2,0)),X[4]/(bars*bar),X[6]/N,X[7]/H,X[9]/H,X[10]/H,X[11]/N,X[12]/N]; f=np.where(s,np.array(f),np.nan)
    with np.errstate(all='ignore'):
        import warnings; warnings.simplefilter('ignore'); r=f-np.nanmean(f,1,keepdims=True); top=f-np.nanmax(f,1,keepdims=True)
    return np.concatenate([f,r,top[[1,3,7,8,12]],np.broadcast_to(s.sum(0),s.shape)[None]])
def feats(T,p,n,bar):
    X=sums(T,p,n,bar); B=X.shape[2]; act=max((X[0].sum(0)>0).sum(),1); W=make(X.sum(2,keepdims=True),act,bar)[:,:,0]; c=np.concatenate([np.zeros((K,n,1)),X.cumsum(2)],2); a=np.maximum(np.arange(B)-2,0); z=np.minimum(np.arange(B)+3,B); w=make(c[:,:,z]-c[:,:,a],(z-a)[None],bar); h=make(X,1,bar)[[0,3,7]]
    return W.T,np.concatenate([np.broadcast_to(W[:,:,None],W.shape+(B,)),w,h]),X[0]
def rows(f):
    z=np.load(f); N,M,F=z['notes'],z['melody'],z['first']; o=[]
    for i in range(len(F)-1):
        n=N[F[i]:F[i+1]].astype(float); m=M[F[i]:F[i+1]]; u,p=np.unique(n[:,4],return_inverse=True)
        if len(u)<2 or not (m==1).any() or n[:,0].max()>4000: continue
        n[:,0]-=min(n[:,0].min(),0); bar=float(z['bar'][i]) or 4.; W,w,c=feats(n[:,:4],p,len(u),bar); b=np.maximum((n[:,0]/bar+1e-6).astype(int),0); Y=np.zeros(c.shape); np.add.at(Y,(p[m==1],b[m==1]),1)
        sh=Y.sum(1)/Y.sum(); r=np.random.default_rng(zlib.crc32(f'{os.path.basename(f)}{i}'.encode())); bs=np.where(Y.sum(0)>0)[0]; bs=np.sort(r.choice(bs,min(len(bs),8),replace=False)); held=zlib.crc32(str(z['ids'][i]).encode())%10==0
        tr=(W,sh.argmax()==np.arange(len(u))) if sh.max()>=.5 else None; br=[(w[:,c[:,x]>0,x].T,(Y[:,x]==Y[:,x].max())[c[:,x]>0]) for x in bs]
        o.append((held,tr and (tr[0].astype('f4'),tr[1]),np.concatenate([x for x,_ in br]).astype('f4'),np.concatenate([y for _,y in br]),(w.astype('f4'),c,Y) if held and r.random()<.35 else None))
    return o
def path(P,c,cost):
    """Best part in each bar. P: chance (parts,bars); silent parts count as very unlikely."""
    E=np.where(c>0,np.log(np.clip(P,1e-4,1-1e-4)/(1-np.clip(P,1e-4,1-1e-4))),-6.); n,B=E.shape; s=E[:,0]; bk=np.zeros((n,B),int)
    for b in range(1,B): j=s.argmax(); mv=s[j]-cost>s; bk[:,b]=np.where(mv,j,np.arange(n)); s=np.where(mv,s[j]-cost,s)+E[:,b]
    o=np.zeros(B,int); o[-1]=s.argmax()
    for b in range(B-1,0,-1): o[b-1]=bk[o[b],b]
    return o
def chance(m,w):
    k,n,B=w.shape; return m.predict_proba(w.reshape(k,-1).T)[:,1].reshape(n,B)
def picks(T,bar,M):
    """T: start, length, pitch, loudness, part -> notes chosen by track, track_top, bar, bar_top"""
    def top(s):
        b={}
        for i in s:
            g=round(T[i,0]*12)
            if g not in b or T[b[g],2]<T[i,2]: b[g]=i
        return list(b.values())
    u,p=np.unique(T[:,4],return_inverse=True)
    if len(u)<2: h=top(range(len(T))); return [h]*4
    W,w,c=feats(T[:,:4],p,len(u),bar); k=M['track'].predict_proba(W)[:,1].argmax(); a=np.where(p==k)[0]; q=path(chance(M['bar'],w),c,M['cost']); b=np.maximum((T[:,0]/bar+1e-6).astype(int),0); z=np.where(p==q[b])[0]; return [list(a),top(a),list(z),top(z)]
if __name__=='__main__':
    from sklearn.ensemble import HistGradientBoostingClassifier as H
    t=time.time(); Q=sorted(glob.glob(sys.argv[1]+'/*.npz'),key=os.path.getsize,reverse=True)
    with Pool(8) as P: R=[r for l in P.imap_unordered(rows,Q) for r in l]
    print('versions',len(R),'held back',sum(r[0] for r in R),'%.0fs'%(time.time()-t),flush=True); L=[r for r in R if not r[0]]; V=[r for r in R if r[0]]; M={}
    for k,g in(('track',lambda r:r[1]),('bar',lambda r:r[2:4])): X=np.concatenate([g(r)[0] for r in L if g(r)]); y=np.concatenate([g(r)[1] for r in L if g(r)]); M[k]=H(max_iter=300,random_state=0,early_stopping=False).fit(X,y); print(k,X.shape,'%.0fs'%(time.time()-t),flush=True)
    v=[r[1] for r in V if r[1]]; print('held-back songs whose melody part is picked %.1f%% of'%(100*np.mean([y[M['track'].predict_proba(x)[:,1].argmax()] for x,y in v])),len(v)); E=[(chance(M['bar'],w),c,Y) for *_,e in V if e for w,c,Y in[e]]
    sc={g:np.mean([Y[path(p,c,g),np.arange(Y.shape[1])].sum()/Y.sum() for p,c,Y in E]) for g in(0,1,2,4,8,16)}; M['cost']=max(sc,key=sc.get); print('melody notes in the chosen part, by cost',{k:round(100*x,2) for k,x in sc.items()},'on',len(E),'songs; chosen',M['cost'],'%.0fs'%(time.time()-t)); pickle.dump(M,open(sys.argv[2],'wb'))
