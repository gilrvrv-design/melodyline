"""BitMidi files found by searching for kinds of music without a singer: v/<id>.mid (the final exam's sampled ids are passed over)."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import json,subprocess,urllib.parse,concurrent.futures as cf,re,os,random
get=lambda u:subprocess.run(['curl','-sL','-m','20','-A','Mozilla/5.0',u],capture_output=True).stdout
Q='''bach mozart beethoven haydn handel vivaldi schubert chopin brahms tchaikovsky dvorak grieg strauss verdi wagner rossini bizet mendelssohn schumann liszt debussy
ravel satie joplin sousa purcell telemann corelli pachelbel offenbach puccini saint-saens mussorgsky rimsky borodin elgar holst faure albeniz paganini czerny clementi
symphony sonata concerto quartet quintet trio overture suite prelude fugue minuet menuet waltz polka march rag mazurka nocturne etude invention cantata chorale hymn
aria opera ballet serenade rondo allegro andante adagio scherzo gavotte bourree sarabande gigue canon variations fantasia rhapsody tango
christmas carol noel traditional folk anthem national irish scottish english american german french russian italian spanish
classical piano organ violin flute guitar brass band orchestra strings choir recorder
amazing silent jingle joy holy night bells greensleeves danny yankee dixie auld swan danube nutcracker carmen figaro william messiah requiem ave gloria'''.split()
final=set(random.Random(2026).sample(range(1,113000),3000)); jobs={}
def find(q):
    o={}
    for pg in range(8):
        try:
            r=json.loads(get('https://bitmidi.com/api/midi/search?'+urllib.parse.urlencode(dict(q=q,page=pg))))['result']
            for x in r['results']: o[int(re.sub(r'[^0-9]','',x['downloadUrl']))]=x['name']
            if pg+1>=r['pageTotal']: break
        except Exception as e: break
    return o
def dl(i):
    f=f'v/{i}.mid'
    if os.path.exists(f): return 0
    b=get(f'https://bitmidi.com/uploads/{i}.mid')
    if b[:4]==b'MThd' and 3000<len(b)<400_000: open(f,'wb').write(b); return 1
    return 0
with cf.ThreadPoolExecutor(2) as p:
    for o in p.map(find,Q): jobs.update(o)
    ids=[i for i in jobs if i not in final]; json.dump({i:jobs[i] for i in ids},open('names.json','w')); print('found',len(jobs),'to get',len(ids),flush=True); print('new files',sum(p.map(dl,ids)),'GOT')
