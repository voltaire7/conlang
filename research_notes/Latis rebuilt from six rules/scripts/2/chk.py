from worked import *
D=[deg(s) for s in S]
def I(a,b): return H(a)+H(b)-H(list(zip(a,b)))
f=[tuple(d==3 for d in x) for x in D]; e=[x.count(1) for x in D]
print("ends count given forks",I(e,f)/H(e),"forks given ends count",I(e,f)/H(f))
h=mv(G["enter"],D4[2]); print("half turn of enter"," ".join(nm(a)+"-"+nm(b) for a,b in h))
print("doorway quarter = bottleneck",mv(G["doorway"],D4[1])==G["bottleneck"])
print("8 lines",sum(len(s)==8 for s in S),"9 points",sum(0 not in x for x in D), "mean lines",sum(map(len,S))/N)
for a in ("tagtabe","tagtamaz","tagtadaz"): print(a,[ " ".join(nm(p)+"-"+nm(q) for p,q in s) for s in S if "".join(full2(s))==a])
print(len({"".join(short(s)) for s in S}))
