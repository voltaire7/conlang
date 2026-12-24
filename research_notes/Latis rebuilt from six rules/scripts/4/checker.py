"""A contradiction checker that knows only what is on the page: rows of columns, and a few +/- marks per sign.
WARNING: the marks below are assigned by hand by one model for this toy. They show what is possible, not what glyphs will do.
A mark: axis, + or -, when ('' = open, 'now'). '+' with open time: at some time. '-' with open time: at no time.
'before' marks say something about the column to the left, the way 'want' comes out of something that feels."""
from itertools import combinations
import sys
F='feels'; 
def m(s): return [(p[0:-1].split('@')[0],p[-1],p.split('@')[1][:-1] if '@' in p else '') for p in s.split()]
SELF={k:m(v) for ks,v in {
 'man woman king father husband farmer nurse teacher thief soldier hero dog cat horse cow bird bat whale fish animal I you':'feels+ alive+',
 'stone tree carrot knife book car door box road snow bread computer phone coat leaf song':'feels-','alive':'alive@now+'}.items() for k in ks.split()}
more={'stone':'alive-','knife':'alive-','book':'alive-','tree':'alive+','carrot':'alive+','woman':'male-','father':'male+','husband':'male+','king':'male+','man':'male+',
 'dead':'feels@now- alive@now- goes@now-','sleep':'awake@now-','awake':'awake@now+','open':'open@now+','closed':'open@now-','full':'full@now+','empty':'full@now-','fast':'fast@now+','slow':'fast@now-','white':'light@now+','black':'light@now-','safe':'safe@now+','danger':'safe@now-','visible':'seen@now+','invisible':'seen@now-','old':'old@now+','young':'old@now-','sad':'glad@now-','happy':'glad@now+','clothed':'clothes@now+','naked':'clothes@now-','liquid':'flows@now+','solid':'flows@now-','gas':'flows@now+','corner':'corner+','round':'corner-'}
for k,v in more.items(): SELF[k]=SELF.get(k,[])+m(v)
BEFORE={k:m('feels@now+') for k in 'want hate think say sleep fear love'.split()}; BEFORE['work']=m('goes@now+'); BEFORE['wear']=m('clothes@now+')
def clash(a,b): return a[0]==b[0] and a[1]!=b[1] and not ((a[1]=='+' and a[2]=='' and b[2]=='now') or (b[1]=='+' and b[2]=='' and a[2]=='now'))
def parse(t): return [[tuple(sorted(c.split('/'))) for c in s.split()] for s in t.split('.') if s.strip()]
def check(text):
    S=parse(text); out=[]
    known={}                                            # what is said of a thing, over sentences: same first column = same thing (the default)
    for s in S:
        time={x for c in s for x in c if x in('before','after','sometimes')}
        stop=[i for i,c in enumerate(s) if 'none' in c]
        for i,c in enumerate(s):
            marks=[(g,k) for g in c for k in SELF.get(g,[])]
            if i+1<len(s) and not stop: marks+=[(g,k) for g in s[i+1] for k in BEFORE.get(g,[])]
            for (g,a),(h,b) in combinations(marks,2):
                if clash(a,b): out.append(f'{"/".join(c)}: {g} x {h}')
            if not time and not stop:
                kind=[g for g in c if g in KINDS]
                key=kind[0] if kind else None
                if key:
                    for g,a in marks:
                        for h,b in known.get(key,[]):
                            if clash(a,b): out.append(f'{key}: {h} x {g}, if it is the same one at the same moment')
                    known.setdefault(key,[]).extend(marks)
    chains=[[c for c in s] for s in S]
    for a,b in combinations(chains,2):
        x=[c for c in a if c!=('none',)]; y=[c for c in b if c!=('none',)]
        if x==y and len(a)!=len(b): out.append('the same row with and without none')
        if ('all',) in a or ('all',) in b:              # all dogs animal / dog animal none
            for p,q in ((a,b),(b,a)):
                if ('all',) in p:
                    k=p.index(('all',)); 
                    if q[-1]==('none',) and p[-1]!=('none',) and q[:-1]==p[:k]+p[k+1:]: out.append('against all')
                    if q[-1]==('none',) and [c for c in p if c!=('all',)]==q[:-1]: out.append('all x none')
        for p,q in ((a,b),(b,a)):
            if len(p)==len(q)==3 and p[0]==q[2] and p[2]==q[0] and p[1]==q[1] and 'more' in p[1]: out.append('more, both ways')
    return list(dict.fromkeys(out))
KINDS=set('man woman king dog cat door box road snow bat whale fish stone knife horse car I'.split())
WRONG='''king/cat? |
cat alive... |'''
bad='''The cat is alive. The cat is dead. | cat/alive . cat/dead
The door is open. The door is closed. | door/open . door/closed
The box is empty. The box is full. | box/empty . box/full
He is my father. He is a woman. | man/father . man/woman
The king is dead. The king sleeps. | king/dead . king sleep
The dog is black. The dog is white. | dog/black . dog/white
It is raining. It is not raining. | rain . rain none
She is taller than him. He is taller than her. | woman high/more man . man high/more woman
All dogs are animals. My dog is not an animal. | dog all animal . dog animal none
Every bird can fly. This bird cannot fly. | bird all fly/could . bird fly/could none
The cat has a house. The cat does not have a house. | cat house . cat house none
I know everything. I know nothing. | I know all . I know none
Fast is slow. | fast/slow
The unmarried man is a husband. | man marriage none . man/husband marriage
The black snow is white. | snow/black/white
The safe road is dangerous. | road/safe/danger
The invisible man is visible. | man/invisible/visible
The horse is a cow. | horse/cow
The circle is a square. | round/corner
The dog is a tree. | dog/tree
The bird is a fish. | bird/fish
The bat is a bird. The whale is a fish. | bat/bird . whale/fish
The dead man works. | man/dead work
The dead man speaks. | man/dead say
The dead man thinks. | man/dead think
The king is dead. The king speaks. | king/dead . king say
The stone thinks. | stone think
The stone sleeps. | stone sleep
The man is asleep and awake. | man sleep/awake
The liquid is solid. | liquid/solid
The gas is solid. | gas/solid
The naked man wears a coat. | man/naked wear coat
The dead man wants bread. | man/dead want bread
The dead man hates you. | man/dead hate you
The stone wants water. | stone want water
The farmer is a tree. | farmer/tree
The nurse is a stone. | nurse/stone
The knife is alive. | knife/alive
The carrot is a fish. | carrot/fish
The book is a dog. | book/dog'''
fine='''door open, he closes it, door closed | door/open . man closed door/after . door/closed/after
king was alive, was dead | king/alive/before . king/dead/after
I was young. I am old. | I/young/before . I/old
Sometimes happy, sometimes sad | man/happy/sometimes . man/sad/sometimes
He is happy. She is sad. | man/happy . woman/sad
black and white dog | dog black with white
has a house, has no car | cat house . cat car none
loves cake, doesn't love you | I love bread . I love you none
Fast is not slow. | fast slow none
banana brown, horse slow, room full | bread/brown . horse/slow . box/full
woman small but strong, hero afraid | woman/small/strong . hero fear
bat mammal, dog animal | bat/animal . whale/animal . dog/animal
The dead man worked here. | man/dead work/before place/this
dead thief lies, computer dead, dead leaf falls | thief/dead ground . computer/dead . leaf/dead fall
machine works, river runs, robot walks | machine work . river movement . machine movement
stone falls, stone kills man | stone fall . stone kill man . chair leg none
ice melts, soup salty | ice/liquid/after . water/salt
black dog fast, beach fun | dog/black/fast . sand happy
stone needs water, dead plants need water | stone lack water . plant/dead lack water
bike old, want another | bike/old . I want bike/other
robot teacher, dog hero, farmer dead | machine/teacher . dog/hero . farmer/dead
song sad, coat wet | song sad . coat/water
soldier shoots, farmer whips horse, dead phone old | soldier gun . farmer hit horse . phone/dead/old'''
for name,t in (('should be found',bad),('should pass',fine)):
    n=k=0; print('\n'+name)
    for l in t.splitlines():
        e,x=l.split(' | '); r=check(x); n+=1; k+=bool(r)
        if bool(r)!=(name=='should be found') or '-v' in sys.argv: print('  ',e,'->',x,'=>',r or 'nothing found')
    print(f'{k} of {n} flagged')
