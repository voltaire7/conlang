from an import *
from ideas import IDEAS, HOLD
for s in ("now", "r4", "phys", "warm"):
    print(s)
    Ms = [np.vstack([load(s, p), load(s, "h" + p, HOLD)]) for p in "abc"]
    for j, k in enumerate(SETS[s]):
        a = axis(Ms, j); print("  %-16s" % "/".join(k), " ".join(f"{x} {v:.2f}" for x, v in a.items()))
    n = list(range(len(SETS[s]))); c = Counter(tuple(r) for r in Ms[0]); N = sum(c.values()); h = -sum(v / N * math.log2(v / N) for v in c.values())
    print("  320 ideas: different codes", len(c), "unique %.2f" % (sum(v == 1 for v in c.values()) / N), "biggest", c.most_common(3), "entropy %.2f of %.2f bits" % (h, math.log2(N)))
    r = [2 * H(np.bincount(Ms[0][:, i], minlength=3) / N) * 0 + H(np.bincount(Ms[0][:, i], minlength=3) / N) + H(np.bincount(Ms[0][:, j], minlength=3) / N) - H(np.bincount(Ms[0][:, i] * 3 + Ms[0][:, j], minlength=9) / N) for i, j in itertools.combinations(n, 2)]
    lab = list(itertools.combinations([k[0] for k in SETS[s]], 2)); print("  most tied together:", sorted(zip(np.round(r, 2).tolist(), lab), reverse=True)[:3])
ALL = IDEAS + HOLD
ant = "good bad|love hate|big small|truth false|life death|rough smooth|start end|right wrong|war peace|nothing existence|doubt belief|soft hard|normal strange|truth fiction|come go|high low|increase loss|addition loss|poor money|happy angry|structure destruction|quiet voice|debt property|comfort disease|discovery secret|round flat|blow suck|start stop".split("|")
ant = [a.split() for a in ant]; print("missing words", [w for a in ant for w in a if w not in ALL]); ant = [a for a in ant if a[0] in ALL and a[1] in ALL]
for s in ("now", "r4", "cold", "phys", "warm"):
    f = keep = o = full = 0
    for p in "abc":
        M = np.vstack([load(s, p), load(s, "h" + p, HOLD)])
        for x, y in ant:
            a, b = M[ALL.index(x)], M[ALL.index(y)]; fl = ((a * b) == 2).sum(); sm = ((a == b) & (a > 0)).sum()
            f += fl; keep += sm; o += ((a > 0) ^ (b > 0)).sum(); full += (fl > 0 and sm == 0 and ((a > 0) == (b > 0)).all()); 
    n = 3 * len(ant); print(s, "opposites: marks per pair of words flipped %.2f, the same in both %.2f, in only one %.2f; whole code flips %.2f" % (f / n, keep / n, o / n, full / n))
M = json.load(open("out/r4-a.json"))["codes"] | json.load(open("out/r4-ha.json"))["codes"]
for x, y in ant: print(" ", x, "=", *M[x], "|", y, "=", *M[y])
