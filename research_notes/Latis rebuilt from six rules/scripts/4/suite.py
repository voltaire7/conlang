"""The contradictions that today's tests expect: which rest on two words, and do a few visible axes hold those?
Axes are built from today's clashes among the 851 signs + the test words, with no false alarms allowed."""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'/home/user/conlang/tools')
import numpy as np, dictionary, contradictions, pickle
from itertools import combinations
import tests
exp=[t for t,a in tests.SAID if a]; print('expected contradictions',len(exp),'expected fine',len(tests.SAID)-len(exp))
pairs="alive-dead open-close empty-full father-woman dead-sleep black-white everything-nothing fast-slow unmarried-husband safe-dangerous invisible-visible horse-cow circle-square dog-tree bird-fish bat-bird whale-fish dead-work dead-say dead-think stone-think stone-sleep asleep-awake liquid-solid gas-solid naked-wear dead-want dead-hate stone-want farmer-tree nurse-stone knife-alive carrot-fish book-dog".split()
pairs=[tuple(p.split('-')) for p in pairs]
L=dictionary.Dictionary(); O=contradictions.Opposites(L); L.opposites=O
ok,E,_=pickle.load(open('clash.pkl','rb'))
extra=[w for p in pairs for w in p if w not in ok]; words=list(dict.fromkeys(ok+extra)); n=len(words); ix={w:i for i,w in enumerate(words)}
def why(a,b):
    try: return bool(O.clash(a,b) or O.other_number(O.says(a)[0],O.says(b)[0]) or O.turned(a,b))
    except Exception as e: return False
A=np.zeros((n,n),bool)
for a,b in combinations(words,2):
    if why(a,b): A[ix[a],ix[b]]=A[ix[b],ix[a]]=True
held=[p for p in pairs if A[ix[p[0]],ix[p[1]]]]; print('word pairs in the tests',len(pairs),'held by why()',len(held),'not:',[p for p in pairs if p not in held])
rng=np.random.default_rng(3)
def cover(weight,K,label):
    left=A.copy(); got={}; marks=np.zeros(n,int)
    for k in range(K):
        gain=np.where(left,weight,0.0)-1e6*(~A); d=(left*weight).sum(1); best=(0,)
        if d.sum()==0: break
        for s in range(150):
            v=rng.choice(n,p=d/d.sum()); P=np.zeros(n,bool); P[v]=True; val=-1
            for _ in range(20):
                N=(gain[P].sum(0)>0)&~P; sP=gain[N].sum(0); P2=(sP>0)&~N; new=sP[P2].sum()
                if new<=val+1e-9: break
                val=new; P=P2
            N=(gain[P].sum(0)>0)&~P; val=gain[np.ix_(P,N)].sum()
            if val>best[0]: best=(val,P.copy(),N.copy())
        if best[0]<=0: break
        _,P,N=best; m=np.zeros((n,n),bool); m[np.ix_(P,N)]=True; m|=m.T; left&=~m; marks+=P; marks+=N
        new=[p for p in held if m[ix[p[0]],ix[p[1]]] and p not in got]
        for p in new: got[p]=k+1
        tot=(A*weight).sum()
        print(f'{label} axis {k+1}: graph {1-(left*weight).sum()/tot:.0%}, test pairs {len(got)}/{len(held)}, marks/word {marks.mean():.1f} max {marks.max()} |',[words[i] for i in np.where(P)[0][:5]],'x',[words[i] for i in np.where(N)[0][:5]])
    print('  still missing',[p for p in held if p not in got])
cover(np.ones((n,n)),12,'by pairs')
# every word counts the same, however many it clashes with
deg=np.maximum(A.sum(1),1); cover(1/np.sqrt(np.outer(deg,deg)),12,'by words')
