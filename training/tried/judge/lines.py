"""What a judge sees of a line through a piece, a few bars at a time: ``Piece`` is the piece, ``seen`` a line's numbers for each window of W bars, ``right`` how right the line is there against the true melody. Nothing here asks which model found the line."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import numpy as np
from collections import Counter
W=4   # bars in a window
class Piece:
    def __init__(self,N,b):
        s,d,p,v,c=N.T; self.N,self.b=N,b; self.bar=(s/b+1e-6).astype(int); self.w=self.bar//W; self.nw=nw=int(self.w.max())+1
        g=np.round(s*12).astype(np.int64); u,inv,cnt=np.unique(g,return_inverse=True,return_counts=True); top=np.full(len(u),-1.); np.maximum.at(top,inv,p); low=np.full(len(u),999.); np.minimum.at(low,inv,p)
        self.top,self.low,self.cnt=top[inv],low[inv],cnt[inv]; first=np.r_[True,g[1:]!=g[:-1]] if (np.diff(g)>=0).all() else np.isin(np.arange(len(g)),np.unique(g,return_index=True)[1])
        self.n=np.bincount(self.w,minlength=nw).astype(float); self.on=np.bincount(self.w[first],minlength=nw).astype(float); z=np.maximum(self.n,1)
        self.pitch=np.bincount(self.w,p,nw)/z; self.vel=np.bincount(self.w,v,nw)/z; self.c=np.unique(c,return_inverse=True)[1]; self.C=int(self.c.max())+1
        self.by=np.zeros((nw,self.C)); np.add.at(self.by,(self.w,self.c),1); self.players=(self.by>0).sum(1).astype(float); self.g=g
        self.bars=len(np.unique(self.bar)); self.single=float((cnt==1).mean()); self.meanp=p.mean()
        # each player's own share of the top notes, and how many notes it sounds at a time
        self.ptop=np.array([(p[self.c==k]>=self.top[self.c==k]).mean() for k in range(self.C)]); self.pmean=np.array([p[self.c==k].mean() for k in range(self.C)]); self.pn=np.bincount(self.c,minlength=self.C)/len(N)
        self.pon=np.array([len(np.unique(g[self.c==k]))/max((self.c==k).sum(),1) for k in range(self.C)])
NAMES=[]
def seen(P,line,lm=None):
    """The numbers of ``line`` (positions in the piece) for every window: rows as windows. ``lm`` is a table of how melodies move (lm.py)."""
    N,b,nw=P.N,P.b,P.nw; L=np.sort(np.asarray(line,int)); m=len(L); F={}; nan=np.full(nw,np.nan)
    def put(k,x): F[k]=x
    if m==0: L=np.zeros(0,int)
    s,d,p,v=N[L,0],N[L,1],N[L,2],N[L,3]; c=P.c[L]; w=P.w[L]; n=np.bincount(w,minlength=nw).astype(float); z=np.where(n>0,n,np.nan)
    def A(x,k=None):
        """The mean of x in each window; x is of the notes, or of the notes ``k``."""
        if k is None: return np.bincount(w,np.nan_to_num(x),nw)/z
        h=np.bincount(w[k],minlength=nw); return np.bincount(w[k],np.nan_to_num(x),nw)/np.where(h>0,h,np.nan)
    put('n',n); put('share_on',n/np.maximum(P.on,1)); put('share_notes',n/np.maximum(P.n,1)); put('piece_n',P.n/W); put('piece_on',P.on/W); put('piece_players',P.players)
    mp=A(p); put('pitch',mp); put('pitch_sd',np.sqrt(np.maximum(A(p*p)-mp*mp,0))); put('pitch_rel',mp-P.pitch); put('is_top',A((p>=P.top[L]).astype(float))); put('below_top',A(P.top[L]-p)); put('above_low',A(p-P.low[L])); put('at_once',A(P.cnt[L].astype(float)))
    put('vel_rel',A(v)-P.vel); put('dur',A(d)); put('sound',np.bincount(w,d,nw)/(W*b)); put('on_beat',A((np.abs(s-np.round(s))<.05).astype(float))); put('on_half',A((np.abs(s*2-np.round(s*2))<.05).astype(float)))
    if m>1:
        k=np.arange(1,m); iv=np.abs(p[1:]-p[:-1]); io=s[1:]-s[:-1]; sg=np.sign(p[1:]-p[:-1])
        put('step',A(iv,k)); put('small',A((iv<=2).astype(float),k)); put('leap',A((iv>7).astype(float),k)); put('same',A((iv==0).astype(float),k)); put('octave',A((iv>=12).astype(float),k))
        put('ioi',A(io,k)); mio=A(io,k); put('ioi_sd',np.sqrt(np.maximum(A(io*io,k)-mio*mio,0))/np.maximum(mio,1e-3)); put('rest',A(np.maximum(io-d[:-1],0),k)); put('over',A((d[:-1]>io+.05).astype(float),k)); put('change',A((c[1:]!=c[:-1]).astype(float),k))
        turn=np.r_[0.,(sg[1:]*sg[:-1]<0).astype(float)]; put('turn',A(turn,k))
        # a figure of three steps heard again elsewhere in the line
        tok=np.clip(p[1:]-p[:-1],-12,12)*8+np.clip(np.round(np.log2(np.maximum(io,1e-3)/np.r_[io[0],np.maximum(io[:-1],1e-3)])),-2,2); key=[tuple(tok[i:i+3]) for i in range(len(tok)-2)]; cn=Counter(key); again=np.zeros(m); again[1:len(key)+1]=[cn[x]>1 for x in key]; put('again',A(again))
    else:
        for k in 'step small leap same octave ioi ioi_sd rest over change turn again'.split(): put(k,nan.copy())
    # who plays it
    by=np.zeros((nw,P.C)); np.add.at(by,(w,c),1); main=by.argmax(1); mine=by[np.arange(nw),main]; put('main_share',mine/z); put('main_used',mine/np.maximum(P.by[np.arange(nw),main],1)); put('line_players',(by>0).sum(1).astype(float))
    put('main_top',np.where(n>0,P.ptop[main],np.nan)); put('main_pitch',np.where(n>0,P.pmean[main]-P.meanp,np.nan)); put('main_n',np.where(n>0,P.pn[main],np.nan)); put('main_on',np.where(n>0,P.pon[main],np.nan))
    # the whole line, and this window against it
    if m:
        whole=np.bincount(c,minlength=P.C); wm=whole.argmax(); bars=len(np.unique(P.bar[L])); O=lambda x:np.full(nw,float(x))
        put('all_n',O(m/max(bars,1))); put('all_bars',O(bars/P.bars)); put('all_pitch',O(p.mean()-P.meanp)); put('all_top',O((p>=P.top[L]).mean())); put('all_main',O(whole[wm]/m)); put('all_players',O((whole>0).sum())); put('all_share',O(m/len(N)))
        put('all_change',O((c[1:]!=c[:-1]).mean() if m>1 else 0)); put('all_step',O(np.abs(np.diff(p)).mean() if m>1 else 0)); put('all_again',O(again.mean() if m>1 else 0)); put('vs_pitch',mp-p.mean()); put('vs_main',np.where(n>0,(main==wm).astype(float),np.nan)); put('vs_n',n/W-m/max(bars,1))
        nb=lambda x,h:np.r_[x[h:],[np.nan]*h] if h>0 else np.r_[[np.nan]*-h,x[:h]]
        put('before_n',nb(n,-1)); put('after_n',nb(n,1)); put('before_pitch',mp-nb(mp,-1)); put('after_pitch',mp-nb(mp,1)); put('before_main',(main==nb(main.astype(float),-1)).astype(float)); put('after_main',(main==nb(main.astype(float),1)).astype(float))
    else:
        for k in 'all_n all_bars all_pitch all_top all_main all_players all_share all_change all_step all_again vs_pitch vs_main vs_n before_n after_n before_pitch after_pitch before_main after_main'.split(): put(k,nan.copy())
    if lm is not None and m>2:
        from lm import likely
        ll=likely(lm,N,L); put('lm_step',A(ll[:,0])); put('lm_interval',A(ll[:,1])); put('lm_time',A(ll[:,2])); put('all_lm',np.full(nw,ll.sum(1).mean()))
    else:
        for k in 'lm_step lm_interval lm_time all_lm'.split(): put(k,nan.copy())
    put('players',np.full(nw,float(P.C))); put('single',np.full(nw,P.single)); put('bar',np.full(nw,float(b))); put('where',np.arange(nw)/max(nw-1,1)); put('piece_bars',np.full(nw,float(P.bars)))
    if not NAMES: NAMES[:]=list(F)
    return np.column_stack([F[k] for k in NAMES]).astype(np.float32)
def right(P,y,line):
    """For every window: the line's notes that are the melody's, the melody's notes and the line's, by time and note name, in the bars where the melody sounds; unknown notes left out."""
    N=P.N; y=np.asarray(y).astype(int); sing=np.zeros(P.bar.max()+1,bool); sing[P.bar[y==1]]=True; R=np.zeros((P.nw,3)); L=np.asarray(line,int); L=L[(y[L]>=0)&sing[P.bar[L]]] if len(L) else L
    K=lambda i:{(int(P.w[k]),round(N[k,0]*8),int(N[k,2])%12) for k in i}; a,b=K(np.where(y==1)[0]),K(L)
    for j,S in enumerate((a&b,a,b)):
        for k in S: R[k[0],j]+=1
    return R
