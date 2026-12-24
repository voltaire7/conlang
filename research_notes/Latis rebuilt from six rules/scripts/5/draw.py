"""Can a code of six pairs be drawn, if the 12 straight lines carry the meanings and half a turn swaps a pair? And ten pairs on all 20 lines?"""
import sys, random; sys.path.append("/home/user/conlang/tools"); sys.dont_write_bytecode = True
import glyphs as G
G.broken = (lambda old: lambda s: [x for x in old(s) if "centre" not in x])(G.broken)
S = G.shapes(); print(len(S), "shapes")
turn = lambda l: tuple(sorted(((2 - a, 2 - b) for a, b in l)))
st = [l for l in G.LINES if l[0][0] == l[1][0] or l[0][1] == l[1][1]]; print(len(st), "straight lines")
from collections import Counter
strs = Counter(frozenset(l for l in s if l in st) for s in S)
opp = lambda f: any(turn(l) in f for l in f)
print("codes with straight lines only counted:", len(strs), "without both of a pair:", sum(not opp(f) for f in strs))
from search import *
def test(names, lines, table, n=300):
    codes = [tuple(r) for p in "abc" for r in load(names, p)]
    pairs = []
    for l in lines:
        if turn(l) not in [p[0] for p in pairs]: pairs.append((l, turn(l)))
    best = 0; rng = random.Random(1)
    for _ in range(n):
        rng.shuffle(pairs); p = [q if rng.random() < .5 else q[::-1] for q in pairs]
        ok = sum(frozenset(p[i][v - 1] for i, v in enumerate(c) if v) in table for c in codes) / len(codes)
        best = max(best, ok)
    print(names, "drawable at best %.2f" % best, "| codes under 1 mark %.2f" % (sum(sum(v > 0 for v in c) == 0 for c in codes) / len(codes)))
for s in ("r4","phys","cold","count"): test(s, st, strs)
