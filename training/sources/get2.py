"""Up to four songs each of many artists from midis101.com, one request a second: big2/<artist>__<slug>.mid"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import urllib.request,urllib.parse,re,time,random,os,html
A="""tom jones|cliff richard|shadows|hollies|kinks|the who|beach boys|monkees|mamas papas|creedence|jimi hendrix|the band|neil young|james taylor|carole king|joni mitchell|cat stevens|leonard cohen|don mclean|america|doobie brothers|steely dan|supertramp|electric light orchestra|yes|kansas|boston|styx|reo speedwagon|heart|pat benatar|blondie|pretenders|eurythmics|culture club|wham|spandau ballet|tears for fears|simple minds|inxs|crowded house|men at work|the cure|the smiths|r.e.m|radiohead|blur|pulp|verve|travis|keane|snow patrol|james blunt|david gray|dido|norah jones|amy winehouse|alicia keys|john legend|usher|boyz ii men|tlc|destinys child|spice girls|westlife|boyzone|steps|s club|kylie minogue|jennifer lopez|pink|avril lavigne|evanescence|linkin park|red hot chili|pearl jam|foo fighters|offspring|blink 182|no doubt|alanis morissette|sheryl crow|savage garden|natalie imbruglia|roxy music|bryan adams|richard marx|michael bolton|peter cetera|air supply|lobo|bread|bobby vinton|paul anka|neil sedaka|connie francis|brenda lee|patsy cline|hank williams|george strait|reba|leann rimes|randy travis|brooks dunn|tim mcgraw|al bano|pooh|lucio battisti|vasco rossi|ligabue|nek|tiziano ferro|gianni morandi|mina|claudio baglioni|juanes|mana|alejandro sanz|juan gabriel|rocio durcal|jose jose|cristian castro|chayanne|gipsy kings|legiao urbana|roupa nova|djavan|gilberto gil|chico buarque|jorge ben|zeze|leonardo|daniel|falco|helene fischer|wolfgang petry|peter maffay|claude francois|joe dassin|michel sardou|francis cabrel|jean jacques goldman""".split('|')
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read()
random.seed(4); n=0; seen=set(re.findall(r'(\d+)-',' '.join(os.listdir('f')+[x.split('__')[1] for x in os.listdir('big')])))
for a in A:
    try: s=g('https://midis101.com/search/'+urllib.parse.quote(a)).decode('utf8','replace')
    except Exception as e: print(a,repr(e)[:60],flush=True); time.sleep(3); continue
    L=sorted({x for x in re.findall(r'href="/free-midi/([\w\-]+)"',s)}); random.shuffle(L); k=0; time.sleep(1)
    for x in L:
        i=x.split('-')[0]
        if i in seen or k==6: continue
        seen.add(i)
        try: d=g('https://midis101.com/download/'+x)
        except Exception as e: print(x,repr(e)[:60],flush=True); time.sleep(3); continue
        time.sleep(1); k+=1
        if d[:4]==b'MThd' and len(d)<2_000_000: open(f"big2/{a.replace(' ','_')}__{x[:80]}.mid",'wb').write(d); n+=1
    print(a,k,n,flush=True)
print('ALLDONE',n)
