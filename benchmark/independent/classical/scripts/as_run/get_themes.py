"""Only the small symbolic files of the MTD archive, by range requests."""
import io,os,sys,urllib.request,zipfile,concurrent.futures as cf
U='https://www.audiolabs-erlangen.de/media/pages/resources/MIR/MTD/4ec4322b40-1602145389/MTD_1.0.0.zip'; D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/data/themes/mtd/'
class R(io.RawIOBase):
    def __init__(s,n): s.n=n;s.p=0;s.c={}
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def block(s,k):
        if k not in s.c:
            q=urllib.request.Request(U,headers={'Range':f'bytes={k<<20}-{min(((k+1)<<20)-1,s.n-1)}','User-Agent':'python'}); s.c[k]=urllib.request.urlopen(q,timeout=60).read()
        return s.c[k]
    def read(s,n=-1):
        n=s.n-s.p if n<0 else min(n,s.n-s.p); o=b''
        while n>0: k=s.p>>20; b=s.block(k)[s.p-(k<<20):][:n]; o+=b; s.p+=len(b); n-=len(b)
        return o
    def readinto(s,b): d=s.read(len(b)); b[:len(d)]=d; return len(d)
z=zipfile.ZipFile(R(2752575555)); L=z.infolist(); import collections; print(collections.Counter((os.path.dirname(i.filename),os.path.splitext(i.filename)[1]) for i in L)); print([i.filename for i in L[:5]])
want=[i for i in L if not i.is_dir() and i.file_size<3_000_000 and (i.filename.lower().endswith(('.md','.txt','LICENSE'.lower())) or ('SCORE_CSV' in i.filename or 'data_META' in i.filename) or i.filename.endswith('.csv') and i.filename.count('/')<=1)]
print(len(want),'files',sum(i.compress_size for i in want)>>10,'KB, spread over',len({i.header_offset>>20 for i in want}),'MB')
if len(sys.argv)>1:
    for i in want:
        n=os.path.basename(i.filename); n=n if 'SCORE_CSV' not in i.filename else 'S_'+n; assert n and not set(n)&set('\\/:') and n!='..'; open(D+n,'wb').write(z.read(i))
