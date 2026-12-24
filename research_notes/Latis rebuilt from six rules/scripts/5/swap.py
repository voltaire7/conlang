from search import *
from ideas import src
hard = [i for i, w in enumerate(IDEAS) if src[w] == "hard"]
def show(names):
    js = [nm.index(x) for x in names.split()]
    print("%-46s main %.3f held %.3f" % (names, score(js, P), score(js, PH)), "bits %.2f" % summary(Ms, js)["bits"])
core = "in go join strong mark"
for x in nm:
    if x not in core.split(): show(core + " " + x)
print()
for s in ("in go order strong mark many","in go join order mark many","go join order strong mark many","go join pull order mark strong","in go join order mark pull","in go pull order mark many","full strong near before order mark","full strong before order mark many","in go join order mark full", "in go order full mark strong", "in before more maybe go mark"): show(s)
print("frequency-free noise, sd of top1 over ideas ~ %.3f" % ((.3*.7/176)**.5))
