from base import *
import numpy as np, random
S=all_shapes(); N=len(S); rng=np.random.default_rng(1)
# every row and column touched?
print("all rows and columns touched:",all(all(any(deg(s)[3*c+r] for r in range(3)) for c in range(3)) and all(any(deg(s)[3*c+r] for c in range(3)) for r in range(3)) for s in S))
print("strokes needed",Counter(max(1,sum(d%2 for d in deg(s))//2) for s in S))
# half-turn / mirror partners distances in lines
T={s:i for i,s in enumerate(S)}
for n,f in zip(D4N[1:],D4[1:]): 
    d=[len(set(s)-set(mv(s,f))) for s in S]; print(n,"mean lines changed",round(np.mean(d),2),"share with <2:",round(np.mean([x<2 for x in d]),3))
# ideal observer
G=24; m=3; step=(G-2*m-1)/2
yy,xx=np.mgrid[0:G,0:G]
def seg(a,b):
    ax,ay,bx,by=[m+step*v for v in (*a,*b)]
    t=np.clip(((xx-ax)*(bx-ax)+(yy-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1)
    d=np.hypot(xx-ax-t*(bx-ax),yy-ay-t*(by-ay)); return np.clip(1.5-d,0,1)
SEG={l:seg(*l) for l in g.LINES}
def blur(im,s):
    if s==0: return im
    k=np.exp(-np.arange(-12,13)**2/(2*s*s)); k/=k.sum()
    im=np.apply_along_axis(lambda v:np.convolve(v,k,"same"),1,im); return np.apply_along_axis(lambda v:np.convolve(v,k,"same"),2,im)
base=np.stack([np.maximum.reduce([SEG[l] for l in s]) for s in S])
orb=[min(mv(s,f) for f in D4) for s in S]
def ids(v): u={x:i for i,x in enumerate(dict.fromkeys(v))}; return np.array([u[x] for x in v]),len(u)
ch={"glyph":S,"points":[tuple(d>0 for d in deg(s)) for s in S],"ends":[tuple(d==1 for d in deg(s)) for s in S],"three-ways":[tuple(d==3 for d in deg(s)) for s in S],
"degree map":[deg(s) for s in S],"form":orb,"pose":[min(i for i,f in enumerate(D4) if mv(o,f)==s) for s,o in zip(S,orb)],"n lines":[len(s) for s in S],"walls":[walls(s) for s in S],"dir counts":[dirs(s) for s in S],"topology":[topo(s) for s in S]}
print("\nideal observer: share right (channel) by blur; chance = commonest class")
print("chance", {k:round(max(Counter(v).values())/N,3) for k,v in ch.items()})
for sig,noise in ((0,2.0),(0,3.0),(2,.8),(2,1.2),(4,.25),(4,.4),(4,.7)):
    A=blur(base,sig).reshape(N,-1).astype(np.float32); q=(A*A).sum(1)
    idx=rng.choice(N,600,replace=False)
    X=A[idx]+rng.normal(0,noise,(600,A.shape[1])).astype(np.float32)
    ll=(X@A.T-q/2)/noise**2; ll-=ll.max(1,keepdims=True); p=np.exp(ll); p/=p.sum(1,keepdims=True)
    out={}
    for k,v in ch.items():
        c,n=ids(v); M=np.zeros((600,n)); 
        for j in range(n): M[:,j]=p[:,c==j].sum(1) if n<9000 else 0
        if n>=9000: M=p; 
        out[k]=round(float(np.mean(M.argmax(1)==c[idx])),2)
    print(f"blur {sig} noise {noise}",out)
