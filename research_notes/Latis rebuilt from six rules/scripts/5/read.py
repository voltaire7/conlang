"""Blind reading: from the meanings alone, pick the idea, one of five. Same words and same wrong answers for every set."""
import json, random, re
from concurrent.futures import ThreadPoolExecutor
from code_ import ask
from ideas import IDEAS, HOLD
from sets import SETS
O, S = "model-O", "model-S"
rng = random.Random(5); quiz = []
for w in IDEAS:
    o = rng.sample([x for x in IDEAS + HOLD if x != w], 4) + [w]; rng.shuffle(o); quiz.append((w, o))
rng.shuffle(quiz)
def run(job):
    s, model, gloss = job
    codes = json.load(open(f"out/{s}-a.json"))["codes"]; hits = {}; cost = 0; lost = []
    head = "A cold language describes ideas with a few basic meanings, as if no human were watching. The meanings are pairs of opposites" + (":\n" + "\n".join(f"- {p}: {a}  |  {q}: {b}" for (p, q), (a, b) in SETS[s].items()) if gloss else ": " + ", ".join(f"{p}/{q}" for p, q in SETS[s])) + "\n\nEach line below has the meanings of one idea, the most telling first, and five words. Which word is it? Answer every line with its number and the word, like '12: river', and nothing else.\n\n"
    for i in range(0, len(quiz), 44):
        c = quiz[i:i + 44]
        try: t, k = ask(model, head + "\n".join(f"{n}. {' '.join(codes[w]) or '(none)'} -> {', '.join(o)}" for n, (w, o) in enumerate(c, 1)), tries=1); cost += k
        except SystemExit: lost.append(i); continue  # the model wouldn't answer this block: left out, and reported
        for n, a in re.findall(r"(\d+)[:.]\s*(.+)", t):
            if 0 < int(n) <= len(c): hits[c[int(n) - 1][0]] = a.strip().lower() == c[int(n) - 1][0].lower()
    return job, sum(hits.values()), len(hits), cost, hits, lost
if __name__ == "__main__":
    jobs = [(s, m, g) for s in ("now", "four", "phys", "cold", "count", "warm", "r4", "r10", "r5") for m, g in ((O, 1), (S, 1), (S, 0))]
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(run, jobs))
    for j, h, n, c, _, l in res: print(j, h, 'of', n, '= %.2f' % (h / max(n, 1)), 'blocks not answered', l)
    print("cost", sum(r[3] for r in res)); json.dump([(r[0], r[4]) for r in res], open("out_read.json", "w"))
