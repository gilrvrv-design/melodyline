"""Fast first pass over Lakh: keeps files with 20+ lyric or text events, or a track named like a singer. pre.py <scratch>"""
import sys,site,os,tarfile,re,time,pickle; sys.path.append(site.getusersitepackages()); S=sys.argv[1]
from multiprocessing import Pool
MEL=re.compile(rb'\b(melod(y|ie|ia)|vocals?|voice|vox|voc|sing(er|ing)|lead ?(voc|vox|sing)\w*|canto|voz|gesang|chant|lyrics?|words)\b',re.I)
def job(L):
    o=[]
    for n,b in L:
        w=b.count(b'\xff\x05')+b.count(b'\xff\x01')>=20
        if w or any(MEL.search(b[m.end()+1:m.end()+1+b[m.end()]]) for m in re.finditer(rb'\xff\x03',b) if m.end()<len(b)): open(f'{S}/w/big/cand/{n}','wb').write(b); o.append(n)
    return o
def chunks():
    L=[];sz=0
    with tarfile.open(S+'/src/lmd/lmd_full.tar.gz','r|gz') as z:
        for m in z:
            n=os.path.basename(m.name)
            if m.isfile() and re.fullmatch(r'[0-9a-f]{32}\.mid',n):
                ALL.append(n)
                if m.size>400_000: continue
                L.append((n,z.extractfile(m).read())); sz+=m.size
                if len(L)==200: yield L; L=[]
    if L: yield L
ALL=[]
if __name__=='__main__':
    from threading import Semaphore
    os.makedirs(S+'/w/big/cand',exist_ok=True); t=time.time(); sem=Semaphore(30); C=[]
    def feed():
        for c in chunks(): sem.acquire(); yield c
    with Pool(3) as P:
        for o in P.imap_unordered(job,feed()): sem.release(); C+=o
    pickle.dump((sorted(ALL),sorted(C)),open(S+'/w/big/pre.pkl','wb')); print('files',len(ALL),'candidates',len(C),'%.0fs'%(time.time()-t))
