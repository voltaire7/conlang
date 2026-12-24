from base import *
import time
S=all_shapes(); N=len(S); print("shapes",N,"bits",round(math.log2(N),2))
orb={}
for s in S:
    orb[s]=min(mv(s,f) for f in D4)
ch={
"lines (whole glyph)":S,
"points touched":[tuple(d>0 for d in deg(s)) for s in S],
"ends (where)":[tuple(d==1 for d in deg(s)) for s in S],
"three-ways (where)":[tuple(d==3 for d in deg(s)) for s in S],
"ends+passes+three-ways (degree map)":[deg(s) for s in S],
"directions used (set of 4)":[tuple(x>0 for x in dirs(s)) for s in S],
"directions counted":[dirs(s) for s in S],
"outer lines drawn (closed sides)":[walls(s) for s in S],
"number of lines":[len(s) for s in S],
"number of ends":[deg(s).count(1) for s in S],
"sharp corners":[g.sharp(frozenset(s)) for s in S],
"tree type (topology)":[topo(s) for s in S],
"form (without turning)":[orb[s] for s in S],
"pose (which of 8)":[min(i for i,f in enumerate(D4) if mv(orb[s],f)==s) for s in S],
"right column points":[tuple(deg(s)[6:9][i]>0 for i in range(3)) for s in S],
}
hs={k:H(v) for k,v in ch.items()}
for k,v in ch.items(): print(f"{k:40s} values {len(set(v)):6d}  bits {hs[k]:.2f}")
print("symmetry"); 
print({n:sum(mv(s,f)==s for s in S) for n,f in zip(D4N,D4)}, "orbits",len(set(orb.values())))
print("lines",Counter(map(len,S)),"\npoints per P group: max",max(Counter(ch["points touched"]).values()), "median", sorted(Counter(ch["points touched"]).values())[len(set(ch["points touched"]))//2])
print("no centre",sum(deg(s)[4]==0 for s in S))
names=[k for k in ch if k!="lines (whole glyph)" and k!="right column points"]
print("\nshare of ROW channel's bits already known from COLUMN channel (%)")
print(" "*38+" ".join(f"{i:4d}" for i in range(len(names))))
for i,a in enumerate(names):
    print(f"{i:2d} {a[:35]:35s}"+" ".join(f"{100*(hs[a]+hs[b]-H(list(zip(ch[a],ch[b]))))/hs[a]:4.0f}" for b in names))
print("\nlayers")
P=ch["points touched"];D=ch["ends+passes+three-ways (degree map)"]
print("H(P)",hs["points touched"],"H(deg|P)",H(D)-H(P),"H(L|deg)",H(S)-H(D))
print("glyphs unique given deg map",sum(v==1 for v in Counter(D).values()), Counter(Counter(D).values()).most_common(6))
# path glyphs = one stroke
print("one stroke",sum(deg(s).count(1)==2 for s in S), "ends dist",Counter(deg(s).count(1) for s in S))
# legal P of 512
print("point sets legal",len(set(P)))
# facing sides
R=Counter(ch["right column points"]); L=Counter(tuple(deg(s)[i]>0 for i in range(3)) for s in S)
share=sum(a*b for x,a in R.items() for y,b in L.items() if any(p and q for p,q in zip(x,y)))/N/N
print("neighbours share a facing row",share, "right col bits",H(ch["right column points"]))
# inclusion: 
T=set(S); par=Counter(); vag=Counter()
for s in S:
    k=0
    for l in s:
        r=tuple(x for x in s if x!=l)
        if r in T: par[r]+=1; k+=1
    vag[k]+=1
print("legal one-line-shorter glyphs per glyph",sorted(vag.items()))
three=[s for s in S if len(s)==3]; print("3-line",len(three)); 
fs=[frozenset(s) for s in S]
print("glyphs containing each 3-line glyph: ",sorted(sum(frozenset(t)<=x for x in fs) for t in three))
mins=[s for s in S if not any(tuple(x for x in s if x!=l) in T for l in s)]
print("roots (nothing legal inside)",len(mins),Counter(map(len,mins)))
nr=Counter(sum(frozenset(t)<=x for t in mins) for x in fs); print("roots inside a glyph",sorted(nr.items()))
