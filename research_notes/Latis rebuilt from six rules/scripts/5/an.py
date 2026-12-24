import json, sys, itertools, math
from collections import Counter
import numpy as np
from ideas import IDEAS
from sets import SETS
def load(set_, p, ideas=IDEAS):
    d = json.load(open(f"out/{set_}-{p}.json"))["codes"]; ax = list(SETS[set_])
    M = np.zeros((len(ideas), len(ax)), int)
    for i, w in enumerate(ideas):
        for j, (x, y) in enumerate(ax):
            if x in d.get(w, []): M[i, j] = 1
            elif y in d.get(w, []): M[i, j] = 2
    return M
def H(p): p = p[p > 0]; return float(-(p * np.log2(p)).sum())
def joint(Ms, j):
    J = np.zeros((3, 3))
    for A, B in itertools.permutations(Ms, 2): np.add.at(J, (A[:, j], B[:, j]), 1)
    return J / J.sum()
def axis(Ms, j):
    J = joint(Ms, j); p = J.sum(1); po = np.trace(J); pe = (p * p).sum()
    clash = J[1, 2] + J[2, 1]; both = J[1:, 1:].sum()
    return dict(open=p[0], plus=p[1], minus=p[2], kappa=(po - pe) / (1 - pe), H=H(p), MI=2 * H(p) - H(J.ravel()), flip=clash / both if both else 0)
def pmi(Ms, j):
    J = joint(Ms, j) + .002; J /= J.sum(); p = J.sum(1)
    L = np.log2(J / np.outer(p, p))
    return [L[A[:, j]][:, B[:, j]] for A, B in itertools.combinations(Ms, 2)]
def top(S, k=1):
    """how often the right idea is found again, ties shared"""
    d = np.diag(S)[:, None]; better = (S > d + 1e-9).sum(1); tie = (abs(S - d) < 1e-9).sum(1)
    return float(np.mean(np.clip((k - better) / tie, 0, 1)))
def summary(Ms, js):
    n = len(Ms[0]); out = {}
    cs = [Counter(tuple(r[js]) for r in M) for M in Ms]
    out["unique"] = np.mean([sum(v == 1 for v in c.values()) for c in cs]) / n
    out["codes"] = np.mean([len(c) for c in cs])
    out["biggest"] = np.mean([max(c.values()) for c in cs])
    out["marks"] = np.mean([(M[:, js] > 0).sum(1).mean() for M in Ms])
    out["exact"] = np.mean([(A[:, js] == B[:, js]).all(1).mean() for A, B in itertools.combinations(Ms, 2)])
    a = [axis(Ms, j) for j in js]
    out["kappa"] = np.mean([x["kappa"] for x in a]); out["bits"] = sum(x["MI"] for x in a)
    out["flip"] = np.mean([x["flip"] for x in a])
    S = [sum(m) for m in zip(*[pmi(Ms, j) for j in js])]
    out["top1"] = np.mean([top(s) for s in S]); out["top10"] = np.mean([top(s, 10) for s in S])
    return out
if __name__ == "__main__":
    s, ps = sys.argv[1], sys.argv[2].split(",")
    Ms = [load(s, p) for p in ps]; ax = list(SETS[s])
    for j in sorted(range(len(ax)), key=lambda j: -axis(Ms, j)["MI"]):
        a = axis(Ms, j); print("%-14s" % "/".join(ax[j]), " ".join(f"{k} {v:.2f}" for k, v in a.items()))
    print({k: round(float(v), 3) for k, v in summary(Ms, list(range(len(ax)))).items()})
