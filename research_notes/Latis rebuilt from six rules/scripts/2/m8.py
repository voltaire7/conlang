from m7 import *
import base, random
def ed(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1): q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
        p=q
    return p[-1]
ALL=S; C=[s for s in ALL if (1,1) in {p for l in s for p in l}]
g.broken=base._old; g.shapes.cache_clear()
import sounds; Z=sounds.Sounds()
def old(s):
    out=[]
    for syl in Z.glyph(frozenset(s)):
        c=2 if syl[:2]=="ch" else 1; out+= [syl[:c],syl[c:]]
    return out
new=lambda s:[x for x in full2(s) if x]
random.seed(3)
def corr(x,y):
    return float(np.corrcoef(x,y)[0,1])
pr=[random.sample(C,2) for _ in range(20000)]
ld=[len(set(a)^set(b)) for a,b in pr]
print("correlation of line difference with sound difference: layered",round(corr(ld,[ed(new(a),new(b)) for a,b in pr]),2),"two halves (now)",round(corr(ld,[ed(old(a),old(b)) for a,b in pr]),2),"short words",round(corr(ld,[ed(short(a),short(b)) for a,b in pr]),2))
T=set(C); one=[]
for s in random.sample(C,3000):
    for l in g.LINES:
        t=tuple(sorted(set(s)^{l}))
        if t in T: one.append((s,t))
print("one line apart",len(one),"mean sounds changed: layered",round(np.mean([ed(new(a),new(b)) for a,b in one]),2),"now",round(np.mean([ed(old(a),old(b)) for a,b in one]),2), "of lengths",round(np.mean([len(new(s)) for s in C]),2),round(np.mean([len(old(s)) for s in C]),2))
def minimal(f,X):
    w=defaultdict(set)
    ws=[tuple(f(s)) for s in X]
    for k,x in enumerate(ws):
        for i in range(len(x)): w[(i,x[:i]+x[i+1:],len(x))].add(k)
    n=[sum(len(w[(i,x[:i]+x[i+1:],len(x))])-1 for i in range(len(x))) for x in ws]
    return round(np.mean(n),2),round(np.mean([v==0 for v in n]),3)
print("words one sound apart (mean, share with none): layered",minimal(new,C),"now",minimal(old,C))
sl=lambda s:"".join(short(s)); print("sample short words:",[k for k,_ in Counter(map(sl,ALL)).most_common(12)], "syllables now",round(np.mean([len(Z.glyph(frozenset(s))) for s in C]),2),"layered", round(np.mean([3+(len(f["".join(full(s))])>1 and hz(s,1)!=(0,0)) for s in ALL]),3))
