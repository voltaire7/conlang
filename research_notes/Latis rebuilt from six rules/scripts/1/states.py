from procs import *
from statistics import median
S=shapes(); st=defaultdict(set); roles=defaultdict(set)
for s in S:
    for p,q in nb(s).items():
        st[p].add(frozenset(q)); roles[p].add((sum(a[0]<p[0] for a in q),sum(a[0]==p[0] for a in q),sum(a[0]>p[0] for a in q)))
for p in sorted(st): print(name(p),"neighbourhoods",len(st[p]),"roles",len(roles[p]))
# how many ways to be more exact: legal shapes that contain a legal shape
three=[s for s in S if len(s)==3]; c=[sum(s<t for t in S) for s in three]; print("3-line shapes",len(three),"more exact versions: median",median(c),min(c),max(c))
print("shapes nothing can be added to", sum(not any(s<t for t in S if len(t)==len(s)+1) for s in S))
minimal=[s for s in S if not any(s-{l} in set(S) for l in s)] if 0 else None
I=set(S); print("shapes no line can be taken from", sum(not any(s-{l} in I for l in s) for s in S))
print("shapes with a diagonal", sum(any(a[0]!=b[0] and a[1]!=b[1] for a,b in s) for s in S), "with no upright", sum(all(a[0]!=b[0] for a,b in s) for s in S))
