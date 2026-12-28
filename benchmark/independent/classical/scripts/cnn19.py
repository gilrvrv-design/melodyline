"""Simonetta et al. 2019 (MIT; weights CC BY) without Theano: two valid convolutions, their transposes, clustering threshold, shortest path."""
import os,pickle,heapq,glob,numpy as np,torch
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); DIR=os.environ.get('CNN_DIR') or glob.glob(R+'/data/nets/cnn/Symbolic*')[0]
DEV='cuda' if torch.cuda.is_available() else 'cpu'
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if (m,n) in{('numpy','ndarray'),('numpy','dtype')}: return getattr(np,n)
        if (m,n)==('numpy.core.multiarray','_reconstruct'): return np._core.multiarray._reconstruct
        raise pickle.UnpicklingError(m+'.'+n)
class Net:
    def __init__(s,w):
        P=U(open(f'{DIR}/nn_kernels_{w}.pkl','rb'),encoding='latin1').load(); s.switch=bool(P[-1]); A=[np.asarray(p) for p in P[:-1]]; s.shapes=[a.shape for a in A]; W=[a for a in A if a.ndim==4]; s.W1,s.W2=[torch.tensor(w[:,:,::-1,::-1].copy(),dtype=torch.float32,device=DEV) for w in W[:2]]   # Theano flips its kernels
    def __call__(s,X):
        import torch.nn.functional as F; out=[]
        with torch.no_grad():
            for b in torch.split(torch.tensor(X,dtype=torch.float32,device=DEV)[:,None],16):
                h=F.conv2d(b,s.W1); z=torch.sigmoid(F.conv2d(h,s.W2)); g=F.conv_transpose2d(z*z*(1-z),s.W2); o=torch.sigmoid(F.conv_transpose2d(g,s.W1))*b; out.append((b-o if s.switch else o)[:,0].cpu().numpy())
        return np.concatenate(out)
def threshold(a):
    """Centroid linkage of numbers on a line, down to two groups; the top of the lower one."""
    v,c=np.unique(a[a>1e-15].ravel(),return_counts=True); n=len(v)
    if n<2: return 0.
    m=v.astype(float).tolist(); w=c.astype(float).tolist(); hi=v.tolist(); L=list(range(-1,n-1)); N=list(range(1,n+1)); N[-1]=-1; al=[0]*n; H=[(m[i+1]-m[i],i,i+1,0,0) for i in range(n-1)]; heapq.heapify(H); k=n
    while k>2:
        d,i,j,a_,b_=heapq.heappop(H)
        if al[i]!=a_ or al[j]!=b_ or al[i]<0 or al[j]<0: continue
        m[i]=(m[i]*w[i]+m[j]*w[j])/(w[i]+w[j]); w[i]+=w[j]; hi[i]=hi[j]; al[i]+=1; al[j]=-1; N[i]=N[j]; k-=1
        if N[i]>=0: L[N[i]]=i; heapq.heappush(H,(m[N[i]]-m[i],i,N[i],al[i],al[N[i]]))
        if L[i]>=0: heapq.heappush(H,(m[i]-m[L[i]],L[i],i,al[L[i]],al[i]))
    return hi[0]
def path(on,off,pit,p,quirk):
    """The authors' graph; quirk: they compare the note before's pitch, not its onset, when they look for the last successor."""
    n=len(on); ok=p>=0; best=np.full(n,np.inf); prev=np.full(n,-2); found=False; last=pit[0]
    for i in range(n):
        if on[i]>last and found: break
        if ok[i]: found=True; best[i]=-p[i]; prev[i]=-1; last=on[i]
    end=np.zeros(n,bool); lo=last
    for i in range(n):
        f=False; j=max(i+1,int(np.searchsorted(on,off[i])))
        while j<n:
            if f and (pit[j-1] if quirk else on[j-1])<on[j]: break
            if ok[j]:
                f=True; lo=on[j]
                if best[i]-p[j]<best[j]: best[j]=best[i]-p[j]; prev[j]=i
            j+=1
        if not f: end[i]=True
    end|=on==lo; e=np.flatnonzero(end&np.isfinite(best))
    if not len(e): return []
    i=int(e[best[e].argmin()]); r=[]
    while i>=0: r.append(i); i=int(prev[i])
    return r[::-1]
def select(net,pit,on,dur,quirk=True):
    """Notes in order of onset, in quarters: (all likely notes, one at a time)."""
    pit=np.asarray(pit).astype(int); on=np.asarray(on,float); off=on+np.asarray(dur,float); t=on.min(); a=np.round((on-t)*8).astype(int); b=np.maximum(a+1,np.round((off-t)*8).astype(int)-1); W=int(max(b.max(),1)); X=np.zeros((128,32+(W//32+3)*32),np.float32)
    for x,y,z in zip(pit,a,b): X[x,32+y:32+z]=1
    k=(X.shape[1]-32)//32; Y=net(np.stack([X[:,i*32:i*32+64] for i in range(k)])); O=np.zeros_like(X)
    for i in range(k): O[:,i*32:i*32+64]+=Y[i]/2
    th=threshold(O); p=np.array([np.median(O[x,32+y:32+z]) for x,y,z in zip(pit,a,b)]); p=np.where(p<th,-.5,p); return np.flatnonzero(p>0).tolist(),path(a+32,b+32,pit,p,quirk)
