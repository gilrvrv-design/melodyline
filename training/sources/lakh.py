"""Which Lakh files say which part is the melody: by their words, or by a track's name. lakh.pkl: path -> (how, part, same, sig, parts)"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import glob,os,re,sys,pickle,collections,mido
from multiprocessing import Pool
import keep
MEL=re.compile(r'\b(melod(y|ie|ia)|vocals?|voice|vox|voc|sing(er|ing)|lead ?(voc|vox|sing)\w*|canto|voz|gesang|chant|lyrics?|words)\b',re.I); NOT=re.compile(r'back|bkg|harm|choir|chorus|2nd|second|voices|oohs?|aahs?|bg|b\.? ?v',re.I)
def one(q):
    try:
        if os.path.getsize(q)>400_000: return q,'big'
        m=mido.MidiFile(q,clip=True); parts=collections.Counter(); names={}; sig=None
        for i,t in enumerate(m.tracks):
            for x in t:
                if x.type=='note_on' and x.velocity and x.channel!=9: parts[i,x.channel]+=1
                if x.type=='track_name': names.setdefault(i,x.name.strip())
                if x.type=='time_signature' and sig is None: sig=(x.numerator,x.denominator)
        n=len(parts)
        if not parts or sum(parts.values())<150: return q,'short'
        w=keep.one(q)[1]
        if not isinstance(w,str): return q,('words',w[1][0],w[1],sig or(4,4),n)
        c=[k for k in parts if MEL.search(names.get(k[0],'')) and not NOT.search(names[k[0]]) and parts[k]>=60]
        if len(c)==1 and n>=2: return q,('name:'+names[c[0][0]][:24],c[0],c,sig or(4,4),n)
        return q,('unsaid',None,[],sig or(4,4),n)
    except Exception as e: return q,'unread'
if __name__=='__main__':
    Q=sorted(glob.glob(sys.argv[1]+'/*/*.mid')); 
    with Pool(3) as p: R=dict(p.imap_unordered(one,Q,chunksize=16))
    pickle.dump(R,open('lakh.pkl','wb')); song=lambda q:(q.split('/')[-2],re.sub(r'(\.\d+)?\.mid$','',q.split('/')[-1]).lower()); G=collections.defaultdict(list)
    for q,r in R.items():
        if not isinstance(r,str): G[song(q)].append(r)
    say=lambda r:r[0].split(':')[0]; print(collections.Counter(r if isinstance(r,str) else say(r) for r in R.values())); print('songs',len(G),'with 2+ versions',sum(len(v)>1 for v in G.values()),'songs whose melody one version tells',sum(any(r[1] for r in v) for v in G.values()),'other versions of those',sum(sum(not r[1] for r in v) for v in G.values() if any(r[1] for r in v)))
    print('parts',sorted(collections.Counter(min(r[4],6) for r in R.values() if not isinstance(r,str)).items()),'said, by parts',sorted(collections.Counter(min(r[4],6) for r in R.values() if not isinstance(r,str) and r[1]).items()))
