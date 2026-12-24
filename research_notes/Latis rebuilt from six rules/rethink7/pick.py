import re,json,random
R='/home/user/conlang/'
def ok(s,a,b):
    w=s.split()
    if not a<=len(w)<=b: return False
    if re.search(r'["“”:;()\d*]',s): return False
    return not any(x[0].isupper() and not re.match(r"I\b|God\b",x) for x in w[1:])
def every(l,n): return [l[int((i+.5)*len(l)/n)] for i in range(n)]
tt=[l.split(' = ')[0].strip() for l in open(R+'english/translate-tests.txt') if ' = ' in l and l[0]!='#']
one=lambda s: len(re.findall(r'[.!?]',s))==1
own=[s for s in tt if one(s) and ok(s,5,14)]
t=open('src/aesop.txt').read(); t=t[t.index('The Wolf and the Lamb',300000 if len(t)>3e5 else 0) if 0 else 0:]
t=t.replace('\r','')
# body = from the end of the preface to the end mark
i=t.index("AESOP’S FABLES\n",20000) if "AESOP’S FABLES\n" in t[20000:] else None
print(i)
t=t[60000:t.index('*** END')]
paras=[' '.join(p.split()) for p in t.split('\n\n') if len(p)>120]
ss=[s.strip() for p in paras for s in re.split(r'(?<=[.!?])\s+',p)]
# Aesop writes animals with capitals; so lower-case known kinds before the name filter
an='Lion Lions Mouse Wolf Wolves Lamb Dog Dogs Fox Foxes Ass Asses Horse Ox Oxen Crow Crab Bull Bulls Goat Goats Frog Frogs Hare Hares Tortoise Eagle Kid Cat Cats Mice Bear Stag Snake Serpent Shepherd Bee Bees Ant Ants Jackdaw Peacock Crane Hen Cock Swan Ape Monkey Camel Heifer Mule Bat Weasel Weasels Fly Flies Gnat Sheep Hawk Kite Birds Bird Farmer Huntsman Hunter Traveler Boy Man Woman Charger Miller Master Boar Swallow Raven Fisherman Doves Pigeon Partridge Kites Oak Reeds Trees Fowler Thief Butcher Cook Groom Calf Hound Hounds Lioness Porker Pig Sow Tree Tuna-fish Dolphin Trumpeter Lark Thieves Crabs Father Mother'.split()
lo=lambda s:re.sub(r'(?<!^)\b('+'|'.join(an)+r')\b',lambda m:m[1].lower(),s)
ss=[lo(s) for s in ss]; ae=[s for s in ss if one(s) and ok(s,5,14) and '’s Fable' not in s and s[0].isupper()]
print(len(own),len(ae))
short=[s for s in tt if one(s) and ok(s,3,4)]
hard="""The wolf chased the boy.
The boy chased the wolf.
The dog that the woman fears bit the man.
The old man left.
The man is old.
He threatened her with a fake gun.
No child slept.
Not every child slept.
If it rains, the road will be closed.
The bridge fell because the river rose.
The river is older than the city.
Is the doctor awake?
The man is called Wolf.
She was a soldier and will be a king.
The king left without his sword.""".split('\n')
P=[l.split(' = ') for l in open(R+'words/phrases.txt') if ' = ' in l and l[0]!='#']
G=[l.split(' = ')[0].strip() for l in open(R+'words/glyphs.txt') if ' = ' in l and l[0]!='#']
secs={};c=None
for l in open(R+'words/glyphs.txt'):
    if l.startswith('## '): c=l[3:].strip()
    elif ' = ' in l and l[0]!='#': secs.setdefault(c,[]).append(l.split(' = ')[0].strip())
print({k:len(v) for k,v in secs.items()},secs['Grammar'],secs['Links'],secs['Ideas'][:80])
d=dict(own=every(own,20),aesop=every(ae,20),hard=hard,short=every(short,15),
 words=random.Random(7).sample([(a.strip(),b.strip()) for a,b in P if '-' not in a],40),secs=secs)
json.dump(d,open('items.json','w'),indent=1)
for k in ('own','aesop','short','words'): print(k,*d[k],sep='\n  ')
d=json.load(open('items.json'))
def off(l,n,used,o): 
    r=[l[int((i+o)*len(l)/n)] for i in range(n)]; return [x for x in r if x not in used]
json.dump(dict(own=off(own,20,d['own'],.2),aesop=off(ae,20,d['aesop'],.2)),open('items2.json','w'),indent=1)
