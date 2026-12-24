"""Do the two English words for one idea get the same code when nobody says they are one idea? Words of a pair are never in the same run."""
import json, random, re
from concurrent.futures import ThreadPoolExecutor
import code_ as C
from sets import SETS
from an import np
PAIRS = "move movement|happy happiness|hot heat|die death|live life|grow growth|sunny sun|angry anger|free freedom|strong strength|know knowledge|think thought|choose choice|destroy destruction|begin beginning|lose loss|believe belief|beautiful beauty|true truth|speak speech|red redness|hungry hunger|sleep (to sleep) sleep (a sleep)|deep depth|sell sale|see sight|fly flight|marry marriage|dirty dirt|arrive arrival".split("|")
PAIRS = [p.split(" ") if "(" not in p else ["asleep", "sleep"] for p in PAIRS]
C.SYS = C.SYS.split(" Every word is a noun")[0] + " You answer only with the lines asked for."
def run(j):
    s, form, seed = j; rng = random.Random(str(j)); ws = [p[form] for p in PAIRS]; rng.shuffle(ws)
    t, c = C.ask("model-O", C.prompt(s, ws, rng), system=C.SYS); d = {}
    for l in t.splitlines():
        if ":" in l: w, m = l.split(":", 1); d[w.strip().lower()] = re.findall("[a-z]+", m)
    return np.array([[1 if a in d.get(p[form], []) else 2 if b in d.get(p[form], []) else 0 for a, b in SETS[s]] for p in PAIRS])
S = ("now", "r4", "phys", "cold"); jobs = [(s, f, k) for s in S for f in (0, 1) for k in (1, 2)]
with ThreadPoolExecutor(8) as ex: R = dict(zip(jobs, ex.map(run, jobs)))
for s in S:
    a = [R[s, 0, 1], R[s, 0, 2]]; b = [R[s, 1, 1], R[s, 1, 2]]
    eq = lambda x, y: ((x == y).all(1).mean(), (x == y).mean())
    same = np.mean([eq(*a), eq(*b)], 0); cross = np.mean([eq(x, y) for x in a for y in b], 0)
    print(s, "same word twice: whole code %.2f, per pair of meanings %.2f | two words for one idea: %.2f, %.2f" % (*same, *cross), "| per pair:", {k[0]: round(float(np.mean([(x[:, j] == y[:, j]).mean() for x in a for y in b])), 2) for j, k in enumerate(SETS[s])})
ax = list(SETS["r4"]); f = lambda r: " ".join(ax[j][v - 1] for j, v in enumerate(r) if v)
for i, p in enumerate(PAIRS): print(" ", p[0], "=", f(R["r4", 0, 1][i]), "|", p[1], "=", f(R["r4", 1, 1][i]))
