from base import *
import numpy as np, random, re
S=all_shapes(); N=len(S)
MIR=D4[4]; UD=D4[5]
def row(l): return tuple(sorted((l[0][1],l[1][1])))
ROWC={(1,0,0):"t",(0,0,1):"d",(1,1,0):"k",(0,1,1):"g",(0,1,0):"m",(1,0,1):"n",(1,1,1):"l"}
ROWV={(0,0,0):"u",(1,0,0):"e",(0,0,1):"o",(0,1,0):"a",(1,1,0):"ei",(0,1,1):"ou",(1,0,1):"i",(1,1,1):"ai"}
def pts(s): t={p for l in s for p in l}; return [tuple(int((x,y) in t) for x in range(3)) for y in range(3)]
def short(s): a,b,c=pts(s); return [ROWC[a],ROWV[b],ROWC[c]]
def u(s): return tuple(l for l in s if row(l)==(0,1))
def dn(s): return tuple(l for l in mv(s,UD) if row(l)==(0,1))
us=sorted({u(s) for s in S}|{dn(s) for s in S},key=lambda x:(len(x),x))
pairs=[(a,mv(a,MIR)) for a in us if a<mv(a,MIR)]; alone=[a for a in us if a==mv(a,MIR)]
CP=[("p","b"),("t","d"),("k","g"),("s","z"),("f","v"),("c","j"),("l","r"),("w","y")]; V=["a","e","i","o","u"]
code={}
for i,(a,b) in enumerate(pairs): code[a]=(CP[i%8][0],V[i//8]); code[b]=(CP[i%8][1],V[i//8])
for i,a in enumerate(alone): code[a]=("mn"[i//5],V[i%5])
print("between rows:",len(us),"pairs",len(pairs),"alone",len(alone))
hz=lambda s,r:(int(((0,r),(1,r)) in s),int(((1,r),(2,r)) in s))
CODA={(0,0):"",(1,0):"s",(0,1):"z",(1,1):"n"}
def full(s):
    a=code[u(s)];b=code[dn(s)]
    return short(s)+[a[0],a[1],CODA[hz(s,0)],b[0],b[1],CODA[hz(s,2)]]
sh=Counter("".join(short(s)) for s in S); print("short words",len(sh)); 
f=defaultdict(list)
for s in S: f["".join(full(s))].append(s)
print("full words without the middle row's lines",len(f),Counter(map(len,f.values())))
def full2(s):
    # the middle row's lines are said only if the rest leaves them open
    w=full(s); return w+([] if len(f["".join(w)])==1 else [{(0,0):"",(1,0):"e",(0,1):"o",(1,1):"a"}[hz(s,1)]])
print("full words",len({"".join(full2(s)) for s in S}))
