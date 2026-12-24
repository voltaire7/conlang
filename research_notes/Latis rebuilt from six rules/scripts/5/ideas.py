"""The fixed list of ideas. Taken by rule, not by hand, apart from the hard ones at the end."""
import re, csv
raw = open("src/ogden.html").read()
parts = re.split(r"\n==\s*", raw)
def words(p): return re.findall(r"\[\[([a-zA-Z-]+)\]\]", p)
sec = {p.split("\n")[0]: words(p.split("\n", 1)[1]) for p in parts[1:] if "\n" in p}
if __name__ == "__main__":
    for k, v in sec.items(): print(k, len(v))
gen = next(v for k, v in sec.items() if k.startswith("400"))
pic = next(v for k, v in sec.items() if "200" in k)
qual = [w for k, v in sec.items() if "ualit" in k or "pposite" in k or k.startswith(("100 g", "150", "50")) for w in v]
lj = [r["ENGLISH"] for r in csv.DictReader(open("src/tadmor.tsv"), delimiter="\t")]
clean = lambda w: re.sub(r"^(to|the) |\(.*?\)|/.*", "", w).strip()
lj = [clean(w) for w in lj]
HARD = "good bad love want mind person god right beautiful death life self truth nothing money law war machine soul freedom".split()
src = {}
for name, l in (("hard", HARD), ("general", gen[2::5]), ("picture", pic[4::10]), ("quality", qual[2::6]), ("leipzig", lj[1::3])):
    for w in l: src.setdefault(w, name)
del src["dead"]  # one idea with death
FIX = {"1sg pronoun": "I", "3sg pronoun": "it", "what?": "what"}
src = {FIX.get(w, w): s for w, s in src.items()}
IDEAS = list(src)
_h = {}
for name, l in (("general", gen[4::5]), ("picture", pic[9::10]), ("quality", qual[5::6]), ("leipzig", lj[2::3])):
    for w in l:
        w = {"2sg pronoun": "you", "3sg pronoun": "it", "who?": "who", "1sg pronoun": "I"}.get(w, w)
        if w not in src: _h.setdefault(w, name)
HOLD = list(_h)
if __name__ == "__main__":
    print(len(HOLD), " ".join(HOLD))
    from collections import Counter
    print(len(IDEAS), Counter(src.values()))
    for n in dict.fromkeys(src.values()): print(n, " ".join(w for w in IDEAS if src[w] == n))
