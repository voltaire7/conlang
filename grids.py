#!/usr/bin/env python3
"""Latis on 3 by 3 grids: a glyph fills a grid and holds two building blocks, and a word is a row of them.

  grids.py                 check every word in grids.txt, and the story in grids-story.txt
  grids.py show WORD       a word, its number and its opposite
  grids.py read NUMBER     a number back into atoms
  grids.py clash TEXT      whether a text contradicts itself: "young / stay old"
  grids.py count N         a number as a row of atoms
  grids.py read ATOMS...   whether a row of atoms can be read, and how
  grids.py draw            draw all building blocks and the punctuation (grids.svg),
                           and the story (grids-story.svg)
"""
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, count, product
from math import atan2, hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE / "grids.txt"
STORY = HERE / "grids-story.txt"
CLASHES = HERE / "grids-clashes.txt"
LONGEST = 10
SWAPS = {"equal", "distinct", "union", "disjoint", "and", "or"}  # the order of what these take says nothing


class Problem(Exception):
    pass

CALLED = ("successor", "predecessor")  # they undo each other, so they say nothing, and here they mark a name

class Latis:
    def __init__(self, path=TABLE):
        self.takes, self.turned, self.says, self.words, self.atoms, self.spelling = {}, {}, {}, {}, [], spellings()
        self.spelt = {}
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

    def stems(self):
        """The word for each spelling."""
        if not self.spelt:
            self.spelt = {spelt: name for name, spelt in self.spelling.items()}
            self.spelt |= {(ATOMS.get(name, name),): name for name in ("equal", "distinct", "union", "disjoint", "and", "or", "called")}
        return self.spelt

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


# ---- Glyphs: the rules in AGENTS.md make every shape, and nothing is drawn by hand ----
#
# A grid is 3 by 3 points. Its upper half, with the lines that touch the top row,
# is one block, and its lower half is another one, upside down. What is left is
# the bar: up to two lines along the middle.
#
# There are 155 halves, and blocks.txt says what they mean. A half and its mirror
# image are partners. Two halves mean nothing. One of the two fits under any
# other, so a block can always stand alone.
#
# Some pairs of halves can be drawn with more than one bar. The least one says
# nothing more. At the end of a word, the next one adds "someone", and the last one
# "part".

BLOCKS = HERE / "blocks.txt"
SPELLING = HERE / "spelling.txt"
WIDTH = 13  # cells in a row of text
INK, SOFT, PAPER = "#5dff62", "#3f8f49", "#000000"
POINTS = list(product(range(3), repeat=2))
LINES = [(a, b) for a, b in combinations(POINTS, 2) if max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1]
BARS = [((0, 1), (1, 1)), ((1, 1), (2, 1))]


def meeting(shape):
    """The lines that meet at each point, as directions away from it."""
    out = defaultdict(list)
    for a, b in shape:
        out[a].append((b[0] - a[0], b[1] - a[1]))
        out[b].append((a[0] - b[0], a[1] - b[1]))
    return out


def pieces(shape):
    rest, out = list(shape), 0
    while rest:
        out += 1
        joined = set(rest.pop())
        while near := [a for a in rest if joined & set(a)]:
            joined |= {p for a in near for p in a}
            rest = [a for a in rest if a not in near]
    return out


def sharp(shape):
    """How many corners are narrower than a right angle."""
    return sum(a[0] * b[0] + a[1] * b[1] > 0 for ways in meeting(shape).values() for a, b in combinations(ways, 2))


def broken(shape):
    """The rules in AGENTS.md that a shape breaks."""
    out, points = [], meeting(shape)
    middles = [(a[0] + b[0], a[1] + b[1]) for a, b in shape]
    if pieces(shape) != 1:
        out.append("isn't joined up")
    if len(set(middles)) < len(middles):
        out.append("has lines that cross")
    if any({p[k] for p in points} != {0, 1, 2} for k in (0, 1)):
        out.append("doesn't fill the grid")
    if not 3 <= len(shape) <= 8 or not set(shape) <= set(LINES):
        out.append("doesn't have 3 to 8 lines between neighbours")
    if len(shape) - len(points) + pieces(shape) != 0:
        out.append("has a closed loop")
    if any(len(ways) > 3 for ways in points.values()):
        out.append("has more than 3 lines at a point")
    if sharp(shape) > 2:
        out.append("has more than 2 sharp corners")
    return out


@cache
def shapes():
    """Every shape the rules allow."""
    found = []
    crossed = {a: {b for b in LINES if b != a and all(a[0][k] + a[1][k] == b[0][k] + b[1][k] for k in (0, 1))} for a in LINES}

    def grow(start, lines, group):
        if len(lines) >= 3 and len({p for line in lines for p in line}) == len(lines) + 1:  # joined up
            shape = frozenset(lines)
            if not broken(shape):
                found.append(shape)
        if len(lines) == 8:
            return
        for i in range(start, len(LINES)):
            a, b = LINES[i]
            if group[a] == group[b] or crossed[LINES[i]] & set(lines):  # a loop, or a crossing
                continue
            new = [*lines, LINES[i]]
            if max(sum(p in some for some in new) for p in (a, b)) > 3 or sharp(new) > 2:
                continue
            grow(i + 1, new, {p: group[a] if g == group[b] else g for p, g in group.items()})

    grow(0, [], {p: p for p in POINTS})
    return found


def moved(half, move):
    return frozenset(tuple(sorted(map(move, line))) for line in half)


def mirrored(half):
    return moved(half, lambda p: (2 - p[0], p[1]))


def halves(shape):
    """The upper half, and the lower one turned up."""
    upper, lower = (frozenset(line for line in shape if row in (line[0][1], line[1][1])) for row in (0, 2))
    return upper, moved(lower, lambda p: (p[0], 2 - p[1]))


@cache
def pairs():
    """The shapes for each two halves, the one with the least bar first."""
    found = defaultdict(list)
    for shape in shapes():
        found[halves(shape)].append(shape)
    return {key: sorted(some, key=lambda shape: (len(shape), [bar not in shape for bar in BARS])) for key, some in found.items()}


@cache
def slots():
    """The halves in a fixed order: those that mean nothing, mirror images in twos, and those that are their own mirror image."""
    partners = Counter(upper for upper, _ in pairs())
    ways = {half: {lower for upper, lower in pairs() if upper == half} for half in partners}
    order = sorted(partners, key=lambda half: (-partners[half], sorted(half)))
    alone = [half for half in order if mirrored(half) == half]
    empty = next(two for two in combinations(alone, 2) if ways[two[0]] | ways[two[1]] == set(order))
    twos = [(half, mirrored(half)) for half in order if sorted(half) < sorted(mirrored(half))]
    return empty, twos, [half for half in alone if half not in empty]


EMPTY = ""


@cache
def spellings():
    """The blocks of every word, from spelling.txt."""
    lines = (line.split("#")[0].strip().partition(" = ") for line in SPELLING.read_text().splitlines())
    return {name: tuple(some.split()) for name, _, some in lines if some}


class Blocks:
    """What the halves mean. Their places in blocks.txt give them their shapes."""

    def __init__(self, path=BLOCKS):
        self.half, self.says, self.partner, self.ideas, self.digit, self.place = {}, {}, {}, [], {}, {}
        empty, twos, alone = slots()
        spots, grammar = [*twos, *((half,) for half in alone)], False
        for number, line in enumerate(path.read_text().splitlines(), 1):
            grammar |= line.startswith("# Grammar")
            if line.startswith("#") or not line.strip():
                continue
            place, _, rest = line.partition(" ")
            names, _, says = rest.partition(" : ")
            names, says = names.split(" / "), says.split(" / ")
            if not place.isdecimal() or len(names) != len(says) or any(name in self.half for name in names):
                raise Problem(f"{path.name} line {number}: expected 'place block / partner : meaning / meaning', and every block once")
            if not 1 <= int(place) <= len(spots) or len(names) != len(spots[int(place) - 1]) or spots[int(place) - 1][0] in self.half.values():
                raise Problem(f"{path.name} line {number}: place {place} doesn't fit")
            for name, half, some in zip(names, spots[int(place) - 1], says):
                self.half[name], self.says[name], self.place[name] = half, some, (int(place) - 1, half == spots[int(place) - 1][-1] and len(names) == 2)
                if not grammar:
                    self.ideas.append(name)
                if match := re.search(r" \((\d)\)$", some):
                    self.digit[name] = int(match[1])
            if len(names) == 2:
                self.partner |= {names[0]: names[1], names[1]: names[0]}
        self.empty = empty
        self.names = {half: name for name, half in self.half.items()} | {half: EMPTY for half in empty}
        self.last = {n: name for name, n in self.digit.items()}  # a block that ends a number, and its partner goes before the end
        if sorted(self.last) != list(range(10)):
            raise Problem(f"{path.name}: ten blocks should say which digit they are")

    def fits(self, upper, lower):
        return (self.half[upper], self.half[lower]) in pairs()

    def glyph(self, upper, lower=EMPTY, bar=0):
        half = self.half[upper]
        some = pairs()[half, self.half[lower]] if lower else next(pairs()[half, e] for e in self.empty if (half, e) in pairs())
        return some[bar]

    def bars(self, upper, lower):
        """How many ways there are to draw two blocks."""
        return len(pairs().get((self.half[upper], self.half[lower]), ()))

    def pack(self, word):
        """A word's blocks in as few glyphs as possible: each is two blocks, or one."""
        best = [(0, ())] * (len(word) + 1)
        for i in reversed(range(len(word))):
            ways = [(best[i + 1][0] + 1, ((word[i], EMPTY, 0), *best[i + 1][1]))]
            if i + 1 < len(word) and (n := self.bars(word[i], word[i + 1])):
                ways.append((best[i + 2][0] + 1, ((word[i], word[i + 1], 0), *best[i + 2][1])))
                if i + 3 == len(word) and word[-1] in BAR and n > BAR.index(word[-1]):
                    ways.append((1, ((word[i], word[i + 1], BAR.index(word[-1])),)))
            best[i] = min(ways, key=lambda way: way[0])
        return best[0][1]

    def see(self, shape):
        """The blocks in a glyph."""
        two = halves(shape)
        bar = pairs()[two].index(shape)
        return [self.names[half] for half in two if self.names.get(half)] + [BAR[bar]] * (bar > 0)

    def number(self, n):
        """A number above zero, or 0: its last digit is the partner of what it would be anywhere else."""
        return [*(self.partner[self.last[int(digit)]] for digit in str(n)[:-1]), self.last[n % 10]]


@cache
def blocks():
    return Blocks()


# ---- Sentences: lines are for meaning, and points for how it hangs together ----
#
# A cell without lines is a space or punctuation, and up to nine points in it say
# more. In the space before a word, each column says something else:
#
#   left     who the word is about, if not x: SLOTS
#   middle   from top to bottom: before this, not, can be
#   right    who the other one is, if not y: SLOTS again
#
# If there are several such cells in a row, only the last one belongs to the word.
# The others are punctuation: who is who, a question, a command, speech, atoms that
# are about a whole clause, or the end of clauses. A clause goes on until such an
# end, or until the sentence ends.

BAR = ["", "someone", "part"]  # what the bar can say, at the end of a word
SLOTS = {(): "", (0,): "clause", (1,): "nobody said", (2,): "the other", (0, 1): "x-around", (1, 2): "y-around", (0, 2): "again", (0, 1, 2): "spelt out"}
MIDDLE = ["predecessor", "not", "potential"]  # always in this order, the outer one first
WHO = [(0,), (1,), (2,), (0, 1), (1, 2), (0, 2), (0, 1, 2)]  # the points for -2, -3 and so on
QUESTION = frozenset([(0, 0), (2, 0), (1, 1), (0, 2), (2, 2)])
COMMAND = frozenset([(1, 0), (0, 2), (2, 2)])
SPEECH = frozenset([(0, 1), (1, 1), (2, 1)])
SHORT = {"x": "x", "y": "y", "exterior x": "x-around", "exterior y": "y-around", "-2": "-2", "-3": "-3", "-4": "-4"}
LONG = {short: text for text, short in SHORT.items()}
ATOMS = {"equal": "same", "distinct": "different", "union": "connections", "disjoint": "without"}  # these have a word of their own


def points(left=(), middle=(), right=()):
    return frozenset((column, row) for column, rows in enumerate((left, middle, right)) for row in rows)


def columns(cell):
    return [tuple(sorted(row for column, row in cell or () if column == n)) for n in range(3)]


def is_glyph(cell):
    return bool(cell) and not isinstance(next(iter(cell))[0], int)


def tree_of(latis, text):
    """What a text says, as a tree: a word with what it is said of, an atom with what it takes, or "&" with words side by side."""
    parts = split(text, " ")

    def take():
        if not parts:
            raise Problem(f"'{text}' stops too early")
        match = re.fullmatch(r"([^\s(),]+)(?:\((.+)\))?", parts.pop(0))
        if not match:
            raise Problem(f"can't read '{text}'")
        name, inside = match.groups()
        if inside:
            return (name, *(tree_of(latis, some) for some in split(inside, ",")))
        return (name, *(take() for _ in range(latis.takes.get(name, 0))))

    out = []
    while parts:
        out.append(take())
    return out[0] if len(out) == 1 else ("&", *out)


def text_from(tree):
    if tree[0] == "&":
        return " ".join(map(text_from, tree[1:]))
    return tree[0] + (f"({', '.join(map(text_from, tree[1:]))})" if len(tree) > 1 else "")


def folded(tree):
    """A row of atoms has its numbers in atoms too. This puts them back."""
    n = value(tree)
    if n is not None and n == int(n) and tuple(flat(tree)) == counted(int(n)):
        return (str(int(n)),)
    return (tree[0], *map(folded, tree[1:]))


def is_number(text):
    return re.fullmatch(r"-?\d+", text) is not None


def names_something(latis, tree):
    """x, exterior y, -2 and so on: not a claim, but who or what a claim is about."""
    return tree[0] in ("x", "y") or is_number(tree[0]) or latis.takes.get(tree[0]) == 1 and len(tree) == 2 and names_something(latis, tree[1])


def is_two(latis, name):
    """Whether a word is about x and y, and not only about x."""
    return "y" in latis.words.get(name, ("y",))


class Writer:
    """Turns the trees of a sentence into its parts: ("points", points), or ("word", points before it, blocks)."""

    def __init__(self, latis):
        self.latis, self.blocks, self.out = latis, blocks(), []

    def about(self, tree):
        """Who or what, in blocks."""
        text = " ".join(flat(tree))
        if text in SHORT:
            return [SHORT[text]]
        if is_number(text):
            return ["below-0" if text[0] == "-" else "number-of", *self.blocks.number(abs(int(text)))]
        return [tree[0], *self.about(tree[1])]

    @staticmethod
    def who(tree):
        """equal(x, -2) says that x is number -2."""
        return tree[1][0] if tree[0] == "equal" and len(tree) == 3 and tree[1] in (("x",), ("y",)) and re.fullmatch("-[2-8]", tree[2][0]) else ""

    def side_by_side(self, trees):
        """The parts of claims that are all true, for each of them. Who x is and who y is go in one cell."""
        out = []
        for i, tree in enumerate(trees):
            self.out = []
            if i and self.who(tree) == "y" and self.who(trees[i - 1]) == "x":
                pass  # it's already in the cell before
            elif self.who(tree):
                both = [tree, trees[i + 1]] if self.who(tree) == "x" and i + 1 < len(trees) and self.who(trees[i + 1]) == "y" else [tree]
                self.out.append(("points", points(**{{"x": "left", "y": "right"}[self.who(some)]: WHO[-2 - int(some[2][0])] for some in both})))
            else:
                self.tree(tree)
            out.append(self.out)
        return out

    def clause(self, tree):
        """Everything until the clause ends."""
        before = self.out
        inside = self.side_by_side(tree[1:] if tree[0] == "&" else [tree])
        self.out = [*before, *(part for some in inside for part in some), ("end",)]

    def tree(self, tree, before=()):
        """One claim. What "before" says is about all of it, the outer one first."""
        head, inside, latis = tree[0], tree[1:], self.latis
        if not before and head == "or" and len(inside) == 2 and inside[1] == ("not", inside[0]):
            self.out.append(("points", QUESTION))
            return self.clause(inside[0])
        if not before and head == "want" and len(inside) == 2 and inside[0] == ("exterior", ("x",)) and not names_something(latis, inside[1]) and inside[1] != ("_",):
            self.out.append(("points", COMMAND))
            return self.clause(inside[1])
        if not before and head == "declare" and len(inside) == 2 and inside[0] == ("x",) and not names_something(latis, inside[1]) and inside[1] != ("_",):
            self.out.append(("points", SPEECH))
            return self.clause(inside[1])
        if names_something(latis, tree) and not before:
            return self.out.append(("word", points(left=(0, 1, 2)), self.about(tree)))
        if (head == "not" or latis.takes.get(head) == 1) and len(inside) == 1 and not names_something(latis, tree):
            return self.tree(inside[0], (*before, head))
        n = len(before)  # the last ones can be points, if they come in the order of the middle column
        while n and before[n - 1] in MIDDLE and (n == len(before) or MIDDLE.index(before[n - 1]) < MIDDLE.index(before[n])):
            n -= 1
        outer, middle = before[:n], tuple(MIDDLE.index(atom) for atom in before[n:])
        if head == "&" or names_something(latis, tree) or self.who(tree):
            if outer:
                self.out.append(("word", points(left=(0,)), list(outer)))
            if middle:
                self.out.append(("points", points((0,), middle)))
            self.clause(tree)
            if outer and middle:
                self.out.append(("end",))
            return None
        name = head if head in latis.takes or head in ("called", "not") else latis.find(head)
        stem = [ATOMS.get(name, name)] if name in latis.takes or name == "called" else latis.spelling.get(name)
        if not stem:  # a word that was made up on the way: its definition instead
            return self.tree(self.instead(name, inside), before)
        two, spelt, clauses, sides = is_two(latis, name), [], [], [(), ()]
        if len(inside) > 2:
            raise Problem(f"'{text_from(tree)}' says too much of one word")
        for side, some in enumerate(inside[: 1 + two]):
            plain, other, text = (("x",), ("y",)) if side == 0 else (("y",), ("x",)), None, text_from(some)
            plain, other = plain
            if some == plain:
                continue
            if some == other:
                sides[side] = (2,)
            elif some == ("_",):
                sides[side] = (1,)
            elif text in ("exterior(x)", "exterior(y)"):
                sides[side] = (0, 1) if text == "exterior(x)" else (1, 2)
            elif some == inside[0] and side == 1 and names_something(latis, some) or side == 0 and text == "successor(exterior(x))":
                sides[side] = (0, 2)
            elif names_something(latis, some):
                sides[side] = (0, 1, 2)
                spelt += self.about(some)
            else:
                sides[side] = (0,)
                clauses.append(some)
        if sides[1] == (0, 1) and inside[0] == ("exterior", ("x",)) or sides[1] == (1, 2) and inside[0] == ("exterior", ("y",)):
            sides[1] = (0, 2)
        self.out.append(("word", points(sides[0], middle, sides[1]), [*spelt, *outer, *stem]))
        for some in clauses:
            self.clause(some)
        return None

    def instead(self, name, inside):
        given = {"x": inside[0] if inside else ("x",), "y": inside[1] if len(inside) > 1 else ("y",)}
        if given["y"] == ("_",):
            given["y"] = ("exterior", given["x"])

        def put(tree):
            if len(tree) > 1:
                return (tree[0], *map(put, tree[1:]))
            if tree[0] in given:
                return given[tree[0]]
            if inside and tree[0] != "_" and tree[0] not in self.latis.takes and not is_number(tree[0]):  # a word that is about x and y without saying so
                return (tree[0], *list(given.values())[: 1 + is_two(self.latis, self.latis.find(tree[0]))])
            return tree

        made = getattr(self.latis, "made", {}).get(name)
        return put(tree_of(self.latis, made) if made else folded(self.latis.parse(self.latis.words[name])))


def in_parts(latis, texts):
    """The parts of a sentence, for each of its texts. What ends at the end of the sentence needs no mark."""
    writer = Writer(latis)
    out = writer.side_by_side([tree_of(latis, text) if isinstance(text, str) else folded(latis.parse(text)) for text in texts])
    for i, parts in enumerate(out):
        new, ends = [], 0
        for part in [*parts, None]:
            if part == ("end",):
                ends += 1
                continue
            if part or any(some != ("end",) for later in out[i + 1:] for some in later):
                new += [("points", points(middle=range(min(3, n)))) for n in range(ends, 0, -3)]
            ends = 0
            new += [part] if part else []
        out[i] = new
    return out


def cells_of(part):
    """A part as cells. The first one is the space before a word, and None if it's empty."""
    if part[0] == "points":
        return [part[1]]
    return [part[1] or None, *(blocks().glyph(*some) for some in blocks().pack(part[2]))]


def write_each(latis, texts):
    """A sentence as cells, for each of its texts."""
    out = [[cell for part in parts for cell in cells_of(part)] for parts in in_parts(latis, texts)]
    first = next((cells for cells in out if cells), [None])
    if first[0] is None:  # no space before the first word
        first.pop(0)
    return out


def write(latis, *texts):
    """A sentence as cells: glyphs, points, or None for an empty space. A text can also be a row of atoms."""
    return [cell for cells in write_each(latis, texts) for cell in cells]


def count_glyphs(cells):
    return sum(map(is_glyph, cells))


def from_parts(latis, parts):
    """The parts of a sentence back into texts."""
    signs, parts = blocks(), list(parts)
    stems = latis.stems()
    ended = 0  # how many clauses end here

    def ends():
        nonlocal ended
        while parts and parts[0][0] == "points" and set(columns(parts[0][1])[::2]) == {()}:
            ended += len(parts.pop(0)[1])

    def clause():
        nonlocal ended
        said = []
        while parts and not ended:
            said += claim()
            ends()
        ended -= bool(ended)
        if not said:
            raise Problem("a clause says nothing")
        return said[0] if len(said) == 1 else ("&", *said)

    def number(some):
        n = ""
        while some:
            block = some.pop(0)
            if block in signs.digit:
                return n + str(signs.digit[block])
            if signs.partner.get(block) not in signs.digit:
                break
            n += str(signs.digit[signs.partner[block]])
        raise Problem("a number doesn't end")

    def about(some):
        if not some:
            raise Problem("it doesn't say who or what")
        block = some.pop(0)
        if block in LONG:
            return tree_of(latis, LONG[block])
        if block in ("below-0", "number-of"):
            return ("-" * (block == "below-0") + number(some),)
        if latis.takes.get(block) != 1:
            raise Problem(f"“{block}” isn't who or what")
        return (block, about(some))

    def claim():
        """The next claims: one, or who x and y are."""
        kind, cell, *some = parts.pop(0)
        left, middle, right = columns(cell)
        if kind == "points":
            if cell == QUESTION:
                said = clause()
                return [("or", said, ("not", said))]
            if cell == COMMAND:
                return [("want", ("exterior", ("x",)), clause())]
            if cell == SPEECH:
                return [("declare", ("x",), clause())]
            if not middle:
                return [("equal", (name,), (str(-2 - WHO.index(side)),)) for name, side in (("x", left), ("y", right)) if side]
            if left != (0,) or right:
                raise Problem("no punctuation has these points")
            return [over([MIDDLE[row] for row in middle], clause())]
        some = list(some[0])
        given = [about(some) if side == (0, 1, 2) else side for side in (left, right)]
        before = []
        while some and (some[0] == "not" or latis.takes.get(some[0]) == 1):
            before.append(some.pop(0))
        before += [MIDDLE[row] for row in middle]
        if not some:
            return [over(before, clause()) if left == (0,) else given[0]]
        name = stems.get(tuple(some))
        if name is None:
            raise Problem(f"no word is spelled “{' '.join(some)}”")
        if name in latis.spelling:
            name = latis.find(name)
        said = []
        for i, side in enumerate(given):
            plain, other = (("x",), ("y",)) if i == 0 else (("y",), ("x",))
            if len(side) == 0:
                said.append(plain)
            elif not isinstance(side[0], int):
                said.append(side)
            else:
                said.append({(0,): None, (1,): ("_",), (2,): other, (0, 1): ("exterior", ("x",)), (1, 2): ("exterior", ("y",)), (0, 2): said[0] if i else ("successor", ("exterior", ("x",)))}[side])
        said = [clause() if one is None else one for one in said]
        if name not in latis.takes and name != "called":
            if said[1] == ("y",):
                said.pop()
            if said == [("x",)]:
                said = []
        return [over(before, (name, *said))]

    def over(before, tree):
        for atom in reversed(before):
            tree = (atom, tree)
        return tree

    out = []
    ends()
    while parts:
        out += claim()
        ends()
        ended = 0
    return [text_from(tree) for tree in out]


def from_cells(latis, cells):
    """Cells back into texts, from nothing but their lines and points. Before a glyph, the last cell without lines belongs to its word."""
    parts, waiting = [], []
    for cell in [None, *cells, None]:
        if is_glyph(cell):
            if waiting:
                parts += [("points", some) for some in waiting[:-1] if some] + [("word", waiting[-1] or frozenset(), [])]
                waiting = []
            parts[-1][2].extend(blocks().see(cell))
        else:
            waiting.append(cell)
    return from_parts(latis, [*parts, *(("points", some) for some in waiting if some)])


def meant(latis, texts):
    """What texts say, without the order they say it in."""
    said, rows = [], [latis.together(text) if isinstance(text, str) else list(text) for text in texts]
    trees = [latis.parse(row) for row in rows]
    while trees:
        tree = trees.pop()
        if tree[0] == "and" and amount(tree) is None:
            trees += tree[1:]
        else:
            said.append(tree)
    return set(said)


def reads_back(latis, *texts):
    """Whether cells still say the same when they are read."""
    return meant(latis, from_cells(latis, write(latis, *texts))) == meant(latis, texts)


def set_out(latis, sentences, width):
    """Sentences on one big grid. Every cell has lines, points or nothing. An empty row ends a sentence.

    A word never goes on in the next row. If nothing is said before it, it starts right at the side."""
    page = []
    for texts in sentences:
        line = []
        for part in (part for parts in in_parts(latis, texts) for part in parts):
            cells = cells_of(part)
            if len(cells) > width:
                raise Problem(f"a word needs {len(cells)} cells, and a row has {width}")
            if len(line) + len(cells) > width:
                page.append(line)
                line = []
            line += cells if line or cells[0] else cells[1:]
        page += [line, []]
    return [line + [None] * (width - len(line)) for line in page[:-1]]


def read_page(latis, page):
    """The page back into sentences, from nothing but its cells."""
    sentences, cells = [], []
    for line in [*page, [None]]:
        while line and not line[-1]:
            line = line[:-1]
        if line:
            cells += [None] * is_glyph(line[0]) + line  # a row that starts with a word has a space before it
        elif cells:
            sentences.append(from_cells(latis, cells))
            cells = []
    return sentences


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


def outline(shape, half=0.09):
    """The edge of a shape whose lines have a width, as one row of points. It fits a square: what reaches the side lies flat against it."""
    ways = {p: sorted(some, key=lambda way: atan2(way[1], way[0])) for p, some in meeting(shape).items()}
    p = min(ways)
    start = here = p, ways[p][0]
    out = []
    while True:  # walk around the shape, with the line always on the same side
        p, way = here
        q = p[0] + way[0], p[1] + way[1]
        size = hypot(*way)
        d = way[0] / size, way[1] / size
        back = -way[0], -way[1]
        after = ways[q][ways[q].index(back) - 1]
        if after == back:  # a loose end
            far = 4 * half if size > 1 and q != (1, 1) else half if size == 1 else 0
            out += [(q[0] + d[0] * far - side * d[1] * half, q[1] + d[1] * far + side * d[0] * half) for side in (1, -1)]
        else:
            e = after[0] / hypot(*after), after[1] / hypot(*after)
            turn = d[0] * e[1] - d[1] * e[0]
            slip = 0 if not turn else (d[0] * e[0] + d[1] * e[1] - 1) / turn * half
            out.append((q[0] - d[1] * half + d[0] * slip, q[1] + d[0] * half + d[1] * slip))
        here = q, after
        if here == start:
            break
    for axis, side, edge in ((0, -1, -half), (0, 1, 2 + half), (1, -1, -half), (1, 1, 2 + half)):  # cut off what is outside the square
        new = []
        for a, b in zip(out[-1:] + out[:-1], out):
            inside = [side * (point[axis] - edge) <= 1e-9 for point in (a, b)]
            if inside[0] != inside[1]:
                part = (edge - a[axis]) / (b[axis] - a[axis])
                new.append(tuple(a[k] + part * (b[k] - a[k]) for k in (0, 1)))
            if inside[1]:
                new.append(b)
        out = new
    return [point for a, point in zip(out[-1:] + out[:-1], out) if hypot(a[0] - point[0], a[1] - point[1]) > 1e-6]


DOT = 0.17  # how big a point is


def pen(out):
    def put(x, y, step, shape, colour=INK, width=None):
        if not is_glyph(shape):  # punctuation
            out.extend(f'<circle cx="{x + a * step:.2f}" cy="{y + b * step:.2f}" r="{step * DOT:.2f}" fill="{colour}"/>' for a, b in sorted(shape))
            return
        parts = [outline(shape)] if width is None else [outline([line], width / 2) for line in shape]  # a glyph, or lines that aren't one
        path = "".join("M" + "L".join(f"{x + a * step:.2f} {y + b * step:.2f}" for a, b in part) + "Z" for part in parts)
        out.append(f'<path d="{path}" fill="{colour}"/>')

    def text(x, y, words, size=15, colour=SOFT, anchor="start"):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{colour}">{words}</text>')

    return put, text


def page(name, out, width, height):
    (HERE / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="system-ui, sans-serif"><rect width="100%" height="100%" fill="{PAPER}"/>{"".join(out)}</svg>\n')
    print(f"wrote {name}")


def draw_story(latis):
    out, step, lines = [], 16, story(latis)
    put, text = pen(out)
    text(48, 56, "Rex and the snow", 24, INK)
    page_ = set_out(latis, [words for _, words, _, _ in lines], WIDTH)
    starts = [i for i in range(len(page_)) if i == 0 or not any(page_[i - 1])]
    for i, line in enumerate(page_):
        for j, shape in enumerate(line):
            if shape:
                put(48 + j * 3 * step, 90 + i * 3 * step, step, shape)
    for i, (english, words, _, says) in zip(starts, lines):
        x, y = 48 + WIDTH * 3 * step + 20, 90 + i * 3 * step
        text(x, y + 12, english, 17, INK)
        text(x, y + 32, says, 12)
        text(x, y + 49, " ".join(words), 11)
    page("grids-story.svg", out, 1300, 90 + len(page_) * 3 * step + 30)


def legend(put, text, y):
    """All building blocks, and what points say. Returns where it ends."""
    signs, step = blocks(), 11
    text(48, y, "Building blocks: each is the upper half of a glyph, or the lower half upside down. Partners are mirror images", 20, INK)
    names = list(signs.half)
    for i, name in enumerate(names):
        x, top = 48 + i % 12 * 90, y + 34 + i // 12 * 76
        put(x, top, step, signs.half[name], INK, 0.2)
        text(x + step, top + 42, name, 12, anchor="middle")
    y += 34 + (len(names) - 1) // 12 * 76 + 110
    text(48, y, "Points before a word: on the left who it is about, on the right the other one, and in the middle what is true of it", 20, INK)
    shown = [(points(rows), f"about {says}") for rows, says in (((), "the usual"), *(((rows), says) for rows, says in SLOTS.items() if rows))]
    shown = shown[1:] + [(points(middle=(row,)), says) for row, says in enumerate(("before this", "not", "can be"))]
    shown += [(QUESTION, "is it so?"), (COMMAND, "do this"), (SPEECH, "says:")]
    for i, (cell, says) in enumerate(shown):
        x, top = 78 + i % 7 * 154, y + 34 + i // 7 * 76
        put(x, top, step, points((0, 1, 2), (0, 1, 2), (0, 1, 2)), "#123216")
        put(x, top, step, cell)
        text(x + step, top + 42, says.replace("clause", "a clause").replace("x-around", "around the first").replace("y-around", "around the other").replace("again", "the same").replace("spelt out", "a block"), 12, anchor="middle")
    return y + 34 + (len(shown) - 1) // 7 * 76 + 70


def draw(latis):
    out = []
    put, text = pen(out)
    page("grids.svg", out, 1160, legend(put, text, 56))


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
        return [(f"not {tree[2][0]}", term(tree[2][1], who, now))]  # that there is more of it than usual, is nothing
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


def clash(latis, sentences):
    """The first words that can't be true together, as (sentence, word) numbers, or None. Sentences are lists of rows."""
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
    for now, rows in enumerate(sentences):
        trees, named = [(i, latis.parse(row)) for i, row in enumerate(rows) if not latis.unnamed(list(row))], {}  # a given name claims nothing
        for i, tree in trees:
            # "equal x 2" says who it is, from now on
            if tree[0] == "equal" and tree[1][0] in who and (n := amount(tree[2])) is not None:
                if named.setdefault(tree[1][0], (n, i))[0] != n:
                    return first() or [(now, named[tree[1][0]][1]), (now, i)]
        for i, tree in trees:  # without a number, who says or hears this is enough
            for p in who:
                for n, side in (("I", ("exterior", (p,))), ("you", ("successor", ("interior", (p,))))):
                    if tree[0] == "equal" and as_tuple(tree[1]) == side and value(tree[2]) == -1:
                        named.setdefault(p, (n, i))
        who |= {pointer: n for pointer, (n, _) in named.items()}
        names = {i for _, i in named.values()}
        for i, tree in trees:
            if tree[0] == "distinct" and tree[1][0] in who and value(tree) is None and value(tree[2]) == who[tree[1][0]] is not None:
                return first() or [(now, j) for j in sorted({i, *(j for n, j in named.values() if n == who[tree[1][0]])})]
        said += [((now, i), usual(facts(tree, who, now)) if tree[0] == "and" and tuple(rows[i]) not in exact else facts(tree, who, now)) for i, tree in trees if i not in names and not (tree[0] == "equal" and tree[1][0] in who and value(tree[2]) is not None)]
        ends.append(len(said))
    return first()


def text_of(latis, text):
    """Sentences from one line: young / stay old"""
    words = [split(sentence, " ") for sentence in text.split("/")]
    return words, [[latis.about(word) for word in some] for some in words]


# ---- Checking ----


def check(latis):
    wrong, same = [], defaultdict(list)
    if set(shapes()) != {shape for some in pairs().values() for shape in some}:
        wrong.append("a shape is missing")
    for shape in shapes():
        wrong += [f"a shape {rule}" for rule in broken(shape)]
        edge = outline(shape)
        for axis, side in product((0, 1), (-0.09, 2.09)):  # its square's four sides: something must lie flat along each
            if not any(abs(a[axis] - side) + abs(b[axis] - side) < 1e-6 for a, b in zip(edge, edge[1:] + edge[:1])):
                wrong.append(f"the shape {sorted(shape)} doesn't lie flat against its square")
    signs = blocks()
    if missing := [name for name in signs.half if not any((signs.half[name], half) in pairs() for half in signs.empty)]:
        wrong.append(f"these blocks can't stand alone: {', '.join(missing)}")
    by = defaultdict(list)
    for name, spelt in latis.spelling.items():
        by[spelt].append(name)
        if unknown := [block for block in spelt if block not in signs.ideas]:
            wrong.append(f"{name} is spelled with {', '.join(unknown)}, which {'are' if unknown[1:] else 'is'} not in {BLOCKS.name}")
    wrong += [f"{' and '.join(names)} are spelled the same" for names in by.values() if len(names) > 1]
    for name, row in latis.words.items():
        same[latis.meaning(row)].append(name)
        if latis.from_number(latis.number(row)) != row:
            wrong.append(f"{name} doesn't survive being a number")
        wrong += [f"{name} {rule}" for shape in write(latis, name) if is_glyph(shape) for rule in broken(shape)]
        for how in (name, row):  # as a word, and as its atoms
            if not reads_back(latis, how):
                wrong.append(f"{name} can't be read back from its lines")
    lines = story(latis)
    for english, words, _, _ in lines:
        wrong += [f"'{english}' {rule}" for shape in write(latis, *words) if is_glyph(shape) for rule in broken(shape)]
    text = [rows for _, _, rows, _ in lines]
    if [meant(latis, said) for said in read_page(latis, set_out(latis, [words for _, words, _, _ in lines], WIDTH))] != [meant(latis, rows) for rows in text]:
        wrong.append("the story can't be read back from its page")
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
    print(f"The rules allow {len(shapes())} shapes, made of {len(slots()[1]) * 2 + len(slots()[2]) + 2} halves. {len(signs.half)} halves mean something.")
    print(f"{len(latis.words)} words from {len(latis.atoms)} atoms and their opposites")
    print(f"More than {LONGEST} atoms: {', '.join(n for n, row in latis.words.items() if len(row) > LONGEST) or 'none'}")
    print(f"{len(lines)} sentences, {sum(count_glyphs(write(latis, *words)) for _, words, _, _ in lines) / len(lines):.1f} glyphs long on average")
    print(f"The story doesn't contradict itself, and {tried} short texts get the right verdict" if not wrong else "Something is wrong, see below")
    used = {atom for rows in [latis.words.values(), *text] for row in rows for atom in row}
    print(f"Atoms that nothing uses: {', '.join(a for pair in latis.atoms for a in pair if a not in used) or 'none'}")
    for problem in wrong[:20]:
        print(f"WRONG: {problem}")
    print("Every glyph follows the rules, and every word and sentence reads back." if not wrong else f"{len(wrong)} problems")
    return 1 if wrong else 0


def show(latis, name):
    if name not in latis.says:
        raise Problem(f"I don't know '{name}'")
    print(f"{name}: {latis.says[name]}")
    if name not in latis.words:
        return
    row = latis.words[name]
    print(f"  blocks:      {' '.join(latis.spelling.get(name, ['none of its own']))}")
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
    if args == ["draw"]:
        draw(latis)
        return draw_story(latis)
    if len(args) == 2 and args[0] == "count" and re.fullmatch(r"-?\d+", args[1]):
        row = counted(int(args[1]))
        return print(f"{args[1]}: {' '.join(row)}  ({len(row)} atoms, {count_glyphs(write(latis, args[1]))} glyphs)")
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
