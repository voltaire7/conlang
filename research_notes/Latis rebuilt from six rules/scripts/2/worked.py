from m7 import *
import base
pt=lambda w:({"b":0,"n":1,"a":2}[w[0]],{"o":0,"e":1,"i":2}[w[1]])
W="""enter = bo-ne ne-ni ni-ai
leave = turned lr enter
passage = bo-be be-ni ni-ae ae-ao
excursion = turned ud passage
merge = bo-ne bi-ne ne-ae
split = turned lr merge
soak = bo-ne ne-ao ne-ai
drain = turned lr soak
spread = turned ud soak
withdraw = turned lr spread
bounce = bo-ne ao-ne ne-ni
held = turned ud bounce
hole = bo-no no-ao no-ne ne-ni
vent = turned ud hole
doorway = bo-no no-ao no-ne ne-ni bi-ni ni-ai
bottleneck = bo-be be-bi be-ne ne-ae ao-ae ae-ai
wave = be-no no-ne ne-ni ni-ae
attach = bo-no no-ne ne-ae ne-ni
detach = turned lr attach
seep = bo-ne ne-ni ni-ai ne-ae"""
G={}
for l in W.splitlines():
    n,c=l.split(" = ")
    if c.startswith("turned"): _,h,o=c.split(); s=mv(G[o],MIR if h=="lr" else UD)
    else: s=tuple(sorted(tuple(sorted((pt(a),pt(b)))) for a,b in (p.split("-") for p in c.split())))
    b=[x for x in base._old(frozenset(s)) if "centre" not in x]; assert not b,(n,b)
    G[n]=s
WH=["outside","at the edge","inside"];TI=["before","now","after"]
def gloss(s):
    out=[]
    d={p:k for p,k in zip(g.POINTS,deg(s))}
    for a,b in sorted(s):
        if a[1]==b[1]: out.append((a[0]+.5,f"stays {WH[a[1]]} {TI[a[0]]}→{TI[b[0]]}"))
        elif a[0]==b[0]: out.append((a[0],f"{TI[a[0]]}, {WH[a[1]]} touches {WH[b[1]]}"))
        else: out.append((a[0]+.5,f"goes {WH[a[1]]}→{WH[b[1]]} {TI[a[0]]}→{TI[b[0]]}"))
    return "; ".join(x for _,x in sorted(out))
nm=lambda p:"bna"[p[0]]+"oei"[p[1]]
if __name__=="__main__":
    cnt=Counter(tuple(d>0 for d in deg(s)) for s in S)
    for n,s in G.items():
        d=dict(zip(g.POINTS,deg(s)))
        tune=" ".join("".join("HML"[y] for y in range(3) if d[(x,y)]) for x in range(3))
        print(f"{n} | {' '.join(nm(a)+'-'+nm(b) for a,b in s)} | ends {' '.join(nm(p) for p in d if d[p]==1)} | forks {' '.join(nm(p) for p in d if d[p]==3)} | {''.join(short(s))} (family of {cnt[tuple(d[p]>0 for p in d)]}) | {''.join(full2(s))} | tune {tune} | {gloss(s)}")
    names=list(G); 
    c=[(len(set(G[a])^set(G[b])),a,b) for a,b in combinations(names,2)]; print(min(c), len(set(G.values())), sorted(c)[:6])
    for n,s in G.items(): print(n,{h:next((m for m in G if G[m]==mv(s,F)),"free") for h,F in (("lr",MIR),("ud",UD),("half",D4[2]))}, "contains",[m for m in G if m!=n and set(G[m])<set(s)])
    import base as b
    print("free of P: words in the family of enter:")
    f=[s for s in S if short(s)==short(G["enter"])]; 
    for s in f: print("  ",' '.join(nm(a)+'-'+nm(b) for a,b in s),"".join(full2(s)),"|",gloss(s))
