"""The pieces of the final exam's versions: where the melody is known from, and what to look for."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import re,numpy as np
# name: (mutopia file in k/, part) or a written tune; search words; what a file's name must hold
P={
 'nachtmusik':(('nachtmusik__0_eine-kleine-nachtmusik-mvt1.mid',(1,1)),['eine kleine nachtmusik','kleine nachtmusik','nachtmusik','serenade k525'],r'nacht|k525|kv525|serenade-no-13'),
 'minuetg':(('minuetg__3_anna-magdalena-04.mid',(1,0)),['minuet in g','bach minuet','minuet g major','menuet bach','lovers concerto'],r'minuet|menuet'),
 'mapleleaf':(('mapleleaf__0_maple.mid',(1,0)),['maple leaf rag','maple leaf','mapleleaf'],r'maple'),
 'gounod':(('avemaria__1_AveMaria-PianoViolin.mid',(1,0)),['ave maria gounod','ave maria bach','ave maria'],r'ave'),
 'musette':(('musette__0_anna-magdalena-22.mid',(1,0)),['musette bach','musette','musette in d'],r'musette'),
 'wedding':(('wedding__0_Sommernachtstraum-wedding-march.mid',(1,0)),['wedding march','mendelssohn wedding','hochzeitsmarsch'],r'wedding|hochzeit'),
 'deck':('G 1.5 F .5 E 1 D 1 C 1 D 1 E 1 C 1 D .5 E .5 F .5 D .5 E 1.5 D .5 C 1 B3 1 C 2 G 1.5 F .5 E 1 D 1 C 1 D 1 E 1 C 1 D .5 E .5 F .5 D .5 E 1.5 D .5 C 1 B3 1 C 2 D 1.5 E .5 F 1 D 1 E 1.5 F .5 G 1 D 1 E .5 F# .5 G 1 A .5 B .5 C5 1 B 1 A 1 G 2 G 1.5 F .5 E 1 D 1 C 1 D 1 E 1 C 1 A .5 A .5 A .5 A .5 G 1.5 F .5 E 1 D 1 C 2',['deck the halls','deck the hall','deck halls'],r'deck'),
 'adeste':('G 1 G 2 D 1 G 1 A 2 D 2 B 1 A 1 B 1 C5 1 B 2 A 1 G 1 G 2 F# 1 E 1 F# 1 G 1 A 1 B 1 F# 2 E 1.5 D .5 D 3 D5 1 D5 1 C5 1 B 1 C5 2 B 2 A 1 B 1 G 1 A 1 F# 1.5 E .5 D 1 G 1 G 1 F# 1 G 1 A 1 G 2 D 1 B 1 B 1 A 1 B 1 C5 1 B 2 A 1 B 1 C5 1 B 1 A 1 G 1 F# 2 G 1 C5 1 B 2 A 1.5 G .5 G 3',['o come all ye faithful','adeste fideles','come all ye faithful'],r'faithful|adeste'),
 'auld':('G3 1 C 1.5 C .5 C 1 E 1 D 1.5 C .5 D 1 E 1 C 1.5 C .5 E 1 G 1 A 3 A 1 G 1.5 E .5 E 1 C 1 D 1.5 C .5 D 1 E 1 C 1.5 A3 .5 A3 1 G3 1 C 3 A 1 G 1.5 E .5 E 1 C 1 D 1.5 C .5 D 1 A 1 G 1.5 E .5 E 1 G 1 A 3 C5 1 G 1.5 E .5 E 1 C 1 D 1.5 C .5 D 1 E 1 C 1.5 A3 .5 A3 1 G3 1 C 3',['auld lang syne','auld lang','old lang syne'],r'auld|lang-?syne'),
 'susanna':('C .5 D .5 E 1 G 1 G 1.5 A .5 G 1 E 1 C 1.5 D .5 E 1 E 1 D 1 C 1 D 3 C .5 D .5 E 1 G 1 G 1.5 A .5 G 1 E 1 C 1.5 D .5 E 1 E 1 D 1 D 1 C 3 F 2 F 2 A 1 A 2 A 1 G 1 G 1 E 1 C 1 D 3 C .5 D .5 E 1 G 1 G 1.5 A .5 G 1 E 1 C 1.5 D .5 E 1 E 1 D 1 D 1 C 3',['oh susanna','o susanna','susanna'],r'susan'),
 'yankee':('C .5 C .5 D .5 E .5 C .5 E .5 D .5 G3 .5 C .5 C .5 D .5 E .5 C 1 B3 1 C .5 C .5 D .5 E .5 F .5 E .5 D .5 C .5 B3 .5 G3 .5 A3 .5 B3 .5 C 1 C 1 A3 .75 B3 .25 A3 .5 G3 .5 A3 .5 B3 .5 C 1 G3 .75 A3 .25 G3 .5 F3 .5 E3 1 G3 1 A3 .75 B3 .25 A3 .5 G3 .5 A3 .5 B3 .5 C .5 A3 .5 G3 .5 C .5 B3 .5 D .5 C 1 C 1',['yankee doodle','yankee'],r'yankee'),
 'tannenbaum':('G3 1 C .75 C .25 C 1.5 D .5 E .75 E .25 E 1.5 E .5 D .5 E .5 F 1 B3 1 D 1 C 1 G3 1 C .75 C .25 C 1.5 D .5 E .75 E .25 E 1.5 E .5 D .5 E .5 F 1 B3 1 D 1 C 1 G .5 G .5 E .5 A 1.5 G .5 G .5 F .5 F 1.5 F .5 F .5 D .5 G 1.5 F .5 F .5 E .5 E 1 G3 1 C .75 C .25 C 1.5 D .5 E .75 E .25 E 1.5 E .5 D .5 E .5 F 1 B3 1 D 1 C 1',['o christmas tree','o tannenbaum','christmas tree','tannenbaum'],r'tannenbaum|christmas-?tree'),
 'scarborough':('D 2 D 1 A 2 A 1 E 1.5 F .5 E 1 D 6 A 1 C5 1 D5 2 C5 1 A 1 B 1 G 1 A 6 D5 1 D5 2 D5 1 C5 2 A 1 A 1 G 1 F 1 E 1 C 5 D 2 A 1 G 2 F 1 E 1 D 1 C 1 D 6',['scarborough fair','scarborough'],r'scarb'),
 'greensleeves':('A 1 C5 2 D5 1 E5 1.5 F5 .5 E5 1 D5 2 B 1 G 1.5 A .5 B 1 C5 2 A 1 A 1.5 G# .5 A 1 B 2 G# 1 E 2 A 1 C5 2 D5 1 E5 1.5 F5 .5 E5 1 D5 2 B 1 G 1.5 A .5 B 1 C5 1.5 B .5 A 1 G# 1.5 F# .5 G# 1 A 3 A 3 G5 3 G5 1.5 F#5 .5 E5 1 D5 2 B 1 G 1.5 A .5 B 1 C5 2 A 1 A 1.5 G# .5 A 1 B 2 G# 1 E 3 G5 3 G5 1.5 F#5 .5 E5 1 D5 2 B 1 G 1.5 A .5 B 1 C5 1.5 B .5 A 1 G# 1.5 F# .5 G# 1 A 3 A 3', ['greensleeves', 'what child is this', 'green sleeves'], 'green|what-?child'),
 'angels':('E 1 E 1 E 1 G 1 G 1.5 F .5 E 2 E 1 D 1 E 1 G 1 E 1.5 D .5 C 2 E 1 E 1 E 1 G 1 G 1.5 F .5 E 2 E 1 D 1 E 1 G 1 E 1.5 D .5 C 2 G 2 A .5 G .5 F .5 E .5 F 2 G .5 F .5 E .5 D .5 E 2 F .5 E .5 D .5 C .5 D 1.5 G3 .5 G3 2 C 1 D 1 E 1 F 1 E 2 D 2 G 2 A .5 G .5 F .5 E .5 F 2 G .5 F .5 E .5 D .5 E 2 F .5 E .5 D .5 C .5 D 1.5 G3 .5 G3 2 C 1 D 1 E 1 F 1 E 2 D 2 C 4', ['angels we have heard on high', 'angels we have heard', 'gloria in excelsis'], 'angels-?we'),
 'wenceslas':('C 1 C 1 C 1 D 1 C 1 C 1 G3 2 A3 1 G3 1 A3 1 B3 1 C 2 C 2 C 1 C 1 C 1 D 1 C 1 C 1 G3 2 A3 1 G3 1 A3 1 B3 1 C 2 C 2 G 1 F 1 E 1 D 1 E 1 D 1 C 2 A3 1 G3 1 A3 1 B3 1 C 2 C 2 G3 1 G3 1 A3 1 B3 1 C 1 C 1 D 2 G 1 F 1 E 1 D 1 C 2 F 2 C 4', ['good king wenceslas', 'wenceslas'], 'wenc'),
 'manger':('G 1 G 1.5 F .5 E 1 E 1 D 1 C 1 C 1 B3 1 A3 1 G3 2 G3 1 G3 1.5 A3 .5 G3 1 G3 1 D 1 B3 1 A3 1 G3 1 C 1 E 2 G 1 G 1.5 F .5 E 1 E 1 D 1 C 1 C 1 B3 1 A3 1 G3 2 G3 1 F 1.5 E .5 D 1 E 1 D 1 C 1 D 1 A3 1 B3 1 C 2', ['away in a manger', 'away in manger'], 'manger'),
 'banner':('G .75 E .25 C 1 E 1 G 1 C5 2 E5 .75 D5 .25 C5 1 E 1 F# 1 G 2 G .5 G .5 E5 1.5 D5 .5 C5 1 B 2 A .75 B .25 C5 1 C5 1 G 1 E 1 C 1 G .75 E .25 C 1 E 1 G 1 C5 2 E5 .75 D5 .25 C5 1 E 1 F# 1 G 2 G .5 G .5 E5 1.5 D5 .5 C5 1 B 2 A .75 B .25 C5 1 C5 1 G 1 E 1 C 1 E5 .5 E5 .5 E5 1 F5 1 G5 1 G5 2 F5 .5 E5 .5 D5 1 E5 1 F5 1 F5 2 F5 1 E5 1.5 D5 .5 C5 1 B 2 A .75 B .25 C5 1 E 1 F# 1 G 2 G 1 C5 1 C5 1 C5 .5 B .5 A 1 A 1 A 1 D5 1 F5 .5 E5 .5 D5 .5 C5 .5 C5 1 B 1 G .5 G .5 C5 1.5 D5 .5 E5 .5 F5 .5 G5 2 C5 .5 D5 .5 E5 1.5 F5 .5 D5 1 C5 2', ['star spangled banner', 'star spangled', 'national anthem usa'], 'spangled'),
 'tetris':('E5 1 B .5 C5 .5 D5 1 C5 .5 B .5 A 1 A .5 C5 .5 E5 1 D5 .5 C5 .5 B 1.5 C5 .5 D5 1 E5 1 C5 1 A 1 A 2.5 D5 1 F5 .5 A5 1 G5 .5 F5 .5 E5 1.5 C5 .5 E5 1 D5 .5 C5 .5 B 1 B .5 C5 .5 D5 1 E5 1 C5 1 A 1 A 2 E5 1 B .5 C5 .5 D5 1 C5 .5 B .5 A 1 A .5 C5 .5 E5 1 D5 .5 C5 .5 B 1.5 C5 .5 D5 1 E5 1 C5 1 A 1 A 2.5 D5 1 F5 .5 A5 1 G5 .5 F5 .5 E5 1.5 C5 .5 E5 1 D5 .5 C5 .5 B 1 B .5 C5 .5 D5 1 E5 1 C5 1 A 1 A 2 ', ['tetris', 'korobeiniki', 'tetris theme'], 'tetris|korobe'),
 'mountainking':('B3 .5 C# .5 D .5 E .5 F# .5 D .5 F# 1 F .5 C# .5 F 1 E .5 C .5 E 1 B3 .5 C# .5 D .5 E .5 F# .5 D .5 F# .5 B .5 A .5 F# .5 D .5 F# .5 A 2 B3 .5 C# .5 D .5 E .5 F# .5 D .5 F# 1 F .5 C# .5 F 1 E .5 C .5 E 1 B3 .5 C# .5 D .5 E .5 F# .5 D .5 F# .5 B .5 A .5 F# .5 D .5 F# .5 A 2', ['in the hall of the mountain king', 'mountain king', 'peer gynt'], 'mountain|peer|gynt|grieg'),
 'cancan':('C 1 D .5 F .5 E .5 D .5 G 1 G 1 G .5 A .5 E .5 F .5 D 1 D 1 D .5 F .5 E .5 D .5 C .5 C5 .5 B .5 A .5 G .5 F .5 E .5 D .5 C 1 D .5 F .5 E .5 D .5 G 1 G 1 G .5 A .5 E .5 F .5 D 1 D 1 D .5 F .5 E .5 D .5 C .5 C5 .5 B .5 A .5 G .5 F .5 E .5 D .5 C 2', ['can can', 'cancan', 'offenbach', 'orpheus in the underworld', 'galop infernal'], 'can-?can|offenbach|orph|galop'),
}
PC={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def tune(s):
    w=s.split(); t=0; o=[]
    for n,d in zip(w[::2],w[1::2]):
        m=re.match(r'([A-G])(#?)(\d?)$',n); o.append((t,float(d),12*(int(m[3] or 4)+1)+PC[m[1]]+(m[2]=='#'))); t+=float(d)
    return np.array(o)
def top(N):
    d={}
    for s,l,p,v in N:
        if round(s*12) not in d or d[round(s*12)][2]<p: d[round(s*12)]=(s,l,p)
    return np.array([d[k] for k in sorted(d)])
def known(k):
    from match import notes
    src=P[k][0]
    if isinstance(src,str): return tune(src)
    c,_=notes('k/'+src[0]); return top(c[src[1]])
