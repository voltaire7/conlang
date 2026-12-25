#!/usr/bin/env python3
"""What the lines of Latis say, and what follows from them. This is the whole foundation.

  lines.py "1-2 2-6 5-8 4-5 5-6"    what a shape says, whether it's a word or not
  lines.py wolf less egg            what a row of signs says

Four kinds of line, and right is later:

  level       the left one goes on as the right one: the same thing, later
  upright     the lower one is in the upper one
  slant /     the left one goes into the right one
  slant \\     the right one comes out of the left one

Points of neighbouring glyphs that face each other are the same thing. In a law, what stands
below follows from what stands above, always. Nothing below means never. There are two rules
for a proof: write what the drawing already shows, and use a law.
"""
import sys
from functools import cache

import glyphs

LEVEL, IN, INTO, OUT = "goes on as", "is in", "goes into", "comes out of"


def kind(line):
    (x, y), (u, v) = sorted(line)
    return LEVEL if y == v else IN if x == u else INTO if y > v else OUT


@cache
def claim(line):
    """What a line claims: (kind, who, about whom). The y of a point grows downwards."""
    a, b = sorted(line)
    what = kind(line)
    return (what, b, a) if what in (IN, OUT) else (what, a, b)


# ---- Drawings as things, and what is between them ----


class Net:
    """The things in a drawing, and what the lines claim about them. The things at its two ends are known by place."""

    def __init__(self, rows=()):
        self.facts, self.ends, self.n = {}, {}, 0
        for row in rows:
            self.add(row)

    def copy(self):
        new = Net()
        new.facts, new.ends, new.n = {k: set(v) for k, v in self.facts.items()}, dict(self.ends), self.n
        return new

    def add(self, row, ends=None):
        """Draws a row of shapes. Where its ends are known already, it's about the same things. Gives the thing at every point."""
        ends, before, all_ = self.ends if ends is None else ends, {}, []
        for i, shape in enumerate(row):
            here = {}
            for x, y in sorted({p for line in shape for p in line}):
                side = "left" if x == 0 and i == 0 else "right" if x == 2 and i == len(row) - 1 else None
                if x == 0 and y in before:
                    here[x, y] = before[y]
                elif side and (side, y) in ends:
                    here[x, y] = ends[side, y]
                else:
                    self.n += 1
                    here[x, y] = self.n
                    if side:
                        ends[side, y] = self.n
            for line in shape:
                what, a, b = claim(line)
                self.facts.setdefault(what, set()).add((here[a], here[b]))
            before = {y: thing for (x, y), thing in here.items() if x == 2}
            all_.append(here)
        self.last = all_
        return self


def fits(small, big):
    """Every way to lay one drawing over another."""
    todo = [(what, a, b) for what, some in small.facts.items() for a, b in some]
    out, into = {}, {}
    for what, some in big.facts.items():
        for a, b in some:
            out.setdefault((what, a), []).append(b)
            into.setdefault((what, b), []).append(a)

    def go(done, left):
        if not left:
            yield done
            return
        i = max(range(len(left)), key=lambda i: (left[i][1] in done) + (left[i][2] in done))
        (what, a, b), rest = left[i], left[:i] + left[i + 1:]
        if a in done and b in done:
            if (done[a], done[b]) in big.facts.get(what, ()):
                yield from go(done, rest)
        elif a in done:
            for y in out.get((what, done[a]), ()):
                yield from go({**done, b: y}, rest)
        elif b in done:
            for x in into.get((what, done[b]), ()):
                yield from go({**done, a: x}, rest)
        else:
            for x, y in big.facts.get(what, ()):
                yield from go({**done, a: x, b: y}, rest)

    return go, todo


def shows(big, row):
    """The first rule of proof: the drawing already shows this row between its ends."""
    small = Net([row])
    go, todo = fits(small, big)
    return next(go({thing: big.ends[place] for place, thing in small.ends.items() if place in big.ends}, todo), None) is not None


def places(law, big):
    """Everywhere in a drawing that the upper rows of a law fit, as the things at its ends."""
    small, seen = Net(law[0]), set()
    go, todo = fits(small, big)
    for where in go({}, todo):
        ends = {place: where[thing] for place, thing in small.ends.items()}
        if (key := frozenset(ends.items())) not in seen:
            seen.add(key)
            yield ends


def allows(law, rows, new):
    """The second rule: whether a law gives these new rows, one for each of its lower rows."""
    if len(new) != len(law[1]):
        return False
    big = Net(rows)
    return any(all(shows(big.copy().add(low, dict(ends)), row) for low, row in zip(law[1], new)) for ends in places(law, big))


def impossible(rows, laws, rounds=5):
    """Uses the laws everywhere, by itself. True if every case ends in "never", False if a world is left in which all laws hold, None if it takes too long."""
    def go(big, rounds):
        while rounds > 0:
            todo = []
            for law in laws:
                for ends in places(law, big):
                    view = big.copy()
                    view.ends = ends
                    if not law[1]:
                        return True
                    if not any(shows(view, row) for row in law[1]):
                        todo.append((law, ends))
            if not todo:
                return False
            for law, ends in todo:
                if len(law[1]) == 1:
                    big = big.copy().add(law[1][0], dict(ends))
            if cases := [one for one in todo if len(one[0][1]) > 1]:
                law, ends = min(cases, key=lambda one: max(one[1].values()))  # the oldest things first
                found = [go(big.copy().add(row, dict(ends)), rounds - 1) for row in law[1]]
                return False if False in found else None if None in found else True
            rounds -= 1
        return None

    return go(Net(rows), rounds)


# ---- In words ----


def tell(shapes, left="", right="", brief=False):
    """What the lines of some neighbouring glyphs say: a list of short sentences, with nothing added.

    left and right are what stands on the two sides. If it's one thing that goes through, it's "it".
    In brief, it leaves out what only is in something, or has something in it: that's true of nearly everything."""
    net = Net()
    net.add(shapes)
    before = {b: a for a, b in net.facts.get(LEVEL, ())}

    def first(thing):
        while thing in before:
            thing = before[thing]
        return thing

    ends = [first(net.ends[side, 1]) if (side, 1) in net.ends else None for side in ("left", "right")]
    if ends[0] and ends[0] == ends[1]:
        name = {ends[0]: left or "it"}
    else:
        name = {thing: some for thing, some in zip(ends, (left or "the left one", right or "the right one")) if thing}
    main, lasts = set(name), {first(thing) for thing in before}
    facts = sorted({(first(a), what, first(b)) for what, some in net.facts.items() if what != LEVEL for a, b in some}, key=lambda one: (one[1] == IN, one))
    out, done, some_names = [], set(), iter(["something", "something else", "a third thing", "a fourth thing", "a fifth thing", "a sixth thing", *(f"another thing ({n})" for n in range(7, 99))])

    def call(thing):
        if thing not in name:
            name[thing] = next(some_names)
        return name[thing]

    # first what touches the named things, then the rest
    others = []
    for near in (True, False):
        for a, _, b in facts:
            for thing in (a, b):
                if thing not in main and thing not in others and (not near or a in main or b in main):
                    others.append(thing)
    for thing in others:
        mine = [fact for fact in facts if fact not in done and thing in (fact[0], fact[2])]
        done.update(mine)
        if brief and len(mine) == 1 and mine[0][1] == IN:
            continue
        does = [f"{what} {call(b)}" for a, what, b in mine if a == thing]
        met = [(call(a), what) for a, what, b in mine if b == thing]
        if thing in lasts and thing not in main:
            does.insert(1 if len(does) > 1 else len(does), "goes on")
        this = call(thing)
        again = {"something": "it", "something else": "that"}.get(this, this) if "it" not in name.values() else "that" if this == "something" else this
        if met and does in ([], ["goes on"]):
            who, what = met.pop(0)
            text = f"{who} {what} {this}{' that goes on' if does else ''}"
        elif does:
            text = f"{this} {', '.join(does[:-1])}{' and ' if does[1:] else ''}{does[-1]}"
        else:
            continue
        out.append(text + "".join(f", and {who} {what} {again}" for who, what in met))
    out += [f"{call(a)} {what} {call(b)}" for a, what, b in facts if (a, what, b) not in done]
    return [one[:1].upper() + one[1:] + "." for one in out]


def main(args):
    if not args:
        print(__doc__.strip())
        return 2
    text = " ".join(args)
    if "-" in text and text[0].isdigit() and text[1:2] == "-":
        shape = glyphs.shape_of(text)
        if wrong := glyphs.broken(shape):
            raise glyphs.Problem(f"that's no glyph: it {', and '.join(wrong)}")
        print(glyphs.about(shape))
        return 0
    row = glyphs.unwritten(text)
    print(" ".join(glyphs.told(row)))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except glyphs.Problem as problem:
        sys.exit(f"Problem: {problem}")
