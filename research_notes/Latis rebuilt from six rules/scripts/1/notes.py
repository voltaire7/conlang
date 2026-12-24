import io, contextlib, runpy
from examples import *
D = "/home/user/conlang/research_notes/Latis rebuilt from six rules/"
def role(s, p):
    q = nb(s)[p]; i = sum(a[0] < p[0] for a in q); o = sum(a[0] > p[0] for a in q); j = any(a[0] == p[0] for a in q)
    r = "" if i + o == 0 else "meet" if i > 1 and not o else "meet, go on" if i > 1 else "end" if not o else ("start" if not i else "pass") if o == 1 else ("start, split" if not i else "split")
    return ", ".join(x for x in (r, "joined" if j else "") if x)
rows, pics = [], []
for n, s in got.items():
    v = "; ".join(f"{name(p)}: {role(s, p)}" for p in sorted(deg(s)))
    says = "; ".join([path(s)[1]]); m = mode[n]
    rows.append(f"| {n} | {says} | {m[1]} | {v} | {m[0]} | {m[2].replace('mirrored: ', '').replace('searched, 0 lines added', 'search')} |")
ns = list(got)
for i in range(0, len(ns), 8):
    r = ns[i:i+8]; pics += ["".join(f"{n:<9}" for n in r).rstrip()] + ["".join(f"{art(got[n])[k]:<9}" for n in r).rstrip() for k in range(5)] + [""]
t = open("body.md").read().replace("@@ROWS@@", "\n".join(rows)).replace("@@PICS@@", "\n".join(pics))
open(D + "01 lines that change points.md", "w").write(t)
import shutil; shutil.copy("examples.svg", D + "01 examples.svg"); print(len(t))
