"""60 ideas and their wrong choices, taken by rule. Fixed before any system was tested.
Pool: the 1,500 commonest word families in film subtitles (note 03's list), at least 4 letters, whose commonest
WordNet kind holds at least 70% of its sense counts (min 5 counts). Class = that kind. Left out: every idea named
as an example in notes 01, 02, 03 and 05, and names/insults/kin terms by a WordNet rule. Then a seeded draw of 20 per class."""
import pickle, random, re, json, sys
import numpy as np
from collections import defaultdict
R='/tmp/claude-0/s/127178390579/scratchpad/rethink3/data/'
d=pickle.load(open(R+'prep.pkl','rb')); heads=d['heads']; nb=d['nb']; syn=d['syn']
LEX="adj.all adj.pert adv.all noun.Tops noun.act noun.animal noun.artifact noun.attribute noun.body noun.cognition noun.communication noun.event noun.feeling noun.food noun.group noun.location noun.motive noun.object noun.person noun.phenomenon noun.plant noun.possession noun.process noun.quantity noun.relation noun.shape noun.state noun.substance noun.time verb.body".split()
cnt=defaultdict(lambda:defaultdict(int))
for l in open(R+'wn/WordNet-3.0/dict/index.sense'):
    k,off,n,c=l.split(); w,r=k.split('%'); ss,lf=r.split(':')[:2]
    lf=int(lf); kind='verb' if ss=='2' else 'adj' if ss in'35' else 'adv' if ss=='4' else LEX[lf]
    cnt[w][kind]+=int(c)
THING={'noun.'+x for x in'animal artifact body food object plant substance'.split()}
HAPP={'verb','noun.act','noun.event','noun.phenomenon','noun.process'}
QUAL={'adj'}|{'noun.'+x for x in'attribute cognition feeling location motive possession quantity relation shape state time'.split()}
def cls(w):
    c=cnt[w]; t=sum(c.values())
    if t<5: return
    for n,s in(('thing',THING),('happening',HAPP),('quality',QUAL)):
        if sum(c[k] for k in s)>=.7*t: return n
used=set()
base='/home/user/conlang/research_notes/Latis rebuilt from six rules/'
for f in('01 lines that change points.md','02 multimodal glyphs.md','03 procedural words.md','05 cold basic meanings.md'):
    t=open(base+f).read()
    for it in re.findall(r'\*([^*\n]+)\*',t)+re.findall(r'^\| ([^|]+) \|',t,re.M): used|=set(re.findall(r'[a-z]+',it.lower()))
    if f[:2]in('01',): used|=set(re.findall(r'[a-z]+',' '.join(re.findall(r'```(.*?)```',t,re.S)).lower()))
used|=set("want love hate mind self soul god truth fiction right beautiful nothing existence life death person machine war peace money law crime freedom debt good bad".split())
stop=set("have been will would could should must might shall does done were thing something someone everything anything everyone anyone this that these those there here what when where which very just only also even well much more most some other another same able ever never".split())
pool=defaultdict(list)
for w in heads[:1500]:
    if len(w)<4 or w in used or w in stop: continue
    c=cls(w)
    if c: pool[c].append(w)
if __name__=='__main__':
    rng=random.Random(6); T={c:rng.sample(pool[c],20) for c in('thing','happening','quality')}
    print({c:len(pool[c]) for c in pool}); 
    for c in T: print(c,T[c])
    allp=sorted(sum(pool.values(),[])); taken=set(sum(T.values(),[]))
    big=[w for w in heads[:3000] if len(w)>2 and w not in stop]
    V=np.array([nb[w] for w in big]); V/=np.linalg.norm(V,axis=1,keepdims=True)
    sset=defaultdict(set)
    for k,(ws,_,_) in syn.items():
        for x in ws: sset[x.lower()].add(k)
    items=[]
    for c in T:
        for i,w in enumerate(T[c]):
            near=i%2==0
            if near:
                v=nb[w]/np.linalg.norm(nb[w]); o=np.argsort(-(V@v)); c30=[]
                for j in o:
                    x=big[j]
                    if x==w or x[:4]==w[:4] or sset[x]&sset[w]: continue
                    c30.append(x)
                    if len(c30)==30: break
                wrong=rng.sample(c30,4)
            else: wrong=rng.sample([x for x in allp if x!=w],4)
            ch=wrong+[w]; rng.shuffle(ch); items.append(dict(idea=w,cls=c,kind='similar' if near else 'random',choices=ch))
    json.dump(items,open('ideas.json','w'),indent=1)
    for it in items: print(it['idea'],it['cls'],it['kind'],it['choices'])
