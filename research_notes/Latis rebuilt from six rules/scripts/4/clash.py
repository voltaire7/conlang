"""Today's clash graph over all signs; how much of it can a small set of visible axes hold?"""
import sys, time, pickle, random
sys.path.insert(0,'/home/user/conlang/tools')
sys.dont_write_bytecode=True
import dictionary, contradictions, glyphs
from itertools import combinations
L=dictionary.Dictionary(); O=contradictions.Opposites(L); S=O.signs
skip={"Grammar","Links","Numbers"}
W=[w for w in S.shape if S.kind[w] not in skip]
ok=[]
for w in W:
    try: O.says(w); ok.append(w)
    except Exception as e: pass
print(len(W),'signs, usable',len(ok))
t=time.time(); E={}
for a,b in combinations(ok,2):
    try: r=O.clash(a,b) or O.other_number(O.says(a)[0],O.says(b)[0])
    except Exception: r=None
    if r: E[a,b]=r
turned={frozenset((a,b)) for a,b in S.turned.items() if a in ok and b in ok}
n=len(ok); print('pairs',n*(n-1)//2,'clash today',len(E),f'{len(E)/(n*(n-1)/2):.1%}', 'half-turn pairs',len(turned),'of them clashing by atoms',sum(tuple(sorted(p,key=ok.index)) in E for p in turned), time.time()-t)
pickle.dump((ok,list(E),[tuple(x) for x in turned]),open('clash.pkl','wb'))
