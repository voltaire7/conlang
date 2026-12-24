from core import *
from collections import Counter
print('crossings',[(name(a),name(b)) for a,b in CROSS])
lay=dict(zip(MARKS,[l for p in [(x,turn(x)) for x in STR if x<turn(x)] for l in p]))
t=Turn(lay)
# exactly one reading: canonical form of (parts, arrows), as a labelled graph incl. unnamed parts
def canon(R):
    ms,ar=R
    # unnamed parts are told apart by their neighbours: refine names a few rounds
    nm=[tuple(sorted(m)) for m in ms]
    for _ in range(6): nm=[(nm[k],tuple(sorted(repr(nm[a]) for a,b in ar if b==k)),tuple(sorted(repr(nm[b]) for a,b in ar if a==k))) for k in range(len(ms))] if len(repr(nm))<200000 else nm
    return repr(sorted(map(repr,nm)))
import hashlib
def canon2(R):
    ms,ar=R; h=[repr(sorted(m)) for m in ms]
    for _ in range(9): h=[hashlib.md5(repr((h[k],sorted(h[a] for a,b in ar if b==k),sorted(h[b] for a,b in ar if a==k))).encode()).hexdigest() for k in range(len(ms))]
    return repr(sorted(h))
c=Counter(canon2(R) for R in t.R); print('readings',len(c),'max sharing',max(c.values()),'shapes that share',sum(v for v in c.values() if v>1))
# acyclic, one arrow at most between two parts
bad=0
for ms,ar in t.R:
    if len({tuple(sorted(a)) for a in ar})<len(ar) or any(a==b for a,b in ar) or len(ar)!=len(ms)-1: bad+=1
print('shapes whose parts and arrows are not a tree:',bad)
print('all parts unnamed:',sum(not any(ms) for ms,_ in t.R),'| no arrow at all:',sum(not ar for _,ar in t.R),'| with an unnamed part:',sum(any(not m for m in ms) for ms,_ in t.R))
print('straight opposites in one part (half-turn layout):',sum(any(OPP[x] in m for m in ms for x in m) for ms,_ in t.R))
print('number of arrows',sorted(Counter(len(ar) for _,ar in t.R).items()),'marks',sorted(Counter(sum(map(len,ms)) for ms,_ in t.R).items()))
print('arrows naming both ends',sum(sum(bool(ms[a]) and bool(ms[b]) for a,b in ar) for ms,ar in t.R)/sum(len(ar) for _,ar in t.R))
print('pairs readings',len({tuple(B[i,[IX[l] for l in STR]]) for i in range(len(SH))}))
