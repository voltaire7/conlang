#!/usr/bin/env python3
"""A draft of 60 ideas between the atoms and the words (ideas.txt).

  ideas.py             check how much of the dictionary can be said with them
  ideas.py say WORD... say words with the ideas, in as few pieces as possible
"""
import re
import sys
from collections import Counter
from functools import lru_cache

import grids
from dictionary import Dictionary, Problem

MOST = 3  # pieces in a word that isn't made of other words


class Ideas:
    def __init__(self):
        self.latis = Dictionary()
        for word in self.latis.made:
            self.latis.find(word)
        self.names = []
        for line in (grids.HERE / "words/ideas.txt").read_text().splitlines():
            if line := line.split("#")[0].strip():
                name, _, says = line.partition(" : ")
                if name not in self.latis.words or not says or name in self.names:
                    raise Problem(f"ideas.txt: expected 'word : what it says', with a new word of the dictionary, not '{line}'")
                self.names.append(name)
        self.trees = []
        for name in self.names:
            tree = self.latis.parse(self.latis.words[name])
            self.trees += [(name, tree, 1), (f"not-{name}", (self.latis.turned[tree[0]], *tree[1:]), 1.5)]
        self.shortest = lru_cache(None)(self._shortest)
        self.seen = {}

    def fit(self, idea, tree, given):
        """What x and y have to be for an idea to say the same as a tree, or None."""
        if idea[0] in ("x", "y"):
            return {**given, idea[0]: tree} if given.get(idea[0], tree) == tree else None
        if idea[0] != tree[0]:
            return None
        if (n := grids.value(idea)) is not None:
            return given if n == grids.value(tree) else None
        for taken in (tree[1:], tree[:0:-1])[: 2 if tree[0] in grids.SWAPS else 1]:
            now = given
            for a, b in zip(idea[1:], taken):
                now = now if now is None else self.fit(a, b, now)
            if now is not None:
                return now
        return None

    def _shortest(self, tree):
        """How to say a tree in the fewest pieces: (how many, the text)."""
        if (n := grids.value(tree)) is not None:
            return 1, str(n)
        if len(tree) == 1:
            return 0, tree[0]
        inside = [self.shortest(t) for t in tree[1:]]
        ways = [(1 + sum(n for n, _ in inside), f"{tree[0]}({', '.join(text for _, text in inside)})")]
        for name, idea, cost in self.trees:
            if (given := self.fit(idea, tree, {})) is not None:
                (n, x), (m, y) = (self.shortest(given[p]) if p in given else (0, p) for p in "xy")
                ways.append((cost + n + m, name if (x, y) == ("x", "y") else f"{name}({x})" if y == "y" else f"{name}({x}, {y})"))
        return min(ways, key=lambda way: (way[0], len(way[1])))

    def made_of(self, word):
        """The ideas that a word comes down to, and the words in it that they can't say."""
        word = self.latis.same.get(word, word)
        if word in self.names:
            return {word}, set()
        if word not in self.seen:
            pieces, text = self.shortest(self.latis.parse(self.latis.words[word]))
            parts = [p for p in self.latis.parts(word) if p in self.latis.words]
            if parts and pieces > MOST:
                found = [self.made_of(p) for p in parts]
                self.seen[word] = set().union(*(a for a, _ in found)), set().union(*(b for _, b in found))
            else:
                self.seen[word] = {n for n in re.findall(r"[a-z]+", text) if n in self.names}, {word} if pieces > MOST else set()
        return self.seen[word]


def main(args):
    ideas = Ideas()
    if args[:1] == ["say"] and args[1:]:
        for word in args[1:]:
            name = ideas.latis.find(word)
            if name not in ideas.latis.words:
                raise Problem(f"there is no word '{word}'")
            print(f"{word} = {ideas.shortest(ideas.latis.parse(ideas.latis.words[name]))[1]}")
        return 0
    if args:
        print(__doc__.strip())
        return 1
    words = [w for w in ideas.latis.words if ideas.latis.topic.get(w) != "09-elements"]
    found = {w: ideas.made_of(w) for w in words}
    reached = sum(not missing for _, missing in found.values())
    used = Counter(i for some, _ in found.values() for i in some)
    print(f"{len(ideas.names)} ideas say {reached} of {len(words)} words ({reached / len(words):.1%}), not counting the elements")
    print("What they can't say yet, and how many words need it: " + ", ".join(f"{w} {n}" for w, n in Counter(m for _, some in found.values() for m in some).most_common(8)))
    print("Used most: " + ", ".join(f"{w} {n}" for w, n in used.most_common(8)))
    print("Used least: " + ", ".join(f"{w} {used[w]}" for w in sorted(ideas.names, key=used.get)[:8]))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Problem as problem:
        sys.exit(f"Problem: {problem}")
