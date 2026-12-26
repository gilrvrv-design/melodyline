"""PDMX pieces for a solo instrument and a piano: duo.pkl"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,json; sys.argv[0]=''
from pdmx import *
import csv
csv.field_size_limit(10**9); T=lambda v:(v or '').strip().lower() in('true','1','1.0'); F=lambda x:float(x or 0)
def rows(p):
    for d in csv.DictReader(open(p)):
        if T(d['license_conflict']) or not T(d['subset:deduplicated']) or not T(d['subset:all_valid']) or int(F(d['n_tracks']))!=2 or F(d['song_length.bars'])<16 or F(d['n_notes'])<150: continue
        a=[int(x) for x in d['tracks'].split('-') if x.isdigit()]
        if len(a)==2 and min(a)<8 and (40<=max(a)<48 or 56<=max(a)<80): yield d['mxl'],d['title'],d['composer_name']
def duo(a):
    f,t,w=a
    try:
        z=zipfile.ZipFile(f); n=[x for x in z.namelist() if x.endswith('.xml') and 'META' not in x][0]; P=[part(p) for p in ET.fromstring(z.read(n)).findall('part')]
    except Exception as e: return 'unread'
    if len(P)!=2: return 'parts'
    P.sort(key=lambda p:len(p[0])/max(1,len({round(s*24) for s,_,_ in p[0]}))); V,B=P[0][0],P[1][0]
    if len(V)<60 or len(B)<80: return 'short'
    on=lambda q:len({round(s*24) for s,_,_ in q})
    if len(V)>1.05*on(V): return 'solo in chords'
    if len(B)<1.3*on(B): return 'no piano texture'
    return t,w,V,B,P[0][1]
if __name__=='__main__':
    if sys.argv[1]=='list': json.dump(list(rows(sys.argv[2])),open(sys.argv[3],'w'))
    else:
        J=[(sys.argv[2]+'/'+f.lstrip('./'),t,w) for f,t,w in json.load(open(sys.argv[3]))]
        with Pool(3) as p: R=p.map(duo,J,chunksize=16)
        K=[r for r in R if not isinstance(r,str)]; print(len(J),'kept',len(K),collections.Counter(r for r in R if isinstance(r,str))); pickle.dump(K,open(sys.argv[4],'wb'))
