"""How many visible opposites (axes with a + and a - side) are needed to hold today's clashes? Greedy, so an upper bound on axes."""
import pickle, numpy as np, random, sys, time
ok,E,turned=pickle.load(open('clash.pkl','rb')); n=len(ok); ix={w:i for i,w in enumerate(ok)}
A=np.zeros((n,n),bool)
for a,b in E: A[ix[a],ix[b]]=A[ix[b],ix[a]]=True
deg=A.sum(1); print('words with no clash at all',(deg==0).sum(),'top',[(ok[i],int(deg[i])) for i in np.argsort(-deg)[:14]])
rng=np.random.default_rng(1)
def run(cost,K=40,starts=60):
    left=A.copy(); marks=np.zeros(n,int); fa=np.zeros((n,n),bool); out=[]
    for k in range(K):
        best=(0,)
        gain=left.astype(float)-cost*(~A)          # a pair newly caught, or a false alarm
        gain[A&~left]=0; np.fill_diagonal(gain,-cost-1)
        d=left.sum(1).astype(float)
        if d.sum()==0: break
        for s in range(starts):
            v=rng.choice(n,p=d/d.sum()); P=np.zeros(n,bool); P[v]=True; val=-1
            for _ in range(20):
                sN=gain[P].sum(0); N=(sN>0)&~P
                sP=gain[N].sum(0); P2=(sP>0)&~N
                new=sP[P2].sum()
                if new<=val+1e-9: break
                val=new; P=P2
            sN=gain[P].sum(0); N=(sN>0)&~P; val=gain[np.ix_(P,N)].sum()
            if val>best[0]: best=(val,P.copy(),N.copy())
        if best[0]<=0: break
        _,P,N=best; m=np.zeros((n,n),bool); m[np.ix_(P,N)]=True; m|=m.T
        left&=~m; fa|=m&~A; marks+=P; marks+=N
        out.append((k+1,1-left.sum()/A.sum(),fa.sum()/2,marks.mean(),marks.max(),P.sum(),N.sum(),[ok[i] for i in np.where(P)[0][:7]],[ok[i] for i in np.where(N)[0][:7]]))
    return out
for cost in (1e6,1.0):
    r=run(cost); print('\nno false alarms allowed' if cost>1 else '\na false alarm costs as much as a catch')
    for o in r:
        if o[0] in (1,2,3,4,5,6,8,9,10,12,16,20,30,40): print(f'axes {o[0]:2} caught {o[1]:.0%} false {int(o[2])} ({o[2]/(n*(n-1)/2):.2%}) marks/word {o[3]:.1f} max {o[4]}  sides {o[5]}/{o[6]}', o[7][:5],'|',o[8][:5])
