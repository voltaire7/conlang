"""If the lines that today's signs show were taken at face value, which signs would exclude each other?
Compared with today's clashes (atoms), and with 7,000 phrases, whose signs surely can go together."""
import sys, pickle; sys.dont_write_bytecode=True
sys.path.insert(0,'/home/user/conlang/tools')
import glyphs
from itertools import combinations
S=glyphs.Signs(); ok,E,turned=pickle.load(open('clash.pkl','rb')); E={frozenset(e) for e in E}
opp=glyphs.TURNED
def firsts(w): return {p[0] for p in glyphs.paths(S.shape[w])}
def ends(w): return {p[-1] for p in glyphs.paths(S.shape[w])}
def whole(w): return {">".join(p) for p in glyphs.paths(S.shape[w])}
def every(w):
    return {">".join(p[:k]) for p in glyphs.paths(S.shape[w]) for k in range(1,len(p)+1)}
def t(p): return ">".join(opp[x] for x in p.split(">"))
for name,f in (("first steps",firsts),("whole paths",whole),("paths and their beginnings",every)):
    v={w:f(w) for w in S.shape}
    clash=lambda a,b:any(t(p) in v[b] for p in v[a])
    selfc=sum(any(t(p) in v[w] for p in v[w]) for w in ok)
    pairs=[frozenset(c) for c in combinations(ok,2)]
    hit={p for p in pairs if clash(*p)}
    ph=[c for r in S.phrase.values() for c in zip(r,r[1:]) if set(c)<=set(ok)]
    print(f'{name}: signs that exclude themselves {selfc/len(ok):.0%}; pairs that exclude each other {len(hit)/len(pairs):.0%}; of today\'s clashes {len(hit&E)/len(E):.0%}; of neighbours in phrases {sum(clash(*c) for c in ph)/len(ph):.0%}')
ph=[c for r in S.phrase.values() for c in zip(r,r[1:]) if set(c)<=set(ok)]
print('neighbours in phrases that clash by the atoms', sum(frozenset(c) in E for c in ph)/len(ph), len(ph))
P=S.phrase; import collections
print('phrases',len(P),'lengths',collections.Counter(map(len,P.values())))
sets=collections.Counter(frozenset(p) for p in P.values()); print('phrases whose signs are the same set as another',sum(c for c in sets.values() if c>1))
last=collections.Counter(p[-1] for p in P.values()); print('heads',len(last),last.most_common(15))
