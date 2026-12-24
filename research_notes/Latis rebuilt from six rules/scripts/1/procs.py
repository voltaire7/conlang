"""Six fixed procedures that turn any legal shape into a meaning."""
import sys, pickle, os
from collections import Counter, defaultdict
from itertools import combinations
sys.path.insert(0, "/home/user/conlang/tools"); sys.dont_write_bytecode = True
import glyphs as G
G.broken_all = G.broken
G.broken = lambda s: [x for x in G.broken_all(s) if x != "doesn't go through the centre"]
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shapes.pkl")
def shapes():
    if os.path.exists(CACHE): return pickle.load(open(CACHE, "rb"))
    s = G.shapes(); pickle.dump(s, open(CACHE, "wb")); return s
WHEN = ["before", "now", "after"]; WHERE = ["outside", "edge", "inside"]      # columns x, rows y (0 is the top)
name = lambda p: f"{WHEN[p[0]]} {WHERE[p[1]]}"
def deg(s): return Counter(p for l in s for p in l)
def nb(s):
    n = defaultdict(list)
    for a, b in s: n[a].append(b); n[b].append(a)
    return n
# every procedure gives (facts, text). facts is a Counter, so meanings can be compared
def compass(s):                                            # 0: rooted at the centre, a line is a step
    if (1, 1) not in deg(s): return None
    f = Counter()
    def walk(tree, at):
        for step, more in tree: f[at + (step,)] = 1; walk(more, at + (step,))
    walk(G.branches(s), ()); return f, G.caption(s).replace(";", ",")
def count(s):                                              # 1: a line adds one to both its points
    d = deg(s); w = {3: "much", 2: "some", 1: "little"}
    return Counter(d), ", ".join(f"{w[k]} " + " and ".join(name(p) for p in sorted(d) if d[p] == k) for k in (3, 2, 1) if k in d.values())
def flip(s):                                               # 2: a line switches both its points on or off
    on = [p for p, k in sorted(deg(s).items()) if k % 2]
    return Counter(on), ", ".join(map(name, on))
def centres(s):                                            # trim all ends at once until 1 or 2 points are left
    n = {p: set(q) for p, q in nb(s).items()}
    while len(n) > 2:
        ends = [p for p in n if len(n[p]) == 1]
        for p in ends:
            for q in n.pop(p): n[q].discard(p)
    return sorted(n, key=lambda p: (p[1], p[0]))
def narrow(s, pick=0):                                     # 3: the outer end narrows the inner one, down to the middle
    root, n, f = centres(s)[pick], nb(s), Counter(); f["head", root] = 1
    def say(p, up):
        kids = [q for q in sorted(n[p]) if q != up]
        for q in kids: f[q, p] = 1
        return " ".join([say(q, p) for q in kids] + [name(p)])
    return f, say(root, None)
def spread(s):                                             # 4: every point adds its neighbours' numbers to its own, once
    n, f, t = nb(s), Counter(), []
    for p in sorted(n):
        v = tuple(sum(q[k] - 1 for q in [p, *n[p]]) for k in (0, 1)); f[p, v] = 1
        t.append(f"{name(p)} {v[0]} {v[1]}")
    return f, ", ".join(t)
def strokes(s):                                            # straight runs of lines
    rest, out = set(s), []
    for a, b in sorted(s):
        if (a, b) not in rest: continue
        d = b[0] - a[0], b[1] - a[1]; c = b[0] + d[0], b[1] + d[1]
        z = a[0] - d[0], a[1] - d[1]
        if (z, a) in rest: continue
        rest.discard((a, b)); e = b
        if (b, c) in rest: rest.discard((b, c)); e = c
        out.append((a, e))
    assert not rest, rest
    return out
def say_stroke(a, b):
    (x, y), (u, v) = a, b
    if y == v: return {(0, 2): "always " + WHERE[y], (0, 1): WHERE[y] + " until now", (1, 2): WHERE[y] + " from now on"}[x, u]
    if x == u: return f"{WHEN[x]} joined {WHERE[max(y, v)]} to {WHERE[min(y, v)]}"
    return {(0, 2): "", (0, 1): "first ", (1, 2): "then "}[x, u] + f"{WHERE[y]} to {WHERE[v]}"
order = lambda k: (k[0][0], k[1][0], -k[0][1])                # in time: what starts first, and ends first
def path(s):                                               # 5: a line carries what is at one point to the other
    return Counter(s), ", ".join(say_stroke(*k) for k in sorted(strokes(s), key=order))
def story(s):                                              # 5, coarse: only which places are one thing, and what becomes what
    group = {p: {p} for l in s for p in l}
    for a, b in s:
        if a[0] == b[0]:
            g = group[a] | group[b]
            for p in g: group[p] = g
    g = {p: frozenset(v) for p, v in group.items()}
    return Counter({x: 1 for x in {frozenset(v) for v in group.values()} | {(g[a], g[b]) for a, b in s if a[0] != b[0]}}), ""
PROCS = {"compass": compass, "count": count, "flip": flip, "narrow": narrow, "spread": spread, "path": path, "path, coarse": story}
