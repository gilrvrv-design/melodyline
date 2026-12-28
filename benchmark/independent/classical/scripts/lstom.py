"""Kosta et al. 2022 (MIT), after the authors' code: six features, 6 layers of 2x140, focal loss, pieces of 50 notes. No weights are published, so: lstom.py data | train <released|bidirectional> | pop
released: the authors feed one note at a time, so both 'directions' only look back. Here each is an LSTM run over the song, which gives the same numbers."""
import os,sys,json,time,glob,pickle,numpy as np,torch
from torch import nn
from multiprocessing import Pool
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); D=os.environ.get('LSTOM_DIR') or R+'/data/nets/lstom'; DEV='cuda' if torch.cuda.is_available() else 'cpu'
MAJ=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]); MIN=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
NAMES=dict(zip('C C# Db D D# Eb E Fb F F# Gb G G# Ab A A# Bb B Cb'.split(),[0,1,1,2,3,3,4,4,5,6,6,7,8,8,9,10,10,11,11]))
def key(pit,dur):
    h=np.bincount(np.asarray(pit,int)%12,np.asarray(dur,float),12); q=lambda x:np.nan_to_num(np.corrcoef(h,x)[0,1]); return max((q(np.roll(p,k)),k,m) for m,p in(('M',MAJ),('m',MIN)) for k in range(12))[1:]
def quant(s,d):
    """Starts to the nearest eighth or sixth of a beat, lengths to a quarter of a beat, small overlaps removed (align_and_quantise_notes)."""
    a,b=np.round(s*8)/8,np.round(s*6)/6; s2=np.where(np.abs(s-a)<=np.abs(s-b),a,b); d=np.asarray(d,float).copy(); i=np.arange(len(s))
    # the next later start among the notes that follow
    for k in range(len(s)):
        n=next((s2[j] for j in range(k+1,min(len(s),k+400)) if s2[j]>s2[k]+1e-9),None); q=np.round(d[k]*4)/4
        if n is None: d[k]=q
        else:
            e=s2[k]+d[k]-n; d[k]=min(n-s2[k],q) if e<-1e-9 else d[k] if abs(e)<=1e-9 else n-s2[k] if e<.25 else q
    return s2,d
def feats(s,d,p,k,meas=4):
    """Notes in order; s and d in quarters; k is (tonic, M or m)."""
    s,d=quant(np.asarray(s,float),np.asarray(d,float)); p=np.asarray(p,int); e=s+d; lo=np.zeros(len(s)); hi=np.zeros(len(s)); act=[]; o=np.argsort(s,kind='stable'); i=0
    while i<len(o):
        j=i
        while j<len(o) and s[o[j]]==s[o[i]]: j+=1
        t=s[o[i]]; act=[x for x in act if e[x]>t]+[x for x in o[i:j] if e[x]>t]; P=np.unique(p[act]) if act else np.zeros(0,int)
        for x in o[i:j]:
            if e[x]<=t: continue
            q=int(np.searchsorted(P,p[x])); lo[x]=p[x]-P[q-1] if q else 0; hi[x]=P[q+1]-p[x] if q+1<len(P) else 0
        i=j
    sc=[0,2,4,5,7,9,11] if k[1]=='M' else [0,2,3,5,7,8,10]; return np.stack([p,d*4,lo,hi,s%meas,np.isin((p-k[0])%12,sc)]).astype(np.float32)
def song(n):
    import mido
    f=f'{D}/pop/POP909/{n}'; m=mido.MidiFile(f'{f}/{n}.mid'); N=[]
    for tr in m.tracks:
        t=0; on={}
        for x in tr:
            t+=x.time
            if x.type=='note_on' and x.velocity: on.setdefault(x.note,[]).append(t)
            elif x.type in('note_on','note_off') and on.get(x.note): a=on[x.note].pop(0); N.append((a/m.ticks_per_beat,(t-a)/m.ticks_per_beat,x.note,tr.name=='MELODY'))
    N.sort(key=lambda x:(x[0],x[2])); N=np.array(N,float); K=[l.split() for l in open(f+'/key_audio.txt') if l.strip()]
    k=key(N[:,2],N[:,1])
    kt=(NAMES[K[0][2].split(':')[0]],'M' if 'maj' in K[0][2] else 'm') if len(K)==1 else k
    b=int(max(float(l.split()[1]) for l in open(f+'/beat_audio.txt') if l.strip())); return n,N,np.vstack([feats(N[:,0],N[:,1],N[:,2],kt,4 if b in(1,2,4) else 3),N[:,3]]).astype(np.float32),k
class Net(nn.Module):
    def __init__(s,both,h=140,L=6):
        super().__init__(); s.both=both
        if both: s.l=nn.LSTM(6,h,L,bidirectional=True)
        else: s.f=nn.ModuleList(nn.LSTM(6 if i==0 else 2*h,h) for i in range(L)); s.b=nn.ModuleList(nn.LSTM(6 if i==0 else 2*h,h) for i in range(L))
        s.fc=nn.Linear(2*h,1)
    def forward(s,x):
        if s.both: x=s.l(x)[0]
        else:
            for f,b in zip(s.f,s.b): x=torch.cat([f(x)[0],b(x)[0]],-1)
        return torch.sigmoid(s.fc(x))[...,0]
def loss(p,y):
    b=nn.functional.binary_cross_entropy(p,y); return (torch.where(y>.5,.75,.25)*(1-torch.exp(-b))**2*b).mean()
def data():
    S={k:[x[:3] for x in v] for k,v in pickle.load(open(D+'/split/split.pkl','rb')).items()}; print({k:len(v) for k,v in S.items()}); A=sorted({x for v in S.values() for x in v})
    with Pool(5) as p: Z={r[0]:r[1:] for r in p.map(song,A,chunksize=8)}
    pickle.dump((S,Z),open(D+'/pop.pkl','wb')); print('notes',sum(len(z[0]) for z in Z.values()),'melody share',np.mean(np.concatenate([z[0][:,3] for z in Z.values()])).round(3))
def names(S): return [next(k for k in S if w in k) for w in('train','valid','test')]
def train(v):
    torch.manual_seed(0); np.random.seed(0); S,Z=pickle.load(open(D+'/pop.pkl','rb')); a,b,_=names(S); F=np.hstack([Z[n][1][:6] for n in S[a]+S[b]]); mu,sd=F.mean(1),F.std(1)
    def cut(q): return torch.tensor(np.stack([X[:,i:i+50] for n in S[q] for X in[Z[n][1]] for i in range(0,X.shape[1]//50*50,50)]),device=DEV)
    T,V=cut(a),cut(b)
    for X in(T,V): X[:,:6]=(X[:,:6]-torch.tensor(mu,device=DEV)[None,:,None])/torch.tensor(sd,device=DEV)[None,:,None]
    net=Net(v=='bidirectional').to(DEV); opt=torch.optim.Adam(net.parameters()); H=[]; pat=0; t=time.time(); print('pieces',len(T),len(V),'parameters',sum(x.numel() for x in net.parameters()),flush=True)
    for ep in range(150):
        if pat>=3: break
        net.train()
        for I in torch.randperm(len(T),device=DEV).split(150): x=T[I]; opt.zero_grad(); l=loss(net(x[:,:6].permute(2,0,1)).T,x[:,6]); l.backward(); opt.step()
        net.eval(); f=[]
        with torch.no_grad():
            for I in torch.randperm(len(V),device=DEV).split(150): x=V[I]; p=net(x[:,:6].permute(2,0,1)).T>.5; y=x[:,6]>.5; f.append(float(2*(p&y).sum()/(p.sum()+y.sum())))
        H.append(round(float(np.mean(f)),3)); pat=pat+1 if H[-1]<np.mean(H[-5:]) else 0; print(ep,H[-1],'%.0fs'%(time.time()-t),flush=True)
    torch.save((net.state_dict(),mu,sd,H),f'{D}/{v}.pt')
class Model:
    def __init__(s,v): w,s.mu,s.sd,_=torch.load(f'{D}/{v}.pt',weights_only=False,map_location=DEV); s.n=Net(v=='bidirectional').to(DEV); s.n.load_state_dict(w); s.n.eval()
    def select(s,p,st,d):
        """Notes in order of start, ties by pitch; quarters. (all likely notes, the likeliest at each start)"""
        X=feats(st,d,p,key(p,d)); x=torch.tensor(((X.T-s.mu)/s.sd)[:,None],dtype=torch.float32,device=DEV)
        with torch.no_grad(): q=s.n(x)[:,0].cpu().numpy()
        best={}
        for i in range(len(q)):
            g=round(st[i]*24)
            if g not in best or q[best[g]]<q[i]: best[g]=int(i)
        return np.flatnonzero(q>=.5).tolist(),sorted(best.values())
def pop():
    import csv
    S,Z=pickle.load(open(D+'/pop.pkl','rb')); B=list(csv.DictReader(open(R+'/melodyline/benchmark/independent/pop909_scores.csv'))); f=None
    for v in('released','bidirectional'):
        if not os.path.exists(f'{D}/{v}.pt'): continue
        m=Model(v); O=[]
        for r in B:
            N=Z[r['song']][0]; hi={}; f=lambda y,x:200*y[x].sum()/(y.sum()+len(x))
            for i in range(len(N)):
                g=round(N[i,0]*24)
                if g not in hi or N[hi[g],2]<N[i,2]: hi[g]=i
            O.append([f(N[:,3],np.array(s,int)) if len(s) else 0 for s in(*m.select(N[:,2],N[:,0],N[:,1]),list(hi.values()))])
        print(v,'mine: all, one, highest',np.mean(O,0).round(2),'recorded',[np.mean([float(r[c]) for r in B]).round(2) for c in(f'lstom_{v}_pitch',f'lstom_{v}_pitch_mono','highest_note')])
if __name__=='__main__': dict(data=data,pop=pop).get(sys.argv[1],lambda:train(sys.argv[2]))()
