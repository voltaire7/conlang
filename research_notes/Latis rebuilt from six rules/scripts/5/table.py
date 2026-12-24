import glob
from an import *
from ideas import IDEAS, HOLD, src
hard = [i for i, w in enumerate(IDEAS) if src[w] == "hard"]
rng = np.random.default_rng(1)
def ranks(Ms, js):
    r = []
    for m in zip(*[pmi(Ms, j) for j in js]):
        S = sum(m)
        for T in (S, S.T):
            d = np.diag(T)[:, None]; b = (T > d + 1e-9).sum(1); t = (abs(T - d) < 1e-9).sum(1); r.append(np.clip((1 - b) / t, 0, 1))
    return np.mean(r, 0)
rows = []; keep = {}
for s in [x for x in SETS if x != "pool"]:
    n = list(range(len(SETS[s]))); M = [load(s, p) for p in "abc"]; h = [load(s, p, HOLD) for p in ("ha", "hb", "hc")]
    a, b = summary(M, n), summary(h, n); v = np.concatenate([ranks(M, n), ranks(h, n)]); keep[s] = v
    x = [summary([m, load(s, "s")], n) for m in M]
    empt = np.mean([(m[:, n] > 0).sum(1) == 0 for m in M + h[:0]])
    rows.append((v.mean(), s, " ".join(k[0] + "/" + k[1] for k in SETS[s]), a, b, x, ranks(M, n)[hard].mean(), empt))
for r in sorted(rows, key=lambda r: -r[0]):
    v, s, names, a, b, x, hd, e = r
    print(f"{s:5} found {v:.2f} (main {a['top1']:.2f} held {b['top1']:.2f} hard {hd:.2f}) top10 {(a['top10']+b['top10'])/2:.2f} unique {a['unique']:.2f}/{b['unique']:.2f} codes {a['codes']:.0f} biggest {a['biggest']:.0f}/{b['biggest']:.0f} marks {(a['marks']+b['marks'])/2:.1f} blank {e:.2f} exact {(a['exact']+b['exact'])/2:.2f} kappa {(a['kappa']+b['kappa'])/2:.2f} flip {(a['flip']+b['flip'])/2:.3f} bits {(a['bits']+b['bits'])/2:.1f} | other model kappa {np.mean([q['kappa'] for q in x]):.2f} found {np.mean([q['top1'] for q in x]):.2f} | {names}")
base = "r2"
N = len(keep[base]); idx = rng.integers(0, N, (4000, N))
print("difference from phys, 95%:"); 
for s in keep: d = (keep[s] - keep["phys"])[idx].mean(1); print("  %-5s %+.3f  [%+.3f, %+.3f]" % (s, (keep[s] - keep["phys"]).mean(), *np.quantile(d, [.025, .975])))
print("total cost $%.2f in %d codings" % (sum(json.load(open(f))["cost"] for f in glob.glob("out/*.json")), len(glob.glob("out/*.json"))))
