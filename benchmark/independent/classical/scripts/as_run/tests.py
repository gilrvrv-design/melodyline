"""Every test file as notes, the right answer and its rule. tests.py src|build
Rules are the repository's: final.version / mini.version (tunes), final.band (songs), fit/orchestra.py (Hauptstimme)."""
from common import *
import csv,glob,pickle,contextlib
from fractions import Fraction
from multiprocessing import Pool
W=ROOT+'/data/songs/files'; os.environ['MELODYLINE_WORK']=W; TR=ROOT+'/melodyline/training'; BM=ROOT+'/melodyline/benchmark'
sys.path+= [TR,TR+'/sources',TR+'/exams/first',TR+'/exams/second']; HA=ROOT+'/data/songs/files/more/H'; MC=ROOT+'/data/mctl/repo/mctl_symphony_dataset'
MON='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
def fl(x,near=None):
    """A number. A spreadsheet turned fractions such as 2122/3 into dates (Mar-22): the century is the one nearest the note before (measure numbers start again after a repeat)."""
    x=x.strip()
    if x[:3] in MON: m=MON.index(x[:3])+1; return min(((c*100+int(x[4:]))/m for c in range(100)),key=lambda v:abs(v-near))
    return float(Fraction(x))
def src(k):
    os.chdir(W+'/over/mini'); import src as S; return S.piece(k)
SRCP=None
def path(d,r):
    """versions.csv holds the first 58 letters of a file's name; of several files that begin so, the one with the listed number of melody notes (see tune)."""
    q=f"{d}/{r['piece']}__{r['file']}"; return [q+'.mid'] if os.path.exists(q+'.mid') else sorted(x.replace('\\','/') for x in glob.glob(glob.escape(q)+'*.mid'))
def tune(r):
    d=W+('/final/v' if r['exam']=='first' else '/over/mini/v'); Q=path(d,r)
    if not Q: return r['file'],'no file'
    R=[tune1(r,q) for q in Q]
    if len(Q)>1: print('several files',r['file'],[(os.path.basename(q)[-20:],isinstance(x,dict) and len(x['J']['key'])==int(r['melody_notes'])) for q,x in zip(Q,R)],flush=True)
    G=[x for x in R if isinstance(x,dict) and len(x['J']['key'])==int(r['melody_notes'])]; return (G or R)[0]
def tune1(r,q):
    global SRCP
    import final as X
    from match import match
    if r['exam']=='first': os.chdir(W+'/final'); import pieces; S=[pieces.known(r['piece'])]
    else:
        SRCP=SRCP or pickle.load(open(OUT+'/src.pkl','rb')); S=[s[4] for s in SRCP[r['piece']] if len(s[4])>=36]
    ks,T,P,pos,sig=X.read(q); R=[m for s in S if (m:=match(s,T)) is not None]
    if not R: return r['file'],'not matched'
    y,info=max(R,key=lambda m:m[1]['fit']); Y=np.where(y==1)[0]
    return item('tunes',r['file'],r['exam']+':'+r['piece'],P,sig,pos,dict(rule='tune',T=T,y=y,key=[(T[i,0],int(T[i,2])%12) for i in Y],high=X.highest(T)),float(r['melodyline_f1']))
def band(a):
    st,q,name,exp=a
    if not os.path.exists(q): q=(glob.glob(glob.escape(q[:-4])+'*.mid')+[q])[0].replace('\\','/')
    os.chdir(W+'/final'); import final as X,prepb; b=prepb.one(q)[1]
    if b is None: return name,'no singer: '+str(prepb.one(q)[2])
    ks,T,P,pos,sig=X.read(q); u=4/sig[1]; true=[i for i in range(len(T)) if ks[int(T[i,4])] in b[1]]
    return item(st,name,name,P,sig,pos,dict(rule='band',T=T,u=u,bar=sig[0],true=true,high=X.highest(T),how=b[2]),exp)
def item(st,name,unit,P,sig,pos,J,exp):
    n=Notes.of(P,sig); J['at']=np.array([pos[p][i] for p,i in n.source]); return dict(set=st,name=name,unit=unit,P=P,sig=sig,n=n,J=J,players=n.players,exp=exp)
def score(it,sel):
    J=it['J']
    if J['rule']=='keys':
        c={J['keys'][i] for i in sel}; return 200*len(c&J['truth'])/(len(c)+len(J['truth']))
    return tscore(J,[int(J['at'][i]) for i in sel])
def tscore(J,sel):
    T=J['T']
    if J['rule']=='tune':
        hit=set();ex=0
        for i in sel:
            h=[j for j,(a,p) in enumerate(J['key']) if abs(a-T[i,0])<.13 and p==int(T[i,2])%12]
            if h: hit.update(h)
            elif J['y'][i]==0: ex+=1
        return 200*len(hit)/(len(J['key'])+len(hit)+ex)
    u,bar=J['u'],J['bar']; sing={int(T[i,0]/u//bar) for i in J['true']}
    K=lambda s:{(round(T[i,0]/u*8),int(T[i,2])%12) for i in s if int(T[i,0]/u//bar) in sing}; A=K(J['true']); B=K(sel); return 200*len(A&B)/(len(A)+len(B))
def highest(it):
    if it['J']['rule']!='keys': return tscore(it['J'],it['J']['high'])
    n=it['n']; b={}
    for i in range(len(n)): 
        g=it['J']['keys'][i][0]
        if g not in b or n.pitch[b[g]]<n.pitch[i]: b[g]=i
    return score(it,b.values())
def haupt(skip):
    sys.path.insert(0,TR+'/fit'); import orchestra as O; from pathlib import Path; E={(r['measures'],r['movement']):float(r['v1.3.0_f1_pct']) for r in csv.DictReader(open(BM+'/orchestra.csv'))}; m='41-80' if skip else '1-40'
    with contextlib.redirect_stderr(None): L=list(O.examples(Path(HA),True,40 if skip else 0))
    return [dict(set='hauptstimme '+m,name=nm,unit=nm,P=P,sig=sig,n=n,J=dict(rule='keys',keys=O.keys(n),truth=tr),players=n.players,exp=E[m,nm]) for nm,P,sig,n,tr in L]
def mctl(mv):
    import xml.etree.ElementTree as ET
    for _,e in ET.iterparse(f'{MC}/{mv}/sheet.xml'):
        if e.tag=='time': sig=(int(e.findtext('beats')),int(e.findtext('beat-type'))); break
    parts=[]
    for q in sorted(glob.glob(f'{MC}/{mv}/annotations/note/*.csv')):
        L=f'{MC}/{mv}/annotations/layers/'+os.path.basename(q)
        if not os.path.exists(L): continue
        R=[(fl(r['onset']),fl(r['offset'])) for r in csv.DictReader(open(L,encoding='utf-8-sig',errors='replace')) if 'mel' in r['role']]
        N=[]; last=0.
        for r in csv.DictReader(open(q,encoding='utf-8-sig',errors='replace')):
            if r['midi_number']: last=fl(r['onset'],last); N.append((last,fl(r['offset'],last),int(fl(r['midi_number'])),0))
        parts.append([(a,b-a,p,m,any(x-1e-4<=a<y-1e-4 for x,y in R)) for a,b,p,m in N if b>a])
    # measures by their first onset in the downbeat table: windows of 40
    D=sorted({fl(list(r.values())[0]) for r in csv.DictReader(open(glob.glob(f'{MC}/{mv}/annotations/downbeat/*downbeat_all.csv')[0],encoding='utf-8-sig'))}); out=[]; u=4/sig[1]
    for w in range(0,len(D),40):
        a=D[w]; z=D[w+40] if w+40<len(D) else 1e9; V=[[((s-a)/u,d/u,p,80) for s,d,p,_,_ in x if a<=s<z] for x in parts]; M=[[t for s,_,_,_,t in x if a<=s<z] for x in parts]; k=[i for i,v in enumerate(V) if v]
        if len(k)<5: continue
        P=[V[i] for i in k]; M=[M[i] for i in k]; n=Notes.of(P,sig); keys=[(round(t*24),int(p)%12) for t,p in zip(n.start,n.pitch)]; tr={keys[j] for j,(p,i) in enumerate(n.source) if M[p][i]}
        if len(tr)<20: continue
        out.append(dict(set='mctl',name=f'{mv}:{w+1}',unit=mv,P=P,sig=sig,n=n,J=dict(rule='keys',keys=keys,truth=tr),players=n.players,exp=None))
    return out
def go(a):
    f,x=a
    try: return globals()[f](x)
    except Exception as e: return str(x)[:60],repr(e)[:120]
if __name__=='__main__':
    t=time.time(); os.makedirs(OUT,exist_ok=True)
    if sys.argv[1]=='src':
        K=open(ROOT+'/data/songs/lists/second-exam-ok_all.txt').read().split(); 
        with Pool(4) as p: pickle.dump(dict(p.imap_unordered(src,K)),open(OUT+'/src.pkl','wb')); print('src %.0fs'%(time.time()-t)); sys.exit()
    V=list(csv.DictReader(open(BM+'/versions.csv',encoding='utf8'))); I=BM+'/independent/'; L={r['lakh_md5']:float(r['melodyline']) for r in csv.DictReader(open(I+'random_scores.csv'))}
    A=[('tune',r) for r in V if r['exam']!='bands']+[('band',('bands',f"{W}/final/b/{r['file']}.mid",r['file'],float(r['melodyline_f1']))) for r in V if r['exam']=='bands']+[('band',('lakh',f'{ROOT}/data/lakh300/{k}.mid',k,e)) for k,e in L.items()]+[('mctl',m) for m in('mo1','mo2','mo3','mo4','dv1','dv2','dv3','dv4','tc2','tc4')]+[('haupt',0),('haupt',40)]
    with Pool(4) as p: R=p.map(go,A,chunksize=2)
    X=[y for x in R for y in(x if isinstance(x,list) else [x])]; bad=[x for x in X if isinstance(x,tuple)]; X=[x for x in X if isinstance(x,dict)]
    pickle.dump(X,open(OUT+'/tests.pkl','wb')); import collections; print(collections.Counter(x['set'] for x in X),'bad',bad[:5],len(bad),'%.0fs'%(time.time()-t))
