"""Could lines that touch across the shared border carry the grammar? For any two signs side by side."""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'/home/user/conlang/tools')
import glyphs, random
S=glyphs.Signs(); W=list(S.shape)
side={w:({p[1] for l in S.shape[w] for p in l if p[0]==0},{p[1] for l in S.shape[w] for p in l if p[0]==2},{p[0] for l in S.shape[w] for p in l if p[1]==0},{p[0] for l in S.shape[w] for p in l if p[1]==2}) for w in W}
n=len(W); print('signs',n)
print('beside: share of ordered pairs that touch', sum(bool(side[a][1]&side[b][0]) for a in W for b in W)/n/n)
print('below: share that touch', sum(bool(side[a][3]&side[b][2]) for a in W for b in W)/n/n)
sh=[frozenset(s) for s in glyphs.shapes()]; random.seed(1); s=random.sample(sh,1500)
R=[{p[1] for l in x for p in l if p[0]==2} for x in s]; Lf=[{p[1] for l in x for p in l if p[0]==0} for x in s]
print('all shapes (sample):', sum(bool(a&b) for a in R for b in Lf)/len(s)**2)
