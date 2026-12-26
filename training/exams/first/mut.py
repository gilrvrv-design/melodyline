import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import subprocess,re,sys,urllib.parse
Q={'turca':'alla turca','k545':'KV 545','nachtmusik':'kleine nachtmusik','minuetg':'Anh. 114','nocturne':'Nocturne Op. 9','traumerei':'Traumerei','mapleleaf':'maple leaf','airg':'air on the g','canon':'pachelbel canon','greensleeves':'greensleeves','silentnight':'stille nacht','amazing':'amazing grace','habanera':'habanera','toreador':'toreador','danube':'blauen donau','williamtell':'william tell','mountainking':'mountain king','humoresque':'humoresque','cancan':'orpheus','hungarian5':'hungarian dance','wedding':'wedding march','gymnopedie':'gymnopedie','avemaria':'ave maria','radetzky':'radetzky','sugarplum':'sugar plum','swanlake':'swan lake','auld':'auld lang syne','susanna':'susanna','jesu':'jesu joy','minuetboc':'boccherini','clair':'clair de lune','beethmin':'minuet in g','solfeggietto':'solfeggietto','liebestraum':'liebestraum','wildrider':'wilder reiter','gavotte':'gossec','largo':'ombra mai','morning':'morgenstimmung','turkishmarch':'ruins of athens','musette':'musette','happyfarmer':'frohlicher landmann','spring':'fruhlingslied','anitra':'anitra','solveig':'solveig'}
get=lambda u:subprocess.run(['curl','-sL','-m','25','-A','Mozilla/5.0',u],capture_output=True).stdout
for k,q in Q.items():
    h=get('https://www.mutopiaproject.org/cgibin/make-table.cgi?'+urllib.parse.urlencode(dict(searchingfor=q))).decode('utf8','ignore')
    L=re.findall(r'href="(https://www.mutopiaproject.org/ftp/[^"]*\.mid)"',h); print(k,len(L),[u.split('/ftp/')[1][:70] for u in L[:8]],flush=True)
    for n,u in enumerate(L[:6]):
        b=get(u)
        if b[:4]==b'MThd': open(f'k/{k}__{n}_{u.split("/")[-1]}','wb').write(b)
