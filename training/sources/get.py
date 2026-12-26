"""Up to four songs each of many artists from midis101.com, one request a second: big/<artist>__<slug>.mid"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import urllib.request,urllib.parse,re,time,random,os,html
A="""abba|beatles|queen|elton john|madonna|michael jackson|whitney houston|mariah carey|celine dion|phil collins|genesis|sting|police|u2|coldplay|oasis|robbie williams|take that|backstreet boys|britney spears|christina aguilera|beyonce|rihanna|lady gaga|katy perry|adele|ed sheeran|maroon 5|bruno mars|green day|nirvana|metallica|bon jovi|aerosmith|guns n roses|scorpions|deep purple|led zeppelin|pink floyd|rolling stones|the doors|eagles|fleetwood mac|dire straits|eric clapton|santana|toto|journey|foreigner|chicago|bee gees|donna summer|boney m|village people|earth wind|stevie wonder|lionel richie|marvin gaye|ray charles|aretha franklin|frank sinatra|dean martin|nat king cole|elvis presley|buddy holly|chuck berry|roy orbison|everly brothers|neil diamond|simon garfunkel|bob dylan|carpenters|barry manilow|billy joel|rod stewart|cher|tina turner|cyndi lauper|duran duran|depeche mode|pet shop boys|a-ha|roxette|ace of base|cranberries|corrs|shania twain|garth brooks|johnny cash|dolly parton|kenny rogers|john denver|willie nelson|alan jackson|eros ramazzotti|laura pausini|andrea bocelli|zucchero|adriano celentano|umberto tozzi|julio iglesias|enrique iglesias|shakira|ricky martin|luis miguel|gloria estefan|roberto carlos|caetano|tom jobim|edith piaf|charles aznavour|jacques brel|johnny hallyday|patricia kaas|nena|udo jurgens|bob marley|christmas|disney|gospel""".split('|')
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read()
random.seed(3); n=0; seen=set(re.findall(r'(\d+)-',' '.join(os.listdir('f'))))
for a in A:
    try: s=g('https://midis101.com/search/'+urllib.parse.quote(a)).decode('utf8','replace')
    except Exception as e: print(a,repr(e)[:60],flush=True); time.sleep(3); continue
    L=sorted({x for x in re.findall(r'href="/free-midi/([\w\-]+)"',s)}); random.shuffle(L); k=0; time.sleep(1)
    for x in L:
        i=x.split('-')[0]
        if i in seen or k==4: continue
        seen.add(i)
        try: d=g('https://midis101.com/download/'+x)
        except Exception as e: print(x,repr(e)[:60],flush=True); time.sleep(3); continue
        time.sleep(1); k+=1
        if d[:4]==b'MThd' and len(d)<2_000_000: open(f"big/{a.replace(' ','_')}__{x[:80]}.mid",'wb').write(d); n+=1
    print(a,k,n,flush=True)
print('ALLDONE',n)
