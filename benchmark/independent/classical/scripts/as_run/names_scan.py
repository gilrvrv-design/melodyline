"""Files of lmd_full that hold a melody word and text events -> data/lakh_names/."""
import os,re,sys,tarfile,random,json,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=R+'/data/lakh_names'; os.makedirs(D,exist_ok=True); t=time.time()
W=re.compile(rb'\xff\x03[\x00-\x7f][^\xff\x00]{0,60}?(melod(y|ie|ia)|vocal|voice|vox|voc|sing|canto|voz|gesang|chant|lyric|words|lead)',re.I); n=0; w=0; C=[]
rng=random.Random(20261228)
with tarfile.open(R+'/data/lmd/lmd_full.tar.gz','r|gz') as z:
    for m in z:
        if not m.isfile() or not m.name.endswith('.mid'): continue
        n+=1; b=z.extractfile(m).read()
        if len(b)>400_000 or not W.search(b): continue
        w+=1
        if b.count(b'\xff\x05')+b.count(b'\xff\x01')<30: continue
        C.append((os.path.basename(m.name),b))
rng.shuffle(C); [open(f'{D}/{k}','wb').write(b) for k,b in C[:6000]]
print(json.dumps(dict(files=n,a_melody_word_in_a_name=w,and_text=len(C),taken=min(len(C),6000),seconds=round(time.time()-t))))
