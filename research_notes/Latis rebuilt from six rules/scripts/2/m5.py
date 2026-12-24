from base import *
S=all_shapes()
def row(l): return tuple(sorted((l[0][1],l[1][1])))
def cut(s): return {r:tuple(l for l in s if row(l)==r) for r in ((0,0),(1,1),(2,2),(0,1),(1,2))}
q=[cut(s) for s in S]
P=[tuple(d>0 for d in deg(s)) for s in S]
k=Counter((p,c[(0,1)],c[(1,2)]) for p,c in zip(P,q)); print("P+u+d classes",len(k),"max",max(k.values()),Counter(k.values()))
k=Counter((c[(0,1)],c[(1,2)]) for p,c in zip(P,q)); print("u+d classes",len(k),"max",max(k.values()),Counter(k.values()))
k=Counter((c[(0,1)],c[(1,2)],len(s),) for s,c in zip(S,q)); print("u+d+n",len(k),Counter(k.values()))
# columns too (time first): by gaps
def col(l): return tuple(sorted((l[0][0],l[1][0])))
q2=[{r:tuple(l for l in s if col(l)==r) for r in ((0,0),(1,1),(2,2),(0,1),(1,2))} for s in S]
for r in q2[0]: print(r,len({c[r] for c in q2}))
