import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import json,subprocess,urllib.parse,concurrent.futures as cf,re,sys
Q={'elise':['fur elise','fuer elise','elise beethoven'],'entertainer':['entertainer joplin','the entertainer','entertainer'],'lullaby':['brahms lullaby','wiegenlied','brahms wiegenlied','lullaby brahms'],'ode':['ode to joy','beethoven symphony9 4','ninth symphony','joyful joyful']}
get=lambda u:subprocess.run(['curl','-sL','-m','15','-A','Mozilla/5.0',u],capture_output=True).stdout
jobs={}
for k,qs in Q.items():
    for q in qs:
        for pg in(0,1):
            try:
                for x in json.loads(get('https://bitmidi.com/api/midi/search?'+urllib.parse.urlencode(dict(q=q,page=pg))))['result']['results']:
                    n=x['name'].lower()
                    if {'elise':'elis' in n,'entertainer':'entertain' in n,'lullaby':('brahms' in n and ('lull' in n or 'wieg' in n)) or 'wiegenlied' in n,'ode':('joy' in n and ('ode' in n or 'joyful' in n)) or n=='ode.mid' or 'symphony9-4' in n}[k]: jobs[x['downloadUrl']]=(k,x['name'])
            except Exception as e: print(q,pg,repr(e)[:60])
def dl(a):
    u,(k,n)=a; b=get('https://bitmidi.com'+u); f=f"v/{k}__bit{re.sub(r'[^0-9]','',u)}_{re.sub(r'[^A-Za-z0-9]+','-',n[:-4])[:40]}.mid"
    if b[:4]==b'MThd' and len(b)<2_000_000: open(f,'wb').write(b); return f
with cf.ThreadPoolExecutor(5) as p: R=[x for x in p.map(dl,list(jobs.items())[:60]) if x]
print(len(jobs),len(R)); print('\n'.join(R))
