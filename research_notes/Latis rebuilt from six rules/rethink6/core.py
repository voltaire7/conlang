"""The five systems: table for people, reading of a shape, parsing of a description, best legal shape."""
import sys, json, re, itertools
import numpy as np
sys.dont_write_bytecode=True; sys.path.append('/home/user/conlang/tools')
import glyphs as G
_b=G.broken; G.broken=lambda s:[x for x in _b(s) if 'centre' not in x]
LINES=G.LINES; SH=sorted(G.shapes(),key=lambda s:(len(s),sorted(LINES.index(l) for l in s))); 
assert len(SH)==12098
IX={l:i for i,l in enumerate(LINES)}; B=np.zeros((len(SH),20),bool)
for i,s in enumerate(SH):
    for l in s: B[i,IX[l]]=1
NL=B.sum(1)
num=lambda p:p[1]*3+p[0]+1; pt=lambda n:((n-1)%3,(n-1)//3)
name=lambda l:'%d-%d'%tuple(sorted((num(l[0]),num(l[1]))))
line=lambda a,b:tuple(sorted((pt(a),pt(b))))
turn=lambda l:tuple(sorted((2-x,2-y) for x,y in l))
STR=[l for l in LINES if l[0][0]==l[1][0] or l[0][1]==l[1][1]]; DIA=[l for l in LINES if l not in STR]
W=[5,4,3,2,2]; ALSO=.5; NEUTRAL=-1.; FALSE=-4.
POS={'1-2':'top side, left half','2-3':'top side, right half','7-8':'bottom side, left half','8-9':'bottom side, right half','1-4':'left side, upper half','4-7':'left side, lower half','3-6':'right side, upper half','6-9':'right side, lower half','4-5':'centre to the left','5-6':'centre to the right','2-5':'centre upwards','5-8':'centre downwards'}
PAIRS=[('in','out'),('go','stay'),('order','mess'),('full','empty'),('strong','weak'),('mark','thing')]
MARKS=[m for p in PAIRS for m in p]; OPP={**dict(PAIRS),**{b:a for a,b in PAIRS}}
GL={'in':'holds something, or is inside','out':'is around, or goes outward','go':'changes or moves','stay':'holds still, keeps as it is','order':'has a pattern','mess':'has no pattern, is scattered','full':'there is stuff, nothing is missing','empty':'a gap, something is missing','strong':'much force or heat','weak':'little force or heat','mark':'stands for something else, carries its pattern','thing':'is only itself, matter'}
# facts: note 03's list. Its weak ones are replaced BEFORE the test: dark/bright, fast/slow, number
FPAIRS=[('long','short'),('large','small'),('matter','no matter'),('joins','separates')]
FREE=['shaped','alive','complex','coloured','fixed','sounds','moves','caused','amount','timed','path','heat']
FACTS=[f for p in FPAIRS for f in p]+FREE
FG={'long':'lasts long','short':'is over soon','large':'is large, or much','small':'is small, or little','matter':'is made of matter','no matter':"isn't matter: a relation, rule or idea",'joins':'brings or holds things together','separates':'takes or keeps things apart','shaped':'has a set shape','alive':'is alive, or moves like it','complex':'has many parts','coloured':'has a set colour or look','fixed':'has a fixed place','sounds':'makes a sound','moves':'moves or changes','caused':'results from something else','amount':'is about number or degree','timed':'has its own time or turn','path':'goes from one place or state to another','heat':'is about heat or energy'}
# ---------- features of shapes ----------
CROSS=[(l,m) for l,m in itertools.combinations(DIA,2) if l[0][0]+l[1][0]==m[0][0]+m[1][0] and l[0][1]+l[1][1]==m[0][1]+m[1][1]]
def groups(s):
    """straight pieces of a shape and the slanted lines between them: [set of lines], [(left group, right group)]"""
    g={}
    for l in s:
        for p in l: g[p]=p
    def f(p):
        while g[p]!=p: p=g[p]
        return p
    for l in s:
        if l in STR: g[f(l[0])]=f(l[1])
    roots=[]; 
    for p in sorted(g):
        if f(p) not in roots: roots.append(f(p))
    parts=[sorted(l for l in s if l in STR and f(l[0])==r) for r in roots]
    ar=[(roots.index(f(l[0])),roots.index(f(l[1])),l) for l in sorted(s) if l in DIA]   # l[0] has the smaller column
    return parts,ar
GR=[groups(s) for s in SH]
class Sys:
    def score(self,desc): raise NotImplementedError
    def best(self,desc):
        sc,info=self.score(desc); i=int(np.argmax(sc-1e-6*NL)); return i,float(sc[i])
class LineSys(Sys):
    """each line is one statement (path, pairs, facts). free = lines that mean nothing"""
    free=(); 
    def rows(self,st): "lines (list of ids) of a statement, or None"
    def score(self,d):
        n=len(SH); sc=np.zeros(n); asked=np.zeros(20,bool); asked[[IX[l] for l in self.free]]=1; bad=np.zeros(20,bool)
        for k,part in(('main',d['main'][:5]),('also',d['also'][:5])):
            for i,st in enumerate(part):
                r=self.rows(st)
                if not r: continue
                sc+=(W[i] if k=='main' else ALSO)*B[:,r].mean(1); asked[r]=1
        for st in d['not']:
            r=self.rows(st)
            if r: r=[x for x in r if not asked[x]]; bad[r]=1
        sc+=NEUTRAL*(B[:,~asked&~bad]).sum(1)+FALSE*B[:,bad].sum(1)+FALSE*self.contra
        return sc,(asked,)
    contra=np.zeros(len(SH))
    def faithful(self,d,i):
        """all main statements there?  no line that says something unasked?"""
        rs=[self.rows(x) for x in d['main'][:5]]; asked=set(IX[l] for l in self.free)
        for x in d['main'][:5]+d['also'][:5]: asked|=set(self.rows(x) or [])
        return all(r and B[i,r].all() for r in rs), all(j in asked for j in np.flatnonzero(B[i]))
# --- 2 path
T=['before','now','after']; P=['outside','edge','inside']
class Path(LineSys):
    key='path'
    table="""The nine points of the glyph are three times and three places.
- Columns, left to right: before, now, after.
- Rows, top to bottom: outside, edge, inside.
Inside is the idea itself and what it holds. Outside is everything else. The edge is where the two meet.

A line carries what is at one of its points to the other:
- A level line: it stays in that place while time passes.
- A slanted line: it moves. Downwards it comes in, upwards it goes out.
- An upright line: at that one moment the two places are joined, and what is in one is also in the other.

Read from left to right, since time runs that way. Where lines come together, things meet. Where a line forks, something splits. A line that starts on the left tells how it begins, and a line that ends on the right tells how it ends.

All lines are true together. What has no line is left open."""
    syntax='A statement is one line between two neighbouring points, or a longer path through three or four points: "before outside > now edge", "now edge > now inside", "before inside > now inside > after inside". Neighbouring means at most one step in time and one step in place.'
    def rows(self,st):
        ps=[]
        for x in st.split('>'):
            w=x.split(); t=[T.index(a) for a in w if a in T]; p=[P.index(a) for a in w if a in P]
            if len(t)!=1 or len(p)!=1: return None
            ps.append((t[0],p[0]))
        r=[]
        for a,b in zip(ps,ps[1:]):
            l=tuple(sorted((a,b)))
            if l not in IX: return None
            r.append(IX[l])
        return r or None
    def read(self,i):
        s=SH[i]; out=[]; done=set(); q=lambda p:P[p[1]]
        for y in range(3):
            if {((0,y),(1,y)),((1,y),(2,y))}<=s: out.append((0,f'stays {P[y]} from before to after')); done|={((0,y),(1,y)),((1,y),(2,y))}
        for x in range(3):
            if {((x,0),(x,1)),((x,1),(x,2))}<=s: out.append((x,f'{T[x]}, outside, edge and inside are joined')); done|={((x,0),(x,1)),((x,1),(x,2))}
        for a,b in s-done:
            if a[1]==b[1]: out.append((a[0],f'stays {q(a)} from {T[a[0]]} to {T[b[0]]}'))
            elif a[0]==b[0]: out.append((a[0],f'{T[a[0]]}, {q(a)} and {q(b)} are joined'))
            else: out.append((a[0],f'moves from {q(a)} {T[a[0]]} to {q(b)} {T[b[0]]}'))
        return '; '.join(t for _,t in sorted(out))
    def where(self): return ''
# --- 3 pairs
class Pairs(LineSys):
    key='pairs'; free=DIA
    def __init__(self,layout): self.at=layout; self.of={l:m for m,l in layout.items()}; self.contra=sum((B[:,IX[layout[a]]]&B[:,IX[layout[b]]]).astype(float) for a,b in PAIRS)
    table="""There are twelve basic meanings, in six pairs of opposites:
"""+'\n'.join(f'- {a}: {GL[a]} | {b}: {GL[b]}' for a,b in PAIRS)+"""

Each of the twelve upright and level lines of the glyph is one of these meanings. If the line is there, the meaning is true of the idea.

Slanted lines mean nothing. They only join the others up.

Read all upright and level lines, in any order. They are all true together, of one and the same thing. What has no line is left open: it isn't denied, only not said. Several meanings narrow each other: something that is both strong and empty is a strong gap, a pull.

Turning a single line by half a turn around the centre gives its opposite."""
    syntax='A statement is one of the twelve meanings: "in", "go", "mark". Take at most one of each pair under main and also.'
    def rows(self,st): return [IX[self.at[st]]] if st in self.at else None
    def read(self,i): return ', '.join(m for m in MARKS if B[i,IX[self.at[m]]]) or 'nothing said'
    def where(self): return 'Where they are (points are numbered 1 2 3 / 4 5 6 / 7 8 9, top row first): '+'; '.join(f'{m} = {name(self.at[m])} ({POS[name(self.at[m])]})' for m in MARKS)+'.'
# --- 5 facts
class Facts(LineSys):
    key='facts'
    def __init__(self,layout): self.at=layout
    table="""Each of the twenty possible lines of the glyph is one plain fact. If the line is there, the fact is true of the idea.

Four pairs are opposites, and their lines would cross, so a glyph never has both:
"""+'\n'.join(f'- {a}: {FG[a]} | {b}: {FG[b]}' for a,b in FPAIRS)+"""

The other twelve stand alone:
"""+'\n'.join(f'- {a}: {FG[a]}' for a in FREE)+"""

Read all lines, in any order, and add them up. They are all true together, of one and the same thing. What has no line is left open: it isn't denied, only not said."""
    syntax='A statement is the name of one of the twenty facts: "long", "no matter", "caused".'
    def rows(self,st): return [IX[self.at[st]]] if st in self.at else None
    def read(self,i): return ', '.join(m for m in FACTS if B[i,IX[self.at[m]]])
    def where(self): return 'Where they are (points are numbered 1 2 3 / 4 5 6 / 7 8 9, top row first): '+'; '.join(f'{m} = {name(self.at[m])}' for m in FACTS)+'.'
# --- 1 compass
D={'around':'O','inside':'I','before':'B','after':'A','more':'M','less':'L','could be':'C','really is':'R'}
CODE=[{tuple(p[:k]) for p in G.paths(s) for k in range(1,len(p)+1)} if (1,1) in {q for l in s for q in l} else None for s in SH]
class Compass(Sys):
    key='compass'
    table="""The centre of the glyph is the thing itself. Every line is one step, and only the direction of the step counts:
- up: around it | down: inside it
- left: before it | right: after it
- up right: more | down left: less
- down right: could be | up left: really is

Start at the centre and follow the lines outwards. Steps add up along a path, and each step is seen from where the last one ended. So left and then up, "before, around", is what was around it before. Down and then up left, "inside, really is", is what is really inside it.

Where a path forks, both branches go on from the fork. A path that ends says no more.

All branches are true together, of one and the same thing. What has no line is left open: it isn't denied, only not said.

Half a turn of the whole glyph turns every step around, and so makes the opposite."""
    syntax='''A statement is a path of one to four steps from the centre: "around", "before > around", "inside > really is". The steps have to stay on the grid of 3 by 3 points, so only these steps are possible next:
after around: before, after, less, could be
after inside: before, after, more, really is
after before: around, inside, more, could be
after after: around, inside, less, really is
after more: before, inside
after less: after, around
after could be: before, around
after really is: after, inside
Paths may share their first steps.'''
    def path(self,st):
        try: c=tuple(D[x.strip()] for x in st.split('>'))
        except KeyError: return None
        at=(1,1); seen={at}
        for k in c:
            at=(at[0]+G.STEPS[k][0],at[1]+G.STEPS[k][1])
            if at not in G.POINTS or at in seen: return None
            seen.add(at)
        return c
    def score(self,d):
        pre=lambda c:[c[:k] for k in range(1,len(c)+1)]
        main=[self.path(x) for x in d['main'][:5]]; also=[self.path(x) for x in d['also'][:5]]; asked={q for c in main+also if c for q in pre(c)}
        no={c for c in map(self.path,d['not']) if c}-asked
        sc=np.full(len(SH),-1e9)
        for i,c in enumerate(CODE):
            if c is None: continue
            t=0
            for w,m in list(zip(W,main))+[(ALSO,m) for m in also]:
                if m: t+=w*sum(q in c for q in pre(m))/len(m)
            t+=sum(0 if q in asked else FALSE if q in no else NEUTRAL for q in c); sc[i]=t
        return sc,None
    def faithful(self,d,i):
        pre=lambda c:{c[:k] for k in range(1,len(c)+1)}
        main=[self.path(x) for x in d['main'][:5]]; also=[self.path(x) for x in d['also'][:5]]; c=CODE[i]
        return all(m and pre(m)<=c for m in main), c<=set().union(*[pre(m) for m in main+also if m])
    def rows(self,st): return self.path(st)
    def read(self,i): return G.caption(SH[i])
    def where(self): return ''
# --- 4 turning pairs
class Turn(Sys):
    key='turn'
    def __init__(self,layout):
        self.at=layout; of={l:m for m,l in layout.items()}
        self.R=[]
        for parts,ar in GR:
            ms=[frozenset(of[l] for l in p) for p in parts]; self.R.append((ms,[(a,b) for a,b,_ in ar]))
    table="""There are twelve basic meanings, in six pairs of opposites:
"""+'\n'.join(f'- {a}: {GL[a]} | {b}: {GL[b]}' for a,b in PAIRS)+"""

Each of the twelve upright and level lines of the glyph is one of these meanings. Those that touch each other are one part: they are true together.

A slanted line joins two parts, and goes from left to right: what is at its left end turns into, or leads to, what is at its right end. If nothing upright or level touches one end, that end is "something", which isn't named.

So a glyph is a few parts with arrows between them, such as [empty, in] → [full]. A part with two arrows out leads to both. All of it is about one idea. What has no line is left open."""
    syntax='A statement is one of the twelve meanings, such as "strong", or a turn from one part to another, such as "empty > full" or "in + empty > full + stay". A turn may have three parts. A statement with + and without > says that the meanings are in one part. Each meaning can be in a glyph only once, so it is in one part only. Opposites can\'t be in the same part, but they can be in two parts that turn into each other.'
    def parse(self,st):
        ps=[frozenset(x.strip() for x in p.split('+')) for p in st.split('>')]
        return ps if all(x in MARKS for p in ps for x in p) else None
    def val(self,ps,R):
        """share of the statement's marks and arrows that are in the reading"""
        ms,ar=R; allm=frozenset().union(*ms); n=sum(len(p) for p in ps); hit=sum(x in allm for p in ps for x in p)
        for p in ps:
            if len(p)>1 and len(ps)==1: n+=1; hit+=any(p<=m for m in ms)
        for a,b in zip(ps,ps[1:]): n+=1; hit+=max([len(a&ms[i])*len(b&ms[j])/len(a)/len(b) for i,j in ar] or [0])
        return hit/n
    def one(self,R,main,also,no,asked,turns):
        ms,ar=R; t=0
        for w,p in main+also: t+=w*self.val(p,R)
        for m in ms:
            for x in m: t+=0 if x in asked else FALSE if x in no else NEUTRAL
            t+=FALSE*sum(OPP[x] in m for x in m)/2
        for i,j in ar:
            if not any(a&ms[i] and b&ms[j] for a,b in turns): t+=NEUTRAL
        return t
    def prep(self,d):
        main=[(w,p) for w,p in zip(W,map(self.parse,d['main'][:5])) if p]; also=[(ALSO,p) for p in map(self.parse,d['also'][:5]) if p]
        asked={x for _,ps in main+also for p in ps for x in p}; turns=[(a,b) for _,ps in main+also for a,b in zip(ps,ps[1:])]
        no={next(iter(p[0])) for p in map(self.parse,d['not']) if p and len(p)==1 and len(p[0])==1}-asked
        return main,also,no,asked,turns
    def score(self,d):
        q=self.prep(d); return np.array([self.one(R,*q) for R in self.R]),None
    def faithful(self,d,i):
        main,also,no,asked,turns=self.prep(d); R=self.R[i]; ms,ar=R
        ok=len(main)==len(d['main'][:5]) and all(self.val(p,R)>.999 for _,p in main)
        return ok, all(x in asked for m in ms for x in m) and all(any(a&ms[a_] and b&ms[b_] for a,b in turns) for a_,b_ in ar)
    def rows(self,st): return self.parse(st)
    def read(self,i): 
        ms,ar=self.R[i]; f=lambda m:'['+(', '.join(x for x in MARKS if x in m) or 'something')+']'
        if not ar: return f(ms[0])
        # follow chains where possible, so nothing is said twice without need
        out=[]; left=list(ar)
        while left:
            st=next((a for a in left if not any(b[1]==a[0] for b in left)),left[0]); ch=[st[0],st[1]]; left.remove(st)
            while (n:=next((a for a in left if a[0]==ch[-1]),None)): ch.append(n[1]); left.remove(n)
            out.append(' → '.join(f(ms[k])+(f'#{k+1}' if self.tag(ms,ar,k) else '') for k in ch))
        return '; '.join(out)
    def tag(self,ms,ar,k):
        """a part that is named more than once, and could be mistaken for another one, gets a number"""
        return sum(k in a for a in ar)>1 and sum(m==ms[k] for m in ms)>1
    def where(self): return Pairs.where(self)
