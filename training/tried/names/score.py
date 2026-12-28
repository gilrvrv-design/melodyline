"""The hint on Lakh songs told by their words that have one named track: score.py lakh.pkl agree.pkl out.pkl [most]
F1 in the bars where the singer sings, onsets to an eighth of a beat, pitch class; for no hint and each W."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import pickle,hashlib,re,numpy as np; sys.path.insert(0,SRC)
from multiprocessing import Pool
from match import notes
import melodyline.finder as F
WS=(None,1.,2.,4.,30.)
def held(q):
    """As build9: the songs of exam9, by title."""
    t=re.sub(r'\\.\\d+$','',os.path.basename(q)[:-4]) if '/g/' not in q else os.path.basename(q)[:-4].split('__',2)[2]
    import unicodedata; n=lambda s:re.sub(r'[^a-z0-9]','',re.sub(r'\\b(the|a|an|and|feat.*|ft.*)\\b','',re.sub(r'\\(.*?\\)|\\[.*?\\]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())))
    return int(hashlib.md5(n(t).encode()).hexdigest(),16)%100<4
def top(L):
    """A part's line: its highest note at each onset."""
    d={}
    for s,dur,p,v in L:
        if round(s*8) not in d or d[round(s*8)]<p: d[round(s*8)]=p
    return {(k,p%12) for k,p in d.items()}
def one(a):
    """The first two passes once; then the line with no hint, with each W, and the checked name at each share in TS."""
    q,c,sung,ok=a
    try: tc,sig=notes(q)
    except Exception: return None
    ks=sorted(tc,key=lambda k:-len(tc[k]))[:15]
    if c not in ks or sum(map(len,tc.values()))>12000: return None
    bar=sig[0]*4/sig[1]; players=[tc[k] for k in ks]; K=lambda L:{(round(s*8),p%12) for s,d,p,v in L}; truth=K([x for k in ks if k in sung for x in tc[k]]); bars={int(s/8/bar) for s,_ in truth}
    f1=lambda G:(lambda G:2*len(G&truth)/max(1,len(G)+len(truth)))({k for k in G if int(k[0]/8/bar) in bars})
    N=F.Notes.of(players,sig); first,second=F._trees(); clues=F.note_clues(N); clean=np.nan_to_num(clues,nan=F.MISSING); initial=first.chance(clean); context=F.chances_around(N,initial); base=second.chance(context); lead=ks.index(c); out=[]
    for w in WS:
        ch=base
        if w is not None: F.LEAD=w; ch=F._leaning(base,N.player==lead)
        ch=F.duet_chance(N,clean,initial,context,ch) if N.players==2 else F.carried(N,ch,clues)
        got=[N.source[i] for i in sorted({*F.best_line(N,ch),*np.flatnonzero(N.alone).tolist()})]; out.append(f1(K([players[a][i] for a,i in got])))
        if w is None: share=np.mean([a==lead for a,i in got]) if got else 0.; plain=out[0]
    line=f1(top(players[lead])); return q,ok,held(q),len(ks),out,float(share),line
if __name__=='__main__':
    R=pickle.load(open(sys.argv[1],'rb')); A=[o for o in pickle.load(open(sys.argv[2],'rb')) if o[1]]; r=np.random.default_rng(0); pick=set(r.permutation(len(A))[:int(sys.argv[4])].tolist()) if len(sys.argv)>4 else set(range(len(A)))
    A=[o for i,o in enumerate(A) if i in pick or not o[3] or held(o[0])]; O=[]
    with Pool(3) as p:
        for o in p.imap_unordered(one,[(o[0],o[1],[tuple(x) for x in R[o[0]][2]],o[3]) for o in A],chunksize=2):
            if o: O.append(o)
            if len(O)%25==0: pickle.dump(O,open(sys.argv[3],'wb')); print(len(O),flush=True)
    pickle.dump(O,open(sys.argv[3],'wb')); TS=(.3,.5,.7,.9)
    for name,S in(('all',O),('songs kept out of training',[o for o in O if o[2]]),('the name is the singer',[o for o in O if o[1]]),('the name is not the singer',[o for o in O if not o[1]]),('3 or 4 parts',[o for o in O if o[3]<=4]),('5 or more parts',[o for o in O if o[3]>4])):
        if not S: continue
        v=np.array([o[4] for o in S]); sh=np.array([o[5] for o in S]); ln=np.array([o[6] for o in S])
        print(f'{name:28}{len(S):4}  boost '+'  '.join(f'{"none" if w is None else w:>4}: {100*x:5.1f}' for w,x in zip(WS,v.mean(0)))+' | checked '+'  '.join(f'{t}: {100*np.where(sh>=t,ln,v[:,0]).mean():5.1f} ({(sh>=t).mean():.0%} trusted)' for t in TS)+f' | named line alone {100*ln.mean():5.1f}')
