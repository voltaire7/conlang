#!/usr/bin/env python3
"""The big dictionary of Latis. Its words are made from other words, and all of them from the atoms.

  dictionary.py              check every word in dictionary/
  dictionary.py show WORD    a word, its building blocks, what it means, and its atoms
  dictionary.py uses WORD    the words that are made from it
  dictionary.py draw WORD... draw some words (dictionary.svg)
"""
import re
import sys
from collections import Counter, defaultdict

import grids
from grids import HERE, INK, Problem, clash, split

FOLDER = HERE / "dictionary"
MOST = 60  # atoms in a word


class Dictionary(grids.Latis):
    """Words may use each other in any order, but never in a circle."""

    def __init__(self, folder=FOLDER):
        super().__init__()
        self.core, self.made, self.same, self.topic, self.open = set(self.words), {}, {}, {}, []
        for path in sorted(folder.glob("*.txt")):
            for number, line in enumerate(path.read_text().splitlines(), 1):
                if line := line.split("#")[0].strip():
                    try:
                        self.read(line, path.stem)
                    except Problem as problem:
                        raise Problem(f"{path.name} line {number}: {problem}") from None
        for name in self.same:  # another name for another name
            seen = {name}
            while (other := self.same.get(self.same[name], self.same[name])) != self.same[name] and other not in seen:
                seen.add(other)
                self.same[name] = other

    def read(self, line, topic):
        names, _, made = line.partition(" = ")
        first, *others = [name.strip() for name in names.split(",")]
        for name in (first, *others):
            if not re.fullmatch(r"[A-Za-z][a-z'-]*", name) or not made:
                raise Problem("expected 'name, same, same = words'")
            if name in self.made or name in self.same or name in self.words or name in self.takes or name == "called":
                raise Problem(f"'{name}' is already taken")
        self.topic[first] = topic
        if re.fullmatch(r"[A-Za-z][a-z'-]*", made) and made not in self.takes:
            self.same |= {name: made for name in (first, *others)}  # another name for a word
        else:
            self.made[first] = made
            self.same |= {name: first for name in others}

    def find(self, name):
        """The atoms of a word."""
        name = self.same.get(name, name)
        if name not in self.words and name in self.made:
            if name in self.open:
                raise Problem(f"goes in a circle: {' -> '.join([*self.open[self.open.index(name):], name])}")
            self.open.append(name)
            try:
                self.words[name] = self.together(self.made[name])
            finally:
                self.open.pop()
            self.says[name] = self.made[name]
        return name

    def together(self, text):
        """Words side by side are all true, so they are put together with "and", and nothing is said twice."""
        rest, trees = [atom for part in split(text, " ") for atom in self.piece(part)], []
        while rest:
            open_, n = 1, 0
            while open_:
                if n == len(rest):
                    raise Problem(f"'{text}' stops too early")
                if rest[n] not in self.takes:
                    raise Problem(f"'{rest[n]}' isn't an atom")
                open_ += self.takes[rest[n]] - 1
                n += 1
            if rest[0] == "and" and not counts(self.parse(rest[:n])):  # its two halves are said side by side too
                rest = rest[1:]
                continue
            if rest[:n] not in trees:
                trees.append(rest[:n])
            rest = rest[n:]
        out = trees.pop()
        while trees:
            out = ["and", *trees.pop(), *out]
        return out

    def turn(self, tree):
        """What is true when a claim isn't. When not both are true, one of them isn't.

        Things are equal or distinct, so there the opposite will do. But what isn't
        more than usual need not be less: there, what was claimed is nothing."""
        head = tree[0]
        if grids.value(tree) is not None or len(tree) == 1:
            return ["exterior", *grids.flat(tree)]  # everything that it is not
        if head in ("and", "or"):
            return [self.turned[head], *(atom for t in tree[1:] for atom in self.turn(t))]
        if head in ("predecessor", "successor"):
            return [head, *self.turn(tree[1])]
        if head in ("potential", "actual", "interior", "exterior"):
            return ["distinct", *grids.flat(tree), *grids.flat(tree[1])] if head == "actual" else ["equal", *NOTHING, *grids.flat(tree)]
        if head in ("excess", "deficit"):
            return ["equal", *NOTHING, *grids.flat(tree)]
        if head in ("equal", "distinct") and grids.flat(tree[1]) == NOTHING and tree[2][0] in ("excess", "deficit", "potential", "interior", "exterior"):
            return grids.flat(tree[2]) if head == "equal" else ["equal", *grids.flat(tree)[1:]]  # not not old
        return [self.turned[head], *grids.flat(tree)[1:]]

    def about(self, text):
        match = re.fullmatch(r"([^\s(),]+)(?:\((.+)\))?", text)
        if not match:
            raise Problem(f"can't read '{text}'")
        name, inside = match.groups()
        texts = split(inside, ",") if inside else []
        given = [self.together(some) for some in texts if some != "_"]
        if texts[1:] == ["_"]:  # nobody said who, so it's something around it: child(x, _)
            given.append(["exterior", *given[0]])
        if name == "not" and len(given) == 1:
            return self.turn(self.parse(given[0]))
        if name == "called" and len(texts) == 2 and "_" not in texts:
            return self.called(*given)
        if name in self.takes:
            if given and len(given) != self.takes[name]:
                raise Problem(f"'{name}' takes {self.takes[name]}, not {len(given)}")
            return [name, *(atom for some in given for atom in some)]
        name = self.find(name)
        if name not in self.words:
            raise Problem(f"there is no word '{name}'")
        for slot, _ in zip(("x", "y"), given):
            if slot not in self.words[name] and [slot] != given["xy".index(slot)]:
                raise Problem(f"'{name}' has no {slot} to replace")
        return self.replace(self.words[name], given) if given else self.words[name]

    def parts(self, name):
        """The words that a word is made from."""
        return [self.same.get(w, w) for w in re.findall(r"[A-Za-z][a-z'-]*", self.made.get(name, "")) if w not in self.takes]


NOTHING = ["distinct", "x", "x"]


def counts(tree):
    """Whether something is a number or names something, so that "and" multiplies it. 5 and 5 isn't 5."""
    if len(tree) == 1 or tree[0] in ("interior", "exterior") or grids.amount(tree) is not None:
        return True
    if tree[0] in ("union", "disjoint"):
        return any(grids.amount(t) for t in tree[1:])
    return tree[0] == "and" and any(counts(t) for t in tree[1:])


def check(latis):
    wrong, meanings, used, glyphs = [], defaultdict(list), Counter(), 0
    for name in latis.made:
        try:
            latis.find(name)
        except Problem as problem:
            wrong.append(f"{latis.topic[name]}: {name} = {latis.made[name]}: {problem}")
    for name, other in latis.same.items():
        if latis.same.get(other, other) not in latis.words:
            wrong.append(f"{name} is another name for '{other}', which isn't a word")
    for name, row in latis.words.items():
        meanings[latis.meaning(row)].append(name)
        used.update(set(row))
        for tree in grids.subtrees(latis.parse(row)):
            if tree[0] in ("and", "or") and any(said[0] in ("x", "y", "interior", "exterior") for said in tree[1:]):
                wrong.append(f"{name} names something where it should say something")
        if len(row) > MOST:
            wrong.append(f"{name} has {len(row)} atoms")
            continue
        if name != "nothing" and clash(latis, [[row]]) is not None:  # nothing is what contradicts itself
            wrong.append(f"{name} contradicts itself")
        if name in latis.made and name not in latis.spelling:
            wrong.append(f"{name} has no spelling in {grids.SPELLING.name}")
        word = grids.write(latis, name)
        glyphs += len(grids.drawn(latis.spelling[name])) if name in latis.spelling else 0
        wrong += [f"{name} {rule}" for shape in set(word) if shape for rule in grids.broken(shape)]
        if not grids.reads_back(latis, name):
            wrong.append(f"{name} can't be read back from its lines")
    wrong += [f"{name} has a spelling, but it isn't a word" for name in latis.spelling if name not in latis.words]
    twins = [names for names in meanings.values() if len(names) > 1]
    wrong += [f"{' and '.join(names)} mean the same" for names in twins]
    sizes = sorted(len(row) for row in latis.words.values())
    print(f"{len(latis.words)} words, and {len(latis.same)} other names for them")
    print(f"Glyphs in a word: {glyphs / len(latis.spelling):.2f} on average")
    print(f"Atoms in a word: {sizes[len(sizes) // 2]} in the middle, {sizes[-1]} at most ({max(latis.words, key=lambda n: len(latis.words[n]))})")
    print("How many words use each atom: " + ", ".join(f"{a} {used[a]}" for a in latis.takes))
    for problem, times in Counter(re.sub(r"^.* = .*?: (?=there is|goes|'|expected|I )", "", problem) for problem in wrong).most_common(60):
        print(f"WRONG{f' ({times} times)' if times > 1 else ''}: {problem}")
    print("Every word unfolds into atoms without a circle, and every glyph follows the rules." if not wrong else f"{len(wrong)} problems")
    return 1 if wrong else 0


def main(args):
    latis = Dictionary()
    if not args:
        return check(latis)
    if args[0] in ("show", "uses") and len(args) == 2:
        name = latis.find(args[1])
        if name not in latis.words:
            raise Problem(f"there is no word '{args[1]}'")
        others = [n for n, w in latis.same.items() if latis.same.get(w, w) == name]
        if args[0] == "uses":
            print(", ".join(w for w in latis.made if name in latis.parts(w)) or "no other word")
            return 0
        print(f"{name}{' (also ' + ', '.join(others) + ')' if others else ''}\n  blocks:  {' '.join(latis.spelling.get(name, ['none of its own']))}\n  made of: {latis.says[name]}\n  atoms:   {' '.join(latis.words[name])}")
        return 0
    if args[0] == "draw" and len(args) > 1:
        out, step = [], 12
        put, text = grids.pen(out)
        rows = [(n, grids.drawn(latis.spelling[latis.find(n)])) for n in args[1:]]
        wide = max(len(word) for _, word in rows) * 36 + 72
        for i, (name, word) in enumerate(rows):
            for j, shape in enumerate(word):
                put(48 + j * 36, 48 + i * 60, step, shape)
            text(wide, 48 + i * 60 + 11, name, 17, INK)
            text(wide, 48 + i * 60 + 29, latis.says[latis.find(name)], 12)
        grids.page("dictionary.svg", out, wide + 640, 48 + len(rows) * 60 + 12)
        return 0
    print(__doc__.strip())
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Problem as problem:
        sys.exit(f"Problem: {problem}")
