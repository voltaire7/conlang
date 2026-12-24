#!/usr/bin/env python3
"""Do the words of Latis lie together like the word vectors of a neural network?

  measure.py          compare them (needs a Mac, and takes under a minute)

It asks for the 10 nearest words of every word, in Latis and in the vectors that
macOS has for English, and counts how many are the same. What came out is in
README.md in this folder.
"""
import math
import random
import re
import subprocess
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
import grids  # noqa: E402
from dictionary import Dictionary, Problem  # noqa: E402

NEAR = 10
dot = getattr(math, "sumprod", lambda a, b: sum(x * y for x, y in zip(a, b)))


class Loose(Dictionary):
    """Lets a word have no place for what is given, because shuffled words often don't."""

    def about(self, text):
        try:
            return super().about(text)
        except Problem as problem:
            if "to replace" not in str(problem):
                raise
            return self.words[self.find(re.match(r"[^(]+", text)[0])]


def unfolded(latis):
    for word in latis.made:
        latis.find(word)
    return latis


def vectors(kind, words):
    out = subprocess.run(["swift", HERE / "export.swift", kind], input="\n".join(words), capture_output=True, text=True, check=True).stdout
    return {w: list(map(float, v.split())) for w, v in (line.split("\t") for line in out.splitlines())}


def centred(vecs, words):
    middle, out = [sum(c) / len(words) for c in zip(*(vecs[w] for w in words))], {}
    for w in words:
        v = [a - b for a, b in zip(vecs[w], middle)]
        long = math.sqrt(dot(v, v)) or 1
        out[w] = [a / long for a in v]
    return out


def near_dense(vecs, some):
    return {w: [u for _, u in sorted(((dot(vecs[w], v), u) for u, v in vecs.items() if u != w), reverse=True)[:NEAR]] for w in some}


def near_sparse(features, words, seed=0):
    """The nearest words by what they have in common, where what is rare counts for more."""
    dice, often, having = random.Random(seed), Counter(k for w in words for k in features[w]), defaultdict(list)
    size, out = len(words), {}
    weights = {}
    for w in words:
        v = {k: (1 + math.log(c)) * math.log(size / often[k]) for k, c in features[w].items() if often[k] < size}
        long = math.sqrt(sum(x * x for x in v.values())) or 1
        weights[w] = {k: x / long for k, x in v.items()}
        for k, x in weights[w].items():
            having[k].append((w, x))
    for w in words:
        scores = defaultdict(float)
        for k, x in weights[w].items():
            for u, y in having[k]:
                scores[u] += x * y
        scores.pop(w, None)
        out[w] = [u for _, _, u in sorted(((x, dice.random(), u) for u, x in scores.items()), reverse=True)[:NEAR]]
        out[w] += dice.sample(words, NEAR - len(out[w]))
    return out


def same(a, b):
    return sum(len(set(a[w]) & set(b[w])) for w in a) / NEAR / len(a)


def trees(latis, word):
    """Every part of a word's tree, and every atom with what is right below it."""
    out = Counter()
    for t in grids.subtrees(latis.parse(latis.words[word])):
        out[str(latis.meaning(grids.flat(t)))] += 1
        if len(t) > 1 and grids.value(t) is None:
            out[(t[0], *("*" if len(s) > 1 else s[0] for s in t[1:]))] += 1
    return out


def closed(latis, words):
    """What is made of what, without looking inside the core words."""
    seen = {}

    def go(name):
        name = latis.same.get(name, name)
        if name not in seen:
            seen[name] = Counter([name])
            for part in re.findall(r"[A-Za-z][a-z'-]*", latis.made.get(name, "")):
                seen[name] = seen[name] + (Counter([part]) if part in latis.takes else go(part) if part != "_" else Counter())
        return seen[name]

    return {w: go(w) for w in words}


def shuffled_core(words, seed):
    latis = Loose()
    names, rows = list(latis.words), list(latis.words.values())
    random.Random(seed).shuffle(rows)
    latis.words = dict(zip(names, rows))
    unfolded(latis)
    return near_sparse({w: trees(latis, w) for w in words}, words)


def direction(vecs, words, having):
    """How well one direction tells apart words that have something, on words it hasn't seen: 0.5 is guessing, 1 is always right."""
    mixed, scores = sorted(words), []
    random.Random(0).shuffle(mixed)
    for k in range(5):
        learn = [w for i, w in enumerate(mixed) if i % 5 != k]
        yes, no = [vecs[w] for w in learn if w in having], [vecs[w] for w in learn if w not in having]
        way = [sum(a) / len(yes) - sum(b) / len(no) for a, b in zip(zip(*yes), zip(*no))]
        order = sorted((dot(way, vecs[w]), w in having) for w in mixed[k::5])
        n = sum(y for _, y in order)
        scores.append((sum(i for i, (_, y) in enumerate(order, 1) if y) - n * (n + 1) / 2) / n / (len(order) - n))
    return sum(scores) / 5


def main():
    latis = unfolded(Dictionary())
    words = [w for w in latis.words if re.fullmatch(r"[a-z]+", w) and latis.topic.get(w) != "09-elements"]
    with ProcessPoolExecutor() as pool:
        raw = list(pool.map(vectors, ("word", "sentence"), (words, words)))
        words = [w for w in words if all(w in v for v in raw)]
        english, other = (centred(v, words) for v in raw)
        parts = [words[i::4] for i in range(4)]
        jobs = [[pool.submit(near_dense, v, p) for p in parts] for v in (english, other)]
        mixes = [pool.submit(shuffled_core, words, seed) for seed in range(4)]
        kinds = {"atoms, only counted": {w: Counter(latis.words[w]) for w in words}, "atoms, as trees": {w: trees(latis, w) for w in words},
                 "core words left closed": closed(latis, words)}
        found = {name: pool.submit(near_sparse, f, words) for name, f in kinds.items()}
        swap = words[:]
        random.Random(1).shuffle(swap)
        found["definitions shuffled"] = pool.submit(near_sparse, {w: kinds["atoms, as trees"][s] for w, s in zip(words, swap)}, words)
        has = {a: {w for w in words if any(t[0] == a and grids.value(t) is None for t in grids.subtrees(latis.parse(latis.words[w])))} for a in latis.takes}
        has |= {f"the word {n}": {w for w in words if n in kinds["core words left closed"][w] and w != n} for n in ("animal", "say", "sign", "someone", "place", "part", "tool", "make")}
        has["random words"] = set(swap[:800])
        ways = {n: pool.submit(direction, english, words, h) for n, h in has.items() if 30 < len(h) < len(words) - 30}
        near = [{w: n for job in some for w, n in job.result().items()} for some in jobs]
        print(f"{len(words)} words. Of the {NEAR} nearest words of each, this many are the same as in the English word vectors:")
        print(f"  {'another English model':26} {same(near[0], near[1]):6.1%}")
        for name, job in found.items():
            print(f"  {'Latis, ' + name:26} {same(near[0], job.result()):6.1%}")
        print(f"  {'Latis, core meanings mixed':26} {sum(same(near[0], m.result()) for m in mixes) / len(mixes):6.1%}")
        print(f"  {'chance':26} {NEAR / (len(words) - 1):6.1%}")
        alike = Counter(tuple(sorted(latis.words[w])) for w in words)
        print(f"{sum(n for n in alike.values() if n > 1)} words can't be told from another by counting their atoms alone")
        print("How well one direction in the English vectors tells which words have something in them (50% is guessing):")
        for name, job in sorted(ways.items(), key=lambda some: -some[1].result()):
            print(f"  {name:18} {job.result():4.0%}")


if __name__ == "__main__":
    main()
