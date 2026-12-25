#!/usr/bin/env python3
"""The atoms of Latis: what every word means exactly. How it's written is in glyphs.py.

  grids.py                 check every word in grids.txt, and the story in grids-story.txt
  grids.py show WORD       a word, its number and its opposite
  grids.py read NUMBER     a number back into atoms
  grids.py clash TEXT      whether a text contradicts itself: "young / stay old"
  grids.py count N         a number as a row of atoms
  grids.py read ATOMS...   whether a row of atoms can be read, and how
"""
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, count, product
from math import atan2, hypot
from pathlib import Path

import glyphs
from glyphs import Problem

HERE = Path(__file__).resolve().parent.parent  # the folder of the project
TABLE = HERE / "words/grids.txt"
STORY = HERE / "texts/grids-story.txt"
CLASHES = HERE / "texts/grids-clashes.txt"
LONGEST = 10
SWAPS = {"equal", "distinct", "union", "disjoint", "and", "or"}  # the order of what these take says nothing


CALLED = ("successor", "predecessor")  # they undo each other, so they say nothing, and here they mark a name

class Latis:
    def __init__(self, path=TABLE):
        self.takes, self.turned, self.says, self.words, self.atoms = {}, {}, {}, {}, []
        for number, line in enumerate(path.read_text().splitlines(), 1):
            line = line.split("#")[0].strip()
            if not line:
                continue
            try:
                self.add_atom(line) if line.startswith("atom ") else self.add_word(line)
            except Problem as problem:
                raise Problem(f"{path.name} line {number}: {problem}") from None

    def add_atom(self, line):
        match = re.fullmatch(r"atom (\S+) / (\S+) (\d) : (.+) / (.+)", line)
        if not match:
            raise Problem("expected 'atom name / opposite takes : meaning / meaning'")
        name, other, takes, says, says_other = match.groups()
        self.atoms.append((name, other))
        self.takes |= {name: int(takes), other: int(takes)}
        self.turned |= {name: other, other: name}
        self.says |= {name: says, other: says_other}

    def add_word(self, line):
        match = re.fullmatch(r"(\S+) = (.+) : (.+)", line)
        if not match:
            raise Problem("expected 'name = atoms : what they say'")
        name, row, says = match.groups()
        if name in self.words or name in self.takes:
            raise Problem(f"'{name}' is already taken")
        row = [atom for part in split(row, " ") for atom in self.piece(part)] if "(" in row else spell(row)
        self.parse(row)
        self.words[name], self.says[name] = row, says

    def parse(self, row):
        """A row of atoms as a tree. There is only one way to do it."""
        rest = list(row)

        def take(asker):
            if not rest:
                raise Problem(f"{asker} needs something more after it")
            atom = rest.pop(0)
            if atom not in self.takes:
                raise Problem(f"'{atom}' isn't an atom")
            return (atom, *(take(f"'{atom}'") for _ in range(self.takes[atom])))

        tree = take("a word")
        if rest:
            raise Problem(f"nothing takes '{' '.join(rest)}'")
        return tree

    def together(self, text):
        """The atoms of one or more words side by side."""
        rows = [self.about(part) if part not in self.takes else [part] for part in split(text, " ")]
        return [atom for i, row in enumerate(rows) for atom in ([] if i == len(rows) - 1 or text.split()[0] in self.takes else ["and"]) + row]

    def find(self, name):
        """The name that a word is kept under. The dictionary has more than one for some."""
        return name

    def meaning(self, row):
        """The tree, with whatever can swap places in a fixed order."""
        def settle(tree):
            if (n := value(tree)) is not None:
                return (str(n),)
            taken = [settle(t) for t in tree[1:]]
            return (tree[0], *(sorted(taken) if tree[0] in SWAPS else taken))

        return settle(self.parse(row))

    def about(self, text):
        """The atoms of a word in a sentence: cold, cold(exterior x), dog(y, x) or because(cold, hot(y))."""
        match = re.fullmatch(r"([^\s(),]+)(?:\((.+)\))?", text)
        if not match:
            raise Problem(f"can't read '{text}'")
        name, inside = match.groups()
        given = [[atom for part in split(some, " ") for atom in self.piece(part)] for some in split(inside, ",")] if inside else []
        for some in given:
            self.parse(some)
        if name == "called" and len(given) == 2:
            return self.called(*given)
        if name in self.takes:
            row = [name, *(atom for some in given for atom in some)]
            self.parse(row)
            return row
        if name not in self.words and is_number(name):
            return list(counted(int(name)))
        if name not in self.words:
            raise Problem(f"I don't know the word '{name}'")
        if len(given) > 2 and not any(value(t) == -1 for t in subtrees(self.parse(self.words[name]))):
            raise Problem(f"'{text}' can only say what x and y are")
        if missing := [slot for slot, _ in zip(("x", "y"), given) if slot not in self.words[name]]:
            raise Problem(f"'{name}' has no '{missing[0]}' to replace")
        return self.replace(self.words[name], given)

    def called(self, who, idea):
        """Someone's name, made from any idea: called(x, old). It doesn't say that they are old."""
        self.parse(idea)
        if who not in (["x"], ["y"]):
            raise Problem("only x or y can be called something")
        return ["equal", *who, *CALLED, *idea]

    def unnamed(self, row):
        """Who a row names and the idea in the name, or nothing if the row is an ordinary word."""
        return (row[1], list(row[4:])) if row[0] == "equal" and row[1:2] in (["x"], ["y"]) and tuple(row[2:4]) == CALLED else None

    def replace(self, row, given):
        """A row about something else: what to put for "x", for "y", and for the pointers after that, -1, -2 and so on."""
        instead = dict(zip(("x", "y", *range(-1, -20, -1)), given))

        def swap(tree):
            if (n := value(tree)) is not None:  # any other number points at nobody
                return instead.get(n) or flat(tree)
            return [tree[0], *(atom for t in tree[1:] for atom in swap(t))] if len(tree) > 1 else instead.get(tree[0], [tree[0]])

        return swap(self.parse(row))

    def piece(self, text):
        return [text] if text in self.takes else spell(text) if re.fullmatch(r"-?\d+", text) else self.about(text)

    # The position picks the prime, and the atom is its power. That is Goedel's
    # way to turn a row into one number that can only be read one way.

    def codes(self):
        return {name: i for i, name in enumerate([a for a, _ in self.atoms] + [b for _, b in self.atoms], 1)}

    def number(self, row):
        codes, out = self.codes(), 1
        for prime, atom in zip(primes(), row):
            out *= prime ** codes[atom]
        return out

    def from_number(self, n):
        names, row = {i: a for a, i in self.codes().items()}, []
        for prime in primes():
            if n < 2:
                break
            power = 0
            while n % prime == 0:
                n, power = n // prime, power + 1
            if power not in names:
                raise Problem("this isn't the number of a word")
            row.append(names[power])
        self.parse(row)
        return row


# Numbers: nothing is 0, "successor" adds one, "excess" doubles, and their opposites undo that.


@cache
def counted(n):
    """A whole number as the shortest row of atoms."""
    if n == 0:
        return ("distinct", "x", "x")
    if n % 2 == 0:
        return ("excess", *counted(n // 2))
    one_less, one_more = ("successor", n - 1), ("predecessor", n + 1)
    if abs(n) == 1:
        ways = [one_less if n > 0 else one_more]
    else:
        ways = [one_less, one_more] if n > 0 else [one_more, one_less]
    return min(((atom, *counted(rest)) for atom, rest in ways), key=len)


def value(tree):
    """The number that a tree is, or None if it isn't one."""
    if tree[0] == "distinct" and tree[1] == tree[2]:
        return Fraction(0)
    if tree[0] in ("successor", "predecessor", "excess", "deficit") and (n := value(tree[1])) is not None:
        return {"successor": n + 1, "predecessor": n - 1, "excess": n * 2, "deficit": n / 2}[tree[0]]
    return None


def reckon(head, inside):
    """What an atom does to numbers. An atom and its opposite undo each other."""
    a, b = inside[0], inside[-1]
    if head in ("union", "disjoint", "and"):
        return {"union": a + b, "disjoint": abs(a - b), "and": a * b}[head]
    if head == "or":
        return max(a, b) / min(a, b) if a > 0 and b > 0 else None
    return {"successor": a + 1, "predecessor": a - 1, "excess": a * 2, "deficit": a / 2}.get(head)


def amount(tree):
    """The number that a sum is: union(1, 1) is 2. Two numbers below zero are someone and someone, and not a sum."""
    if (n := value(tree)) is not None or len(tree) == 1:
        return n
    inside = [amount(t) for t in tree[1:]]
    if None in inside or len(inside) == 2 and all(value(t) is not None and value(t) < 0 for t in tree[1:]):
        return None
    return reckon(tree[0], [Fraction(n) for n in inside])


def subtrees(tree):
    return [tree, *(s for t in tree[1:] for s in subtrees(t))]


def flat(tree):
    return [tree[0], *(atom for t in tree[1:] for atom in flat(t))]


def split(text, at):
    """Split a text at commas or spaces, but not inside brackets."""
    parts, depth = [""], 0
    for letter in text:
        depth += (letter == "(") - (letter == ")")
        if letter == at and not depth:
            parts.append("")
        else:
            parts[-1] += letter
    if depth:
        raise Problem(f"the brackets in '{text}' don't match")
    return [part.strip() for part in parts if part.strip()]


def spell(text):
    return [atom for part in text.split() for atom in (counted(int(part)) if re.fullmatch(r"-?\d+", part) else [part])]


def primes():
    found = []
    for n in count(2):
        if all(n % p for p in found):
            found.append(n)
            yield n


def meant(latis, texts):
    """What the words of a sentence say, in no order: as their atoms."""
    return Counter(latis.meaning(latis.about(text) if type(text) is str else text) for text in texts)


SIGNS = {  # an exact meaning can be written too: each atom has a sign, and what it takes comes after it
    "x": "this", "y": "thing", "equal": "same", "distinct": "different", "union": "with", "disjoint": "without", "and": "and", "or": "or",
    "predecessor": "before>", "successor": "after>", "interior": "in", "exterior": "around", "excess": "more", "deficit": "less", "potential": "can", "actual": "is",
}


def signs_for(text, latis):
    """A word in atoms as signs: cold(exterior x) is "cold around this". Every sign takes a fixed number of things, so no brackets are needed."""
    def number(n):
        return [*(["less"] if n < 0 else []), *(glyphs.DIGITS[int(d)] for d in str(abs(n)))]

    def atoms(tree):
        if type(n := value(tree)) is int:
            return number(n)
        return [SIGNS[tree[0]], *(sign for t in tree[1:] for sign in atoms(t))]

    out = []
    for part in split(text, " "):
        name, _, inside = part.partition("(")
        if re.fullmatch(r"-?\d+", name):
            out += number(int(name))
        elif name in SIGNS:
            out.append(SIGNS[name])
        elif row := glyphs.signs().row(name):
            out += row
        else:  # a word that a proof made up on the way: its definition instead
            out += atoms(latis.parse(latis.about(part)))
            continue
        for some in split(inside[:-1], ",") if inside else []:
            out += signs_for(some, latis)
    return out


def story(latis):
    """The story as (English, words, their atoms, what they say)."""
    out = []
    for number, line in enumerate(STORY.read_text().splitlines(), 1):
        line = line.split("#")[0].strip()
        if not line:
            continue
        match = re.fullmatch(r"(.+?) = (.+?) : (.+)", line)
        try:
            if not match:
                raise Problem("expected 'English = words : what they say'")
            words = split(match[2], " ")
            out.append((match[1], words, [latis.about(word) for word in words], match[3]))
        except Problem as problem:
            raise Problem(f"{STORY.name} line {number}: {problem}") from None
    return out


# ---- Contradictions ----
#
# A sentence is one moment, and the next sentence is the next moment. "Predecessor
# x" is the same someone, one moment earlier. So things can change from sentence to
# sentence, unless a text says that they stayed the same.
#
# Everything a text says is taken as a fact: two things are the same or different,
# one or apart, or there is more or less of something than usual. What is the
# same can stand in for each other everywhere. A text contradicts itself if two
# facts then turn out to be opposites, or if two different numbers are the same.

STATES = {"equal", "distinct", "union", "disjoint", "and", "or", "excess", "deficit"}  # what these begin can be true


def shift(term, moments):
    """The same thing, some moments later or earlier."""
    if term[0] == "who":
        return ("who", term[1], term[2] + moments)
    return term if term[0] == "number" else (term[0], *(shift(t, moments) for t in term[1:]))


def term(tree, who, now):
    """What a tree points at, at a moment."""
    if "free" in who:  # in a proof there is no time, and only the axioms say what a number is
        return timeless(tree, who)
    if (n := amount(tree)) is not None:
        return ("number", n)
    if tree[0] in ("x", "y"):
        return ("who", who[tree[0]], now)
    if tree[0] in ("predecessor", "successor"):
        return shift(term(tree[1], who, now), 1 if tree[0] == "successor" else -1)
    if tree[0] in ("excess", "deficit") and tree[1][0] in ("predecessor", "successor") and value(tree[1]) is None:
        return (tree[0], (tree[1][0], term(tree[1][1], who, now)))  # how much came before it, not what
    inside = [term(t, who, now) for t in tree[1:]]
    if tree[0] == "union" and inside[0] == inside[1] and value(tree[1]) is None:
        return ("one", *inside)  # putting it together with itself does nothing, so this says that it is one
    return (tree[0], *(sorted(inside, key=str) if tree[0] in SWAPS else inside))


def timeless(tree, who):
    n = value(tree)
    if n is not None and n < 0:
        return ("who", str(n), 0)
    if n is not None and n.denominator == 1:
        out = ("number", 0)
        for _ in range(int(n)):
            out = ("successor", out)
        return out
    if len(tree) == 1:
        return ("who", tree[0], 0)
    return (who["free"].get(tree[0], tree[0]), *(timeless(t, who) for t in tree[1:]))


def facts(tree, who, now):
    """What a tree says is true."""
    head = tree[0]
    if value(tree) is not None:
        return [("distinct", *[term(tree[1], who, now)] * 2)] if head == "distinct" else []
    if head == "and":
        return facts(tree[1], who, now) + facts(tree[2], who, now)
    if head == "or":
        return [("or", facts(tree[1], who, now), facts(tree[2], who, now))]
    if head in ("predecessor", "successor") and tree[1][0] in STATES and "free" not in who:
        return facts(tree[1], who, now + (1 if head == "successor" else -1))  # it was so before, or will be after
    if head in ("equal", "distinct"):
        for first, second in (tree[1:], tree[:0:-1]):
            # because and although say that both happened, and if says that one brings the other
            if first[0] == "potential" and first[1][0] == "successor" and second[0] in ("actual", "potential"):
                cause, effect = first[1][1], second[1]
                if cause[0] in STATES and effect[0] in STATES and value(cause) is None and value(effect) is None:
                    link = [] if "free" in who else [(head, term(first, who, now), term(second, who, now))]
                    if second[0] == "actual":
                        return link + facts(cause, who, now) + facts(effect, who, now)
                    return link + ([("if", facts(cause, who, now), facts(effect, who, now))] if head == "equal" else [])
    if head in ("equal", "distinct") and value(tree[1]) == 0 and value(tree[2]) is None and tree[2][0] in ("excess", "deficit"):
        if head == "distinct":
            return facts(tree[2], who, now)
        return [(f"not {tree[2][0]}", term(tree[2], who, now)[1])]  # that there is more of it than usual, is nothing
    if head == "potential":
        return [("distinct", ("number", 0), term(tree, who, now))]
    if head in ("equal", "distinct") and "free" not in who:
        for one, other in (tree[1:], tree[:0:-1]):
            thing = other
            while thing[0] in ("exterior", "interior"):
                thing = thing[1]
            if one[0] == "interior" and other[0] != "interior" and thing[0] in who:  # one of the things in there: a house has a bedroom, and a kitchen too
                return [("distinct" if head == "equal" else "equal", ("number", 0), ("has", term(one[1], who, now), term(other, who, now)))]
            if one[0] == "interior" and value(one) is None and amount(other):  # how many are in it, and not what: three bedrooms
                return [(head, ("count", term(one[1], who, now)), term(other, who, now))]
    if head in ("equal", "distinct", "union", "disjoint"):
        return [(head, term(tree[1], who, now), term(tree[2], who, now))]
    return [term(tree, who, now)] if head in ("excess", "deficit") else []


TURNED = {"equal": "distinct", "distinct": "equal", "union": "disjoint", "disjoint": "union", "excess": "not excess", "deficit": "not deficit"}


def possible(plain):
    """Whether some plain facts can all be true together.

    A thing can be one or many, and "union" puts many together, whatever the
    order and however often. So everything is a set of parts, and "a is b"
    means: whoever has all parts of a has those of b too, and the other way
    round. Parts made in the same way from the same things are the same.
    """
    parts, rules, sides, known = {}, set(), set(), {}

    def of(t):
        """The parts of something, as bits."""
        if t == ("number", 0):
            return 0
        if t[0] == "union" and not any(p[0] == "number" and p[1] for p in t[1:]):
            return of(t[1]) | of(t[2])
        if t[0] == "interior" and t[1][0] == "union" and not any(p[0] == "number" for p in t[1][1:]):
            return of(("interior", t[1][1])) | of(("interior", t[1][2]))
        if t not in parts:
            parts[t] = 1 << len(parts)
            if t[0] not in ("who", "number"):
                for p in t[1:]:
                    sides.add(of(p))
        return parts[t]

    def whole(bits):
        if bits not in known:  # it stays the same until there is a new rule
            all_ = bits
            while True:
                more = all_
                for first, second in rules:
                    if first & more == first:
                        more |= second
                if more == all_:
                    break
                all_ = more
            known[bits] = all_
        return known[bits]

    def link(first, second):
        if whole(first) | second != whole(first):
            rules.add((first, second))
            known.clear()
            return True
        return False

    facts_ = [(f[0], *(of(p) for p in f[1:])) for f in plain]
    of(("number", 0))
    for f in facts_:
        if f[0] == "equal":
            sides.update(f[1:])
            link(f[1], f[2])
            link(f[2], f[1])
    going = True
    while going:
        going, made = False, {}
        for t, bit in list(parts.items()):
            if t[0] in ("who", "number"):
                continue
            made_of = [whole(of(p)) for p in t[1:]]
            key = (t[0], *(sorted(made_of) if t[0] in SWAPS else made_of))
            if key in made:
                going |= link(bit, made[key]) | link(made[key], bit)
            made[key] = bit
        insides = {of(t[1]): bit for t, bit in parts.items() if t[0] == "interior"}
        for one, bit in insides.items():
            for other, other_bit in insides.items():
                if whole(one) | other == whole(one):  # what is among it has its insides among its insides
                    going |= link(bit, other_bit)
            for side in list(sides):
                if side and whole(side) == whole(one):
                    pieces_ = [1 << i for i in range(len(parts)) if side >> i & 1]
                    within = [next((b for other, b in insides.items() if whole(other) == whole(p)), None) for p in pieces_]
                    if None not in within:
                        both_ways = 0
                        for b in within:
                            both_ways |= b
                        going |= link(both_ways, bit)  # with all of their insides, there is nothing left out
    held = {(f[0], *sorted(whole(p) for p in f[1:])) for f in facts_}
    claims = {(t[0], *sorted(whole(of(p)) for p in t[1:])): whole(bit) for t, bit in list(parts.items()) if t[0] not in ("who", "number")}
    for a, b in (("equal", "distinct"), ("one", "disjoint"), ("excess", "deficit")):
        if any(key[0] == a and claims.get((b, *key[1:])) == bit for key, bit in claims.items()):
            return False  # something would be its own opposite
    fixed = [whole(bit) for t, bit in parts.items() if t[0] == "number"] + [whole(0)]
    opposites = (("union", "disjoint"), ("excess", "deficit"), ("excess", "not excess"), ("deficit", "not deficit"))
    return len(set(fixed)) == len(fixed) and not any(f[0] == "distinct" and f[1] == f[2] or any(f[0] == a and (b, *f[1:]) in held for a, b in opposites) for f in held)


def fits(known):
    """Whether some facts can all be true together, also those that leave a choice."""
    plain = [f for f in known if f[0] not in ("or", "if")]
    choices = []
    for f in known:
        if f[0] == "or":
            choices.append([f[1], f[2]])
        elif f[0] == "if" and all(c[0] in TURNED for c in f[1]):
            choices.append([[(TURNED[c[0]], *c[1:])] for c in f[1]] + [f[2]])
    if not possible(plain):
        return False
    while choices:
        left, moved = [], False
        for ways in choices:
            open_ = [way for way in ways if possible(plain + [f for f in way if f[0] not in ("or", "if")])]
            if not open_:
                return False
            if len(open_) == 1:
                new = open_[0]
                plain += [f for f in new if f[0] not in ("or", "if")]
                left += [[f[1], f[2]] if f[0] == "or" else [[(TURNED[c[0]], *c[1:])] for c in f[1]] + [f[2]] for f in new if f[0] == "or" or f[0] == "if" and all(c[0] in TURNED for c in f[1])]
                moved = True
            else:
                left.append(open_)
        if not possible(plain):
            return False
        choices = left
        if choices and not moved:
            rest = [("ways", ways) for ways in choices[1:]]
            return any(fits_ways(plain + way, [w for _, w in rest]) for way in choices[0])
    return True


def fits_ways(known, ways):
    """The same, with choices of two or more ways left."""
    if not ways:
        return fits(known)
    return any(fits_ways(known + way, ways[1:]) for way in ways[0]) if fits(known) else False


def as_tuple(tree):
    return (tree[0], *(as_tuple(t) for t in tree[1:]))


def usual(some):
    """What a word with several parts says about how much there is of something: only that it's usual.

    An oak is big, but it can be small for an oak. An insect has six legs inside its number, and three insects are still three."""
    told = []
    for f in some:
        if f[0] in ("excess", "deficit", "not excess", "not deficit"):
            f = (f"usually {f[0]}", *f[1:])
        elif f[0] == "equal" and any(p[0] in ("excess", "deficit") for p in f[1:]):  # a banana is yellow, but it can be brown too
            f = ("usually equal", *f[1:])
        elif f[0] in ("equal", "distinct") and any(p[0] == "count" for p in f[1:]):
            f = (f[0], *(("usual count", *p[1:]) if p[0] == "count" else p for p in f[1:]))
        told.append(f)
    return told


def definite(latis):
    """The core words, about anyone: dead is never alive, and that isn't only usual."""
    if not getattr(latis, "definite", None):
        core = getattr(latis, "core", latis.words)
        ways = [("x", "y"), ("y", "x"), *((a, f"exterior {a}") for a in ("x", "y")), *((f"exterior {a}", b) for a in ("x", "y") for b in ("x", "y", f"exterior exterior {a}"))]
        latis.definite = {tuple(latis.replace(latis.words[word], [x.split(), y.split()])) for word in core for x, y in ways}
    return latis.definite


def clash(latis, sentences, times=None):
    """The first words that can't be true together, as (sentence, word) numbers, or None. Sentences are lists of rows.

    Every sentence is a moment later than the one before, unless "times" says when each of them is."""
    who, said, ends = {"x": "x", "y": "y"}, [], [0]

    def fitting(some):
        return fits([f for _, facts_ in some for f in facts_])

    def first():
        """The words of the first sentence that doesn't fit what came before it, with only what's needed.

        If everything fits together, so does every part of it, so one look at the whole is mostly enough."""
        if fitting(said):
            return None
        good, bad = 0, len(ends) - 1  # so the first bad one can be found by halves
        while bad - good > 1:
            half = (good + bad) // 2
            good, bad = (half, bad) if fitting(said[:ends[half]]) else (good, half)
        guilty, step = said[:ends[bad]], max(1, ends[bad] // 2)
        while True:  # leave out everything that isn't needed, in big pieces first
            k = 0
            while k < len(guilty):
                fewer = guilty[:k] + guilty[k + step:]
                if fitting(fewer):
                    k += step
                else:
                    guilty = fewer
            if step == 1:
                return [place for place, _ in guilty]
            step //= 2

    exact = definite(latis)
    for here, rows in enumerate(sentences):
        now = times[here] if times else here
        trees, named = [(i, latis.parse(row)) for i, row in enumerate(rows) if not latis.unnamed(list(row))], {}  # a given name claims nothing
        for i, tree in trees:
            # "equal x 2" says who it is, from now on
            if tree[0] == "equal" and tree[1][0] in who and (n := amount(tree[2])) is not None:
                if named.setdefault(tree[1][0], (n, i))[0] != n:
                    return first() or [(here, named[tree[1][0]][1]), (here, i)]
        for i, tree in trees:  # without a number, who says or hears this is enough
            for p in who:
                for n, side in (("I", ("exterior", (p,))), ("you", ("successor", ("interior", (p,))))):
                    if tree[0] == "equal" and as_tuple(tree[1]) == side and value(tree[2]) == -1:
                        named.setdefault(p, (n, i))
        who |= {pointer: n for pointer, (n, _) in named.items()}
        names = {i for _, i in named.values()}
        for i, tree in trees:
            if tree[0] == "distinct" and tree[1][0] in who and value(tree) is None and value(tree[2]) == who[tree[1][0]] is not None:
                return first() or [(here, j) for j in sorted({i, *(j for n, j in named.values() if n == who[tree[1][0]])})]
        said += [((here, i), usual(facts(tree, who, now)) if tree[0] == "and" and tuple(rows[i]) not in exact else facts(tree, who, now)) for i, tree in trees if i not in names and not (tree[0] == "equal" and tree[1][0] in who and value(tree[2]) is not None)]
        ends.append(len(said))
    return first()


def text_of(latis, text):
    """Sentences from one line: young / stay old"""
    words = [split(sentence, " ") for sentence in text.split("/")]
    return words, [[latis.about(word) for word in some] for some in words]


# ---- Checking ----


def check(latis):
    wrong, same = [], defaultdict(list)
    for name, row in latis.words.items():
        same[latis.meaning(row)].append(name)
        if latis.from_number(latis.number(row)) != row:
            wrong.append(f"{name} doesn't survive being a number")
    lines = story(latis)
    text = [rows for _, _, rows, _ in lines]
    if places := clash(latis, text):
        wrong.append("the story contradicts itself: " + ", ".join(f"{lines[s][1][w]} (sentence {s + 1})" for s, w in places))
    tried = 0
    for line in CLASHES.read_text().splitlines():
        if line := line.split("#")[0].strip():
            verdict, _, example = line.partition(": ")
            if verdict not in ("clash", "fine"):
                raise Problem(f"{CLASHES.name}: expected 'clash: ...' or 'fine: ...', not '{line}'")
            tried += 1
            if (clash(latis, text_of(latis, example)[1]) is not None) != (verdict == "clash"):
                wrong.append(f"'{example}' should be {verdict}")
    for n in range(-1000, 1001):
        if value(latis.parse(counted(n))) != n:
            wrong.append(f"{n} doesn't read back as a number")
    wrong += [f"{' and '.join(names)} mean the same" for names in same.values() if len(names) > 1]
    print(f"{len(latis.words)} words from {len(latis.atoms)} atoms and their opposites")
    print(f"More than {LONGEST} atoms: {', '.join(n for n, row in latis.words.items() if len(row) > LONGEST) or 'none'}")
    print(f"The story doesn't contradict itself, and {tried} short texts get the right verdict" if not wrong else "Something is wrong, see below")
    used = {atom for rows in [latis.words.values(), *text] for row in rows for atom in row}
    print(f"Atoms that nothing uses: {', '.join(a for pair in latis.atoms for a in pair if a not in used) or 'none'}")
    for problem in wrong[:20]:
        print(f"WRONG: {problem}")
    print("Every word reads back from its number." if not wrong else f"{len(wrong)} problems")
    return 1 if wrong else 0


def show(latis, name):
    if name not in latis.says:
        raise Problem(f"I don't know '{name}'")
    print(f"{name}: {latis.says[name]}")
    if name not in latis.words:
        return
    row = latis.words[name]
    print(f"  atoms:       {' '.join(row)}")
    print(f"  number:      {latis.number(row)}")
    opposite = latis.meaning([latis.turned[row[0]], *row[1:]])
    print(f"  with its first atom turned around: {next((w for w, r in latis.words.items() if latis.meaning(r) == opposite), 'no name yet')}")


def read(latis, *given):
    row = latis.from_number(int(given[0])) if len(given) == 1 and given[0].isdecimal() else list(given)
    meaning, tree = latis.meaning(row), latis.parse(row)

    def brackets(node):
        return node[0] + (f"({', '.join(map(brackets, node[1:]))})" if len(node) > 1 else "")

    print(" ".join(row))
    print(f"  reads as {brackets(tree)}")
    print(f"  word:    {next((w for w, r in latis.words.items() if latis.meaning(r) == meaning), 'no name yet')}")


def main(args):
    latis = Latis()
    if not args:
        return check(latis)
    if len(args) == 2 and args[0] == "count" and re.fullmatch(r"-?\d+", args[1]):
        row = counted(int(args[1]))
        return print(f"{args[1]}: {' '.join(row)}  ({len(row)} atoms)")
    if len(args) == 2 and args[0] == "clash":
        words, sentences = text_of(latis, args[1])
        places = clash(latis, sentences)
        if places is None:
            return print("no contradiction")
        print("these can't all be true: " + ", ".join(f"{words[s][w]} (sentence {s + 1})" for s, w in places))
        return 1
    if len(args) == 2 and args[0] == "show":
        return show(latis, args[1])
    if len(args) > 1 and args[0] == "read":
        return read(latis, *args[1:])
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    if hasattr(sys, "set_int_max_str_digits"):  # older versions have no limit
        sys.set_int_max_str_digits(0)
    try:
        sys.exit(main(sys.argv[1:]) or 0)
    except Problem as problem:
        print(f"Problem: {problem}", file=sys.stderr)
        sys.exit(2)
