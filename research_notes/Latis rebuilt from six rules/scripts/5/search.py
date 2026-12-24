import itertools, numpy as np
from an import *
from ideas import IDEAS, HOLD
Ms = [load("pool", p) for p in "abcd"]; Hs = [load("pool", p, HOLD) for p in ("ha", "hb", "hc")]
X = [load("pool", p) for p in ("a", "s")]; Y = [load("pool", p) for p in ("b", "t")]; Z=[load("pool", p, HOLD) for p in ("ha", "hs")]
ax = list(SETS["pool"]); n = len(ax); nm = [a[0] for a in ax]
P = [np.stack([pmi(Ms, j)[k] for j in range(n)]).astype(np.float32) for k in (0, 5)] + [np.stack([pmi(X, j)[0] for j in range(n)]).astype(np.float32)]
PH = [np.stack([pmi(Hs, j)[k] for j in range(n)]).astype(np.float32) for k in range(3)]
def score(js, P): return float(np.mean([top(p[list(js)].sum(0)) for p in P]))
def cheap(js):  # expected hits, fast
    r = 0
    for p in P:
        s = p[list(js)].sum(0); d = np.diag(s)[:, None]
        r += (1 / ((s >= d - 1e-4).sum(1))).mean()
    return r / len(P)
def beam(k, width=60):
    B = [((), 0)]
    for _ in range(k):
        c = {tuple(sorted(b + (j,))) for b, _ in B for j in range(n) if j not in b}
        B = sorted(((x, cheap(x)) for x in c), key=lambda t: -t[1])[:width]
    return B
if __name__ == "__main__":
    for k in (3, 4, 5, 6, 8, 10, 12, 22):
        B = beam(k)
        print(k, *["%.3f held %.3f %s" % (v, score(x, PH), " ".join(nm[j] for j in x)) for x, v in B[:4 if k < 12 else 1]], sep="\n   ")
        if k in (5,6): print("   in best 60:", Counter(nm[j] for x, _ in B for j in x).most_common(14))
    A = [nm.index(x) for x in ("in", "before", "more", "maybe")]
    allc = sorted((cheap(c) for c in itertools.combinations(range(n), 4)))
    print("present 4: %.3f held %.3f; better than %.0f%% of all %d sets of four" % (cheap(A), score(A, PH), 100 * np.mean([c < cheap(A) for c in allc]), len(allc)))
