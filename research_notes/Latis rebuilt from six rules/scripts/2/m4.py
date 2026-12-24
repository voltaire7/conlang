from base import *
import numpy as np, random
S=all_shapes(); N=len(S); random.seed(2)
P=[tuple(d>0 for d in deg(s)) for s in S]
for lo,hi in ((3,3),(3,4),(3,5),(6,8)):
    i=[k for k in range(N) if lo<=len(S[k])<=hi]; p=[P[k] for k in i]
    print(f"lines {lo}-{hi}: {len(i)} shapes, {len(set(p))} point sets, H(L)={math.log2(len(i)):.2f}, H(P)={H(p):.2f}, H(roles|P)={H([deg(S[k]) for k in i])-H(p):.2f}, share left to lines={math.log2(len(i))-H([deg(S[k]) for k in i]):.2f}, all nine points {sum(all(x) for x in p)/len(i):.2f}")
fs=[frozenset(s) for s in S]; bit={l:1<<i for i,l in enumerate(g.LINES)}
M=np.array([sum(bit[l] for l in s) for s in S],dtype=np.uint32)
pop=np.array([bin(i).count("1") for i in range(1<<10)],dtype=np.uint8)
def dist(i): x=M^M[i]; return pop[x&1023]+pop[x>>10]
c1=[];c2=[]
for i in random.sample(range(N),1500):
    d=dist(i); c1.append((d==1).sum()); c2.append((d==2).sum())
print("neighbours: one line added/removed",np.mean(c1)," two (one line moved, or two added)",np.mean(c2))
# greedy spaced sets
for D in (3,4,5,6):
    best=0
    for t in range(3):
        o=list(range(N)); random.shuffle(o)
        if t==0: o.sort(key=lambda k:len(S[k]))
        alive=np.ones(N,bool); n=0
        for i in o:
            if alive[i]: n+=1; alive&=dist(i)>=D
        best=max(best,n)
    print("greedy set with symmetric line difference >=",D,":",best)
# redundancy: fewest lines that still identify the glyph among all
