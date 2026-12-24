"""Finds a shape for each idea: the smallest legal shape that has all wanted lines, 2 lines or more from the others."""
from procs import *
import json
from statistics import median
S = shapes(); I = set(S)
P = {c+r: (x, y) for x, c in enumerate("bna") for y, r in enumerate("oei")}; Q = {v: k for k, v in P.items()}
def lines(t):
    out = set()
    for run in t.split():
        ps = [P[k] for k in run.split("-")]
        out |= {tuple(sorted(l)) for l in zip(ps, ps[1:])}
    return frozenset(out)
turn = {"LR": lambda p: (2-p[0], p[1]), "UD": lambda p: (p[0], 2-p[1]), "both": lambda p: (2-p[0], 2-p[1])}
def tr(k, s): return frozenset(tuple(sorted(map(turn[k], l))) for l in s)
# b n a = before now after, o e i = outside edge inside
IDEAS = """give | bi-ni bi-ne-ao | fits | part stays inside, part goes out
take | UD give | fits | something outside goes in
receive | LR give | fits | from outside it comes to what is inside
lose | both give | fits | from inside it goes to what is outside
know | bo-be-bi-ni-ai | fits | it came in before, and is inside always
forget | LR know | fits | inside always, and after that it's out
tell | UD know | fits | it came from inside, and is outside always
learn | both know | fits | outside always, and after that it's in
fire | bo-ne bi-ne ne-ao | fits | outside and inside meet at the edge, and go out
eat | UD fire | fits | outside and inside meet, and it ends up inside
see | LR fire | loose | what comes from outside goes back out, and in
speak | both fire | loose | what comes from inside goes out, and stays in
meet | bo-ne bi-ne ne-ae | fits | two become one edge
split | LR meet | fits | one edge becomes two
make | bo-ne bi-ne ne-ae ao-ae-ai | fits | two meet, and then there's one whole
destroy | LR make | fits | a whole falls into two
life | bi-ni-ai bo-ne-ai | fits | it stays, and takes in
sun | LR life | fits | it stays, and gives off
death | bi-ni-ae-ao | fits | inside until now, then out
birth | LR death | fits | from outside to the edge, inside from now on
grow | bi-ni-ne-ae-ao | fits | further out at every step
shrink | UD grow | fits | further in at every step
big | bo-no-ao no-ne-ni | loose | reaches from inside to outside, always out there
small | UD big | loose | reaches out, but always in there
water | bo-no-ne-ni-ai | loose | outside, falls through, inside
burst | UD water | fits | inside, breaks through, outside
time | bo-be-ne-ae-ai | loose | always at the edge; open before, settled after
tool | UD time | loose | from inside, along the edge, to outside
house | bo-no-ao no-ne-ni bi-ni-ai | loose | always an outside, always an inside, one way between
visit | bo-be-bi bi-ni-ai ai-ae-ao | fits | in, stay, out
trip | UD visit | fits | out, stay, in
war | bo-ne bi-ne ne-no no-ae ni-ae | loose | they meet, part, and meet again
want | bi-ni-ne-no no-ae-ai | loose | from inside it reaches out, and it's to come in
hit | bo-ne-ao ne-ni | fits | comes to the edge, bounces back, and is felt inside
think | UD hit | loose | goes from inside to the edge and back in
stone | be-ne-ae bi-ni-ai | loose | the edge stays, the inside stays
wave | be-no-ae-ni | loose | out and in around the edge
dog | bi-ni-ai bi-be-no-ae | poor | stays, goes out, comes back""".split("\n")
got, mode = {}, {}
for row in IDEAS:
    n, m, fit, says = [x.strip() for x in row.split("|")]
    if m.split()[0] in turn: k, o = m.split(); s, extra = tr(k, got[o]), 0; mode[n] = (fit, says, f"{o} mirrored: {k}")
    else:
        want = lines({"b":"b"} and " ".join("-".join(p for p in r.split("-")) for r in m.split()))
        fam = [k for k in turn if any(x.split("|")[1].split() == [k, n] for x in IDEAS)]
        c = [s for s in S if want <= s and all(len(tr(k, s) ^ t) > 1 for k in [None, *fam] for t in got.values() for tr_ in [0] if k) and all(len(s ^ t) > 1 for t in got.values()) and all(len(s ^ tr(k, s)) > 1 for k in fam)]
        s = min(c, key=lambda s: (len(s), G.sharp(s), sorted(s))); extra = len(s - want)
        mode[n] = (fit, says, f"searched, {extra} line{'s'*(extra!=1)} added" + (": " + " ".join(Q[a]+"-"+Q[b] for a, b in sorted(s - want)) if extra else ""))
    assert s in I; got[n] = s
assert all(len(a ^ b) > 1 for a, b in combinations(got.values(), 2))
def art(s):
    g = [[" "]*5 for _ in range(5)]
    for x in range(3):
        for y in range(3): g[2*y][2*x] = "o" if (x, y) in deg(s) else "·"
    for a, b in s: g[a[1]+b[1]][a[0]+b[0]] = "-" if a[1]==b[1] else "|" if a[0]==b[0] else "\\" if (b[0]-a[0])*(b[1]-a[1])>0 else "/"
    return ["".join(r) for r in g]
if __name__ == "__main__":
    ns = list(got)
    for i in range(0, len(ns), 8):
        r = ns[i:i+8]; print("".join(f"{n:<9}" for n in r))
        for k in range(5): print("".join(f"{art(got[n])[k]:<9}" for n in r))
        print()
    for n, s in got.items():
        v = "; ".join(f"{Q[p]}{k}" for p, k in sorted(deg(s).items()))
        print(f"| {n} | {path(s)[1]} | {mode[n][1]} | {v} | {sum(s <= t for t in S)} | {mode[n][0]} | {mode[n][2]} |")
    w = [len(path(s)[1].replace(",","").split()) for s in got.values()]; print("words", median(w), max(w), "lines", median(map(len, got.values())))
    print("lengths by fit", Counter(m[0] for m in mode.values()))
    for n in ("give", "death", "know"):
        print("\n" + n)
        for k, f in PROCS.items():
            if k != "path, coarse": print("  ", k, ":", (f(got[n]) or ("", "no reading"))[1])
    json.dump({n: path(s)[1] for n, s in got.items()}, open("readings.json", "w"), indent=1)
    out = []; put, text = G.pen(out)
    for i, (n, s) in enumerate(got.items()):
        x, y = 30 + i % 10 * 100, 30 + i // 10 * 120; put(x, y, 30, s); text(x + 30, y + 88, n, 14, anchor="middle")
    open("examples.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1020 500" width="1020" height="500"><rect width="100%" height="100%" fill="#000"/>{"".join(out)}</svg>')
