"""Does writing more always say more? Checked over every world of 3 things (2 axes, each thing + or - on both; any links).
A sentence is a row of columns. A column is a set of values of ONE thing. A step to the right is a link.
Endings: plain (such a chain exists), none (no such chain), all (every thing that ends the first part goes on with the second)."""
import itertools, random
N=3; AX=2
vals=list(itertools.product((1,-1),repeat=AX)); arcs=list(itertools.product(range(N),repeat=2))
random.seed(4)
worlds=[]
for v in itertools.combinations_with_replacement(vals,N):
    for bits in range(2**9):
        worlds.append((v,frozenset(a for i,a in enumerate(arcs) if bits>>i&1)))
print(len(worlds),'worlds (all, up to renaming)')
def ends(w,cols,start=None):
    v,l=w; ok=lambda i,c: all(v[i][a]==s for a,s in c)
    now={i for i in range(N) if ok(i,cols[0]) and (start is None or i in start)}
    for c in cols[1:]: now={j for i in now for j in range(N) if (i,j) in l and ok(j,c)}
    return now
def true(w,s):
    kind,cols=s[0],s[1:]
    if kind=='plain': return bool(ends(w,cols[0]))
    if kind=='none': return not ends(w,cols[0])
    if kind=='all':                      # every end of the first part has the second part after it
        first=ends(w,cols[0]); v,l=w
        return all(any((i,j) in l for j in range(N) if ends(w,cols[1],{j})) for i in first)
def models(s): return frozenset(k for k,w in enumerate(worlds) if true(w,s))
def cell(): return (random.randrange(AX),random.choice((1,-1)))
def col(): return frozenset([cell()]) if random.random()<.7 else frozenset()
def grow(cols,how):
    cols=list(cols)
    if how=='cell under a column':
        i=random.randrange(len(cols)); free=[a for a in range(AX) if a not in dict(cols[i])]
        if not free: return None
        cols[i]=cols[i]|{(random.choice(free),random.choice((1,-1)))}
    elif how=='column at the right end': cols.append(col())
    elif how=='column at the left end': cols.insert(0,col())
    elif how=='column in the middle':
        if len(cols)<2: return None
        cols.insert(random.randrange(1,len(cols)),col())
    return tuple(cols)
from collections import Counter
R={}
for kind in ('plain','none','all, in the part before','all, in the part after'):
    for how in ('cell under a column','column at the right end','column at the left end','column in the middle'):
        n=stronger=weaker=0
        while n<250:
            a=tuple(col() for _ in range(random.randint(1,3))); b=tuple(col() for _ in range(random.randint(1,2)))
            part=b if kind.endswith('after') else a; g=grow(part,how)
            if g is None: continue
            k=kind.split(',')[0]
            s0=(k,a) if k!='all' else ('all',a,b); s1=(k,g) if k!='all' else (('all',g,b) if part is a else ('all',a,g))
            m0,m1=models(s0),models(s1); n+=1; stronger+=m1<=m0; weaker+=m0<=m1
        print(f'{kind:26} + {how:25} says at least as much: {stronger/n:4.0%}   at most as much: {weaker/n:4.0%}')
