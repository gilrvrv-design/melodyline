import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import subprocess,re,sys,collections
from mp import P
OK=open('ok_all.txt').read().split(); get=lambda u:subprocess.run(['curl','-sL','-m','25','-A','Mozilla/5.0',u],capture_output=True).stdout
B='https://www.mfiles.co.uk/'; L=set()
for pg in('midi-traditional.htm','midi-original.htm','classical-midi.htm','christmas-music-and-carols.htm','folk-music-and-songs.htm','church-music-and-hymns.htm','traditional-music.htm','national-anthems.htm','nursery-rhymes.htm','midi-files.htm'):
    s=get(B+pg).decode('utf8','replace'); L|=set(re.findall(r'href="([^"]+\.mid)"',s))
    for sub in set(re.findall(r'href="(scores/[^"]+\.htm)"',s)):
        if any(re.search(P[k][2],sub.lower()) for k in OK): L|={('scores/'+x if '/' not in x else x) for x in re.findall(r'href="([^"]+\.mid)"',get(B+sub).decode('utf8','replace'))}
print(len(L)); n=collections.Counter()
for u in sorted(L):
    nm=u.split('/')[-1].lower()
    for k in OK:
        if re.search(P[k][2],nm):
            b=get(u if u.startswith('http') else B+u.lstrip('/'))
            if b[:4]==b'MThd': open(f"v/{k}__mf_{re.sub(r'[^a-z0-9]+','-',nm[:-4])[:50]}.mid",'wb').write(b); n[k]+=1
            break
print(n)
