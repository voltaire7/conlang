import sys, math, pickle, os
sys.path.insert(0,"/home/user/conlang/tools")
sys.dont_write_bytecode=True
from collections import Counter, defaultdict
from itertools import combinations, product
import glyphs as g
HERE=os.path.dirname(os.path.abspath(__file__))
_old=g.broken
def all_shapes():
    f=HERE+"/shapes.pkl"
    if os.path.exists(f): return pickle.load(open(f,"rb"))
    g.broken=lambda s:[x for x in _old(s) if "centre" not in x]
    s=sorted((tuple(sorted(x)) for x in g.shapes()))
    pickle.dump(s,open(f,"wb")); return s
def H(xs):
    c=Counter(xs); n=sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())
def deg(s):
    d=Counter(p for l in s for p in l); return tuple(d[p] for p in g.POINTS)
def mv(s,f): return tuple(sorted(tuple(sorted(map(f,l))) for l in s))
D4=[lambda p:p,lambda p:(2-p[1],p[0]),lambda p:(2-p[0],2-p[1]),lambda p:(p[1],2-p[0]),
    lambda p:(2-p[0],p[1]),lambda p:(p[0],2-p[1]),lambda p:(p[1],p[0]),lambda p:(2-p[1],2-p[0])]
D4N="same quarter half threequarter leftright updown diag antidiag".split()
def dirs(s):
    c=Counter()
    for a,b in s:
        x,y=b[0]-a[0],b[1]-a[1]; c["h" if y==0 else "v" if x==0 else "\\" if x==y else "/"]+=1
    return tuple(c[k] for k in "hv\\/")
def topo(s):
    # unlabelled tree: canonical form
    adj=defaultdict(list)
    for a,b in s: adj[a].append(b); adj[b].append(a)
    def code(v,p): return "("+"".join(sorted(code(w,v) for w in adj[v] if w!=p))+")"
    return min(code(v,None) for v in adj)
SIDES=[((0,0),(1,0)),((1,0),(2,0)),((2,0),(2,1)),((2,1),(2,2)),((1,2),(2,2)),((0,2),(1,2)),((0,1),(0,2)),((0,0),(0,1))]
def walls(s):
    t=set(s); return tuple(l in t for l in SIDES)
