"""Does it help if the first mark (what it mostly is) can be told apart from the rest?"""
from an import *
from ideas import IDEAS, HOLD
def withfirst(s, p, ideas=IDEAS):
    d = json.load(open(f"out/{s}-{p}.json"))["codes"]; M = load(s, p, ideas); names = [n for k in SETS[s] for n in k]
    f = np.array([names.index(d[w][0]) + 1 if d.get(w) else 0 for w in ideas]); return M, f
for s in ("now", "phys", "cold", "count", "r4", "r10"):
    for tag, ps, I in (("main", "abc", IDEAS), ("held", ("ha", "hb", "hc"), HOLD)):
        X = [withfirst(s, p, I) for p in ps]; Ms = [x[0] for x in X]; n = range(len(SETS[s])); K = 2 * len(SETS[s]) + 1
        J = np.zeros((K, K)); 
        for a, b in itertools.permutations(X, 2): np.add.at(J, (a[1], b[1]), 1)
        same = np.trace(J) / J.sum(); J += .3; J /= J.sum(); q = J.sum(1); L = np.log2(J / np.outer(q, q))
        base = [sum(m) for m in zip(*[pmi(Ms, j) for j in n])]
        F = [L[a[1]][:, b[1]] for a, b in itertools.combinations(X, 2)]
        cs = np.mean([sum(v == 1 for v in Counter((f,) + tuple(r) for r, f in zip(M, x)).values()) for M, x in X]) / len(I)
        print(f"{s:6}{tag} same first mark {same:.2f}; found {np.mean([top(b) for b in base]):.2f} -> {np.mean([top(b + .5 * f) for b, f in zip(base, F)]):.2f}; unique -> {cs:.2f}")
