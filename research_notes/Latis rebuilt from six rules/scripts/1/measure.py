from procs import *
from math import log2
from statistics import median, mean
import random
random.seed(1)
S = shapes(); I = set(S); print("shapes", len(S), "through the centre", sum((1,1) in deg(s) for s in S), "bits", round(log2(len(S)),2))
key = lambda m: frozenset(m[0].items())
def dist(a, b): u = sum((a | b).values()); return 1 - sum((a & b).values()) / u if u else 0
adds = [(s, s | {l}) for s in S for l in G.LINES if l not in s and s | {l} in I]
moves = {frozenset((s, t)) for s in S for l in s for k in G.LINES if k not in s for t in [s - {l} | {k}] if t in I}
moves = [tuple(m) for m in moves]; print("pairs: one line more", len(adds), " one line moved", len(moves))
rnd = [tuple(random.sample(S, 2)) for _ in range(20000)]
sym = {"mirror left-right": lambda p: (2-p[0], p[1]), "mirror up-down": lambda p: (p[0], 2-p[1]), "half turn": lambda p: (2-p[0], 2-p[1]), "quarter turn": lambda p: (2-p[1], p[0]), "diagonal mirror": lambda p: (p[1], p[0])}
turn = lambda g, s: frozenset(tuple(sorted(map(g, l))) for l in s)
print("closed under all:", all(turn(g, s) in I for g in sym.values() for s in S))
for n, g in sym.items(): print("  its own", n, sum(turn(g, s) == s for s in S))
print("own LR or UD mirror", sum(turn(sym["mirror left-right"], s) == s or turn(sym["mirror up-down"], s) == s for s in S))
for n, f in PROCS.items():
    M = {s: f(s) for s in S}; ok = {s: m for s, m in M.items() if m}
    c = Counter(key(m) for m in ok.values()); N = len(ok)
    H = log2(N) - sum(k * log2(k) for k in c.values()) / N
    sh = sum(k for k in c.values() if k > 1)
    w = [len(m[1].replace(",", "").split()) for m in ok.values()]
    d = lambda P: mean(dist(ok[a][0], ok[b][0]) for a, b in P if a in ok and b in ok)
    keep = [not (ok[a][0] - ok[b][0]) for a, b in adds if a in ok and b in ok]
    big = [dist(ok[a][0], ok[b][0]) > .5 for a, b in adds if a in ok and b in ok]
    print(f"\n{n}: read {N}, meanings {len(c)}, alone {sum(k==1 for k in c.values())}, shapes sharing {sh/N:.1%}, largest group {max(c.values())}, bits {H:.2f}")
    print(f"   words median {median(w)}, max {max(w)}, for 3-4 lines {median([len(ok[s][1].replace(',','').split()) for s in ok if len(s)<5])}; facts median {median([sum(m[0].values()) for m in ok.values()])}")
    print(f"   change: line added {d(adds):.2f}, line moved {d(moves):.2f}, random pair {d(rnd):.2f}; added line keeps all old facts {mean(keep):.1%}; changes over half {mean(big):.1%}")
print("\nnarrow: shapes with two middles", sum(len(centres(s)) == 2 for s in S), "; added line moves the head", round(mean(centres(a)[0] != centres(b)[0] for a, b in adds), 3))
print("compass: shapes with a path that turns", sum(any(len(set(p)) > 1 for p in G.paths(s)) for s in S if (1,1) in deg(s)))
tot = Counter(tuple(sum(k*(p[i]-1) for p, k in deg(s).items()) for i in (0, 1)) for s in S); print("spread, only the total: meanings", len(tot))
print("point sets", len({frozenset(deg(s)) for s in S}))
# mirrors swap words exactly
swapx = {"before": "after", "after": "before"}; swapy = {"outside": "inside", "inside": "outside"}
def facts(s): return {frozenset(((WHEN[a[0]], WHERE[a[1]]), (WHEN[b[0]], WHERE[b[1]]))) for a, b in s}
for n, sx, sy in (("mirror left-right", 1, 0), ("mirror up-down", 0, 1), ("half turn", 1, 1)):
    sw = lambda F: {frozenset((swapx.get(w, w) if sx else w, swapy.get(v, v) if sy else v) for w, v in l) for l in F}
    print("path:", n, "= words swapped, for all shapes:", all(sw(facts(s)) == facts(turn(sym[n], s)) for s in S))
st = Counter(len(strokes(s)) for s in S); print("strokes", sorted(st.items()), "median", median([len(strokes(s)) for s in S]), "lines", sorted(Counter(map(len, S)).items()))
# how present signs use the compass
sg = G.signs(); use = Counter(); only = 0
for s in sg.shape.values():
    f = compass(s)[0]; k = [p[-1] for p in f]; use.update(k); only += set(k) <= set("BAOI")
t = sum(use.values()); print("signs now", len(sg.shape), {a: round(b/t, 3) for a, b in use.most_common()}, "only time and place", only)
