"""A new random sample of BitMidi files, none of those the final exam's sample asked for:  v/<id>.mid"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import subprocess,concurrent.futures as cf,random,os,sys
get=lambda u:subprocess.run(['curl','-sL','-m','20','-A','Mozilla/5.0',u],capture_output=True).stdout
def dl(i):
    f=f'v/{i}.mid'
    if os.path.exists(f): return 1
    b=get(f'https://bitmidi.com/uploads/{i}.mid')
    if b[:4]==b'MThd' and 3000<len(b)<400_000: open(f,'wb').write(b); return 1
    return 0
final=set(random.Random(2026).sample(range(1,113000),3000))
ids=[i for i in random.Random(77).sample(range(1,113000),int(sys.argv[1])) if i not in final]
with cf.ThreadPoolExecutor(3) as p: print(len(ids),sum(p.map(dl,ids)),'GOT')
