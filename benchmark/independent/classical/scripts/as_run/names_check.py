"""Where a file has both a melody name and fitting words: do they point to the same part? names_check.py <files> <workers>"""
import os,sys,glob,collections,random,time,pickle; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
os.environ['MELODYLINE_WORK']=R+'/data/songs/files'; sys.path[:0]=[R+'/melodyline/training/sources']
import numpy as np,mido
from multiprocessing import Pool
def one(q):
    import keep; from lakh import MEL,NOT
    try:
        m=mido.MidiFile(q,clip=True); names={}; parts=collections.Counter()
        for i,t in enumerate(m.tracks):
            for x in t:
                if x.type=='track_name': names.setdefault(i,x.name.strip())
                if x.type=='note_on' and x.velocity and x.channel!=9: parts[i,x.channel]+=1
        c=[k for k in parts if MEL.search(names.get(k[0],'')) and not NOT.search(names[k[0]]) and parts[k]>=60]
        if len(c)!=1: return 'no single name'
        w=keep.one(q)[1]
        if isinstance(w,str): return 'words: '+w
        ch,same,_,fit=w; g=lambda k:{(round(a*8),p%12) for a,_,p,_ in ch[k]}; a,b=g(c[0]),g(same[0]); s=np.array([n[2] for n in sorted(ch[same[0]])]); iv=np.diff(s).astype(int)
        return dict(ok=c[0] in same,name=names[c[0][0]],other=names.get(same[0][0],''),f1=2*len(a&b)/(len(a)+len(b)),onset=len({x for x,_ in a}&{x for x,_ in b})/max(len({x for x,_ in b}),1),fit=fit,gr={tuple(iv[i:i+8]) for i in range(len(iv)-7)},parts=len(parts),q=os.path.basename(q))
    except Exception as e: return 'unread'
if __name__=='__main__':
    t=time.time(); Q=sorted(glob.glob(R+'/data/lakh_names/*.mid')); random.Random(20261228).shuffle(Q); Q=Q[:int(sys.argv[1])]
    with Pool(int(sys.argv[2])) as p: A=p.map(one,Q,chunksize=16)
    print(len(Q),collections.Counter(x if isinstance(x,str) else 'both' for x in A)); B=[x for x in A if isinstance(x,dict)]; ix=collections.defaultdict(list); K=[]
    for x in B:
        c=collections.Counter(j for g in x['gr'] for j in ix.get(g,()))
        if any(n>.2*max(1,min(len(x['gr']),len(K[j]['gr']))) for j,n in c.items()): continue
        [ix[g].append(len(K)) for g in x['gr']]; K.append(x)
    pickle.dump(K,open(R+'/data/work/names.pkl','wb')); ok=np.array([x['ok'] for x in K]); f=np.array([x['f1'] for x in K]); g=np.random.default_rng(0); q=ok[g.integers(0,len(K),(10000,len(K)))].mean(1)
    print('files with both',len(B),'different songs',len(K)); print('same part %.1f%% (%.1f to %.1f); all files %.1f%%'%(100*ok.mean(),*100*np.percentile(q,[2.5,97.5]),100*np.mean([x['ok'] for x in B])))
    print('agreement of the notes (F1, named part against sung part): mean %.1f; over 50%% in %.1f%%'%(100*f.mean(),100*(f>.5).mean()))
    word=lambda s:next((w for w in('melod','vocal','voice','vox','voc','lead','sing','canto','voz','gesang','chant','lyric','words') if w in s.lower()),'?')
    W=collections.defaultdict(list); [W[word(x['name'])].append(x['ok']) for x in K]; print({k:(len(v),round(100*np.mean(v),1)) for k,v in sorted(W.items(),key=lambda a:-len(a[1]))})
    D=[x for x in K if not x['ok']]; print('disagree',len(D),'of them sharing over half the notes',sum(x['f1']>.5 for x in D),'moving together (onsets >60%)',sum(x['onset']>.6 for x in D)); [print('  named:',repr(x['name'][:28]),'words fit:',repr(x['other'][:28]),'F1 %.2f onsets %.2f'%(x['f1'],x['onset'])) for x in D[:24]]; print('%.0fs'%(time.time()-t))
