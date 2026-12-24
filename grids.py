#!/usr/bin/env python3
"""Latis on 3 by 3 grids: every line is an event, and every word is one glyph or a row of ideas.

  grids.py                 check every word in grids.txt, and the story in grids-story.txt
  grids.py show WORD       a word, its number and its opposite
  grids.py read NUMBER     a number back into atoms
  grids.py clash TEXT      whether a text contradicts itself: "young / stay old"
  grids.py count N         a number as a row of atoms
  grids.py read ATOMS...   whether a row of atoms can be read, and how
  grids.py draw            draw all ideas and the grammar (grids.svg),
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
        self.takes, self.turned, self.says, self.words, self.atoms = {}, {}, {}, {}, []
        self.spelling, self.usual, _ = spellings()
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
# A grid is 3 by 3 points, and each point is a place and a time. The rows are outside,
# edge and inside. The columns are before, now and after. So every line is an event:
# something stays, touches, or crosses over. events.txt says which events an idea is,
# and a word's glyph is made of the lines of its ideas.
#
# With that, the rules for shapes say what a glyph can be about: one connected event,
# that reaches from before to after, and from outside to inside.
#
# Upside down, inside and outside trade places. In a mirror, time runs backwards.

IDEAS = HERE / "events.txt"
SPELLING = HERE / "spelling.txt"
WIDTH = 13  # cells in a row of text
INK, SOFT, PAPER = "#5dff62", "#3f8f49", "#000000"
POINTS = list(product(range(3), repeat=2))
LINES = [(a, b) for a, b in combinations(POINTS, 2) if max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1]
PLACES, TIMES = ("outside", "edge", "inside"), ("before", "now", "after")


def line_of(code):
    """o1e2 as a line."""
    if not re.fullmatch(r"[oei][123][oei][123]", code):
        raise Problem(f"'{code}' isn't a line")
    line = tuple(sorted(("123".index(code[k + 1]), "oei".index(code[k])) for k in (0, 2)))
    if line not in LINES:
        raise Problem(f"'{code}' doesn't join two neighbours")
    return line


def code_of(shape):
    """A shape as the codes of its lines, in the order of time."""
    return " ".join("".join("oei"[row] + "123"[column] for column, row in line) for line in in_time(shape))


def in_time(shape):
    return sorted(shape, key=lambda line: (line[0][0] + line[1][0], line[0][1] + line[1][1], line))


def event(line):
    """What a line says."""
    (when, place), (then, other) = line
    if place == other:
        return f"{PLACES[place]} stays, {TIMES[when]} to {TIMES[then]}"
    if when == then:
        return f"{PLACES[place]} and {PLACES[other]} touch, {TIMES[when]}"
    return f"{PLACES[place]} crosses to {PLACES[other]}, {TIMES[when]} to {TIMES[then]}"


def upside_down(shape):
    """Inside and outside trade places."""
    return frozenset(tuple(sorted((column, 2 - row) for column, row in line)) for line in shape)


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


@cache
def spellings():
    """The ideas of every word, what it is about if nothing is said, and its lines, from spelling.txt."""
    made, usual, lines = {}, {}, {}
    for line in SPELLING.read_text().splitlines():
        if line and line[0] != "#":
            name, _, rest = line.partition(" = ")
            some, _, drawn_ = rest.partition(" : ")
            name, _, shape = name.partition(" ")
            made[name] = tuple(some.split())
            if shape:
                usual[name] = shape
            if drawn_:
                lines[name] = frozenset(map(line_of, drawn_.split()))
    return made, usual, lines


class Signs:
    """What every glyph means: the ideas and the grammar from events.txt, and the words from spelling.txt."""

    def __init__(self):
        self.idea, self.grammar, self.says, self.digit = {}, {}, {}, {}
        now = self.idea
        for number, line in enumerate(IDEAS.read_text().splitlines(), 1):
            if line.startswith("# Grammar"):
                now = self.grammar
            if line.startswith("#") or not line.strip():
                continue
            name, _, rest = line.partition(" = ")
            lines, _, says = rest.partition(" : ")
            if not says or name in self.says:
                raise Problem(f"{IDEAS.name} line {number}: expected 'idea = its lines : what they come to', and every idea once")
            now[name], self.says[name] = frozenset(map(line_of, lines.split())), says
            if match := re.search(r" \((\d)\)$", says):
                self.digit[name] = int(match[1])
        self.last = {n: name for name, n in self.digit.items()}
        if sorted(self.last) != list(range(10)):
            raise Problem(f"{IDEAS.name}: ten ideas should say which digit they are")
        self.made, _, lines = spellings()
        self.shape = {name: lines.get(name) or self.idea[some[0]] for name, some in self.made.items() if name in lines or len(some) == 1}
        self.names = {shape: name for name, shape in self.grammar.items()}
        self.row = {name: [self.grammar[f"joined-{len(some)}"], *map(self.idea.get, some)] for name, some in self.made.items() if name not in self.shape and 1 < len(some) < 5 and all(one in self.idea for one in some)}
        self.joined = {tuple(row[1:]): name for name, row in self.row.items()}
        for name, shape in self.shape.items():
            self.names.setdefault(shape, (name, False))
            self.names.setdefault(upside_down(shape), (name, True))

    def glyphs(self, sign):
        """A sign as glyphs: grammar, or a word and whether it's upside down. A word is one glyph, or a row of ideas."""
        if type(sign) is str:
            return [self.grammar[sign]]
        row = self.row.get(sign[0]) or [self.shape[sign[0]]]
        return [*map(upside_down, row)] if sign[1] else row

    def signs(self, shapes):
        """Glyphs back into signs."""
        shapes, out = [*shapes], []
        while shapes:
            shape = shapes.pop(0)
            if shape not in self.names:
                raise Problem(f"no word has the lines {code_of(shape)}")
            sign = self.names[shape]
            if type(sign) is str and sign.startswith("joined-"):
                n = int(sign[-1])
                some, shapes = tuple(shapes[:n]), shapes[n:]
                over = tuple(map(upside_down, some))
                if some not in self.joined and over not in self.joined:
                    raise Problem("no word is made of these ideas")
                sign = (self.joined[some], False) if some in self.joined else (self.joined[over], True)
            out.append(sign)
        return out


@cache
def signs():
    return Signs()


# ---- Sentences: words stand right next to each other, and an empty cell ends a sentence ----
#
# A word that is used a lot is one glyph. Others are a row of their ideas, and a sign says
# how many. Upside down, inside and outside trade places, so the word is about the other one: "see" becomes "is seen by".
#
# The 48 shapes that are the same upside down have no inside or outside of their own.
# They are never about a thing, so they are the grammar. All stand in front of what
# they are about:
#
#   pair glyphs     which two things the words are about, until the next pair glyph.
#                   A sentence begins with x and y. "Third" is what's around x, "fourth"
#                   what's around y: a place, a time, or somebody else.
#   new glyphs      someone who wasn't in the text before
#   not, can ...    hold for the whole next claim
#   all-2, all-3    the next two or three claims are one
#   x, y, nobody    who only the next word is about. One is the first, two are both,
#                   and "nobody", "clause" and "other" alone say something of the second.
#
# Every word has a usual shape in spelling.txt: about x, about x and y, about x and a
# clause, or about two clauses. Only what differs from that is written. A clause is the
# next claim after its word.

THIRD, FOURTH = "exterior x", "exterior y"
PAIRS = {"x-y": ("x", "y"), "x-third": ("x", THIRD), "y-third": ("y", THIRD), "x-fourth": ("x", FOURTH), "y-fourth": ("y", FOURTH), "third-fourth": (THIRD, FOURTH)}
SHORT = {"x": "x", "y": "y", "_": "nobody", THIRD: "third", FOURTH: "fourth", "exterior exterior x": "fifth", "interior x": "in-x", "interior y": "in-y", "successor exterior x": "to-third", "predecessor exterior x": "from-third"}
LONG = {short: text for text, short in SHORT.items()}
ATOMS = {"equal": "same", "distinct": "different", "union": "connections", "disjoint": "without"}  # these have a word of their own
X, Y, AROUND, NOBODY, CLAUSE, OTHER = ("x",), ("y",), ("exterior", ("x",)), ("_",), ("#",), ("other",)
USUAL = {"": (X, Y), "_": (X, NOBODY), "#": (X, CLAUSE), "# #": (CLAUSE, CLAUSE), "# _": (CLAUSE, NOBODY)}
STANDS = ("or", "and", "called")  # grammar that is said of something, as a word is
WHO = ("x", "y", THIRD, FOURTH)
ALL = {"all-2": 2, "all-3": 3, "all-4": 4}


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


def is_amount(latis, tree):
    """Something to reckon with: "and" of two amounts is one times the other, and not two claims."""
    return names_something(latis, tree) or tree[0] in ("and", "or", "union", "disjoint") and len(tree) == 3 and any(is_amount(latis, some) for some in tree[1:])


def is_two(latis, name):
    """Whether a word is about x and y, and not only about x."""
    return "y" in latis.words.get(name, ("y",))


def shape_of(latis, name):
    """What a word is about if nothing is said."""
    if name == "called":
        return USUAL["#"]
    if name in ("or", "and"):
        return USUAL["# #"]
    name = ATOMS.get(name, name)  # they share their glyph with a word
    return USUAL[latis.usual.get(name, "")] if is_two(latis, name) else (X if latis.usual.get(name) != "#" else CLAUSE,)


def pointer(text):
    """x, y and what's around them, as a tree."""
    return ("exterior", (text[-1],)) if " " in text else (text,)


def before_all(latis, sign):
    """Whether a sign holds for the whole next claim: not, can, before ..."""
    return type(sign) is str and (sign in ("not", "cannot") or latis.takes.get(sign) == 1)


def about_whom(shape, pair, turned, given):
    """Who a word is about: from its usual shape, the pair that is talked about, whether it is upside down, and what stands in front of it."""
    one, other = map(pointer, reversed(PAIRS[pair]) if turned else PAIRS[pair])
    said = [one if some == X else other if some == Y else some for some in shape]
    if len(given) == 1 and len(shape) == 2 and given[0] in (NOBODY, CLAUSE, OTHER):
        said[1] = given[0]
    else:
        said[:len(given)] = given
    return tuple(other if some == OTHER else some for some in said)


class Writer:
    """Turns the trees of a sentence into signs: a word as (name, whether it's upside down), a digit as (digit, whether it's the last), and grammar as its name.

    First come the claims in a row, and then the pairs are chosen so that the fewest signs are needed."""

    def __init__(self, latis, known=1):
        self.latis, self.row, self.known = latis, [], known

    @staticmethod
    def number(n):
        """The digits of a number. The last one is upside down."""
        digits = str(abs(int(n)))
        return [(signs().last[int(digit)], i == len(digits) - 1) for i, digit in enumerate(digits)]

    def about(self, tree):
        """Who or what."""
        text = " ".join(flat(tree))
        if tree in (CLAUSE, OTHER):
            return ["clause" if tree == CLAUSE else "other"]
        if text in SHORT:
            return [SHORT[text]]
        if is_number(text):
            return ["below-0" if text[0] == "-" else "number-of", *self.number(text)]
        return [tree[0], *self.about(tree[1])]

    def side_by_side(self, trees):
        """The claims, with two new ones in one: equal(x, -2) says that x is number -2."""
        out = []
        for tree in trees:
            if tree[0] == "equal" and len(tree) == 3 and " ".join(flat(tree[1])) in SHORT and " ".join(flat(tree[1])) in WHO and re.fullmatch(r"-[1-9]\d*", tree[2][0]):
                one, n = " ".join(flat(tree[1])), -int(tree[2][0])
                if out and out[-1][0] == "who" and len(out[-1]) == 2 and out[-1][1][1] + 1 == n and (out[-1][1][0], one) in PAIRS.values():
                    out[-1] = (*out[-1], (one, n))
                else:
                    out.append(("who", (one, n)))
            else:
                out.append(tree)
        return out

    def tree(self, tree):
        """One claim, and the clauses in it."""
        head, inside, latis = tree[0], tree[1:], self.latis
        if head == "and" and not any(is_amount(latis, some) for some in inside):
            head = "&"
        if head == "&":
            some = self.side_by_side(inside)
            left = len(some)
            while left > 1:  # the last of three or four can be all the rest
                now = min(left, 4)
                self.row.append(f"all-{now}")
                last = left <= 4
                for one in some[len(some) - left:][: now if last else 3]:
                    self.tree(one)
                left = 0 if last else left - 3
            if left:
                self.tree(some[-1])
            return
        if head == "who":
            self.row.append(tree)
            return
        if head == "or" and len(inside) == 2 and inside[1] == ("not", inside[0]):
            self.row.append("is-it-so")
            return self.tree(inside[0])
        if head == "want" and len(inside) == 2 and inside[0] == AROUND and not names_something(latis, inside[1]) and inside[1] != NOBODY:
            self.row.append("do-this")
            return self.tree(inside[1])
        if names_something(latis, tree):
            self.row += ["only", *self.about(tree)]
            return
        if (head == "not" or latis.takes.get(head) == 1) and len(inside) == 1:
            self.row[-1:] = ["cannot"] if head == "potential" and self.row[-1:] == ["not"] else [*self.row[-1:], head]
            return self.tree(inside[0])
        name = head if head in latis.takes or head in ("called", "not") else latis.find(head)
        if name not in latis.takes and name != "called" and name not in latis.spelling:  # a word that was made up on the way: its definition instead
            return self.tree(self.instead(name, inside))
        plain = shape_of(latis, name)
        if len(inside) > len(plain):
            if len(inside) > 2:
                raise Problem(f"'{text_from(tree)}' says too much of one word")
            inside = inside[:1]  # nothing in it is about the other one
        said = tuple(some if some == NOBODY or names_something(latis, some) else CLAUSE for some in (inside + (X, Y)[len(inside):])[: len(plain)])
        before = []
        while self.row and before_all(latis, self.row[-1]):
            before.insert(0, self.row.pop())
        self.row.append(("claim", ATOMS.get(name, name), plain, said, before))
        for one, what in zip(inside, said):
            if what == CLAUSE:
                self.tree(one)

    def signs(self, item, pair, known):
        """The shortest way to say one claim while a pair is talked about."""
        if item[0] == "who":
            if [one for one, _ in item[1:]] == list(PAIRS[pair]) and item[1][1] == known + 1:
                return ["another-both"]
            out = []
            for one, n in item[1:]:
                if one not in PAIRS[pair]:
                    return None
                place = "" if one == PAIRS[pair][0] else "-y"
                out += [f"another{place}"] if n == known + 1 else [f"back-to{place}", *self.number(n)]
                known = max(known, n)
            return out
        _, name, plain, said, before = item
        ways = [[], [NOBODY], [CLAUSE], [OTHER], [said[0]], list(said)]
        found = [[*(sign for one in given for sign in self.about(one)), *before, name if name in STANDS else (name, turned)]
                 for given in ways if len(given) <= len(plain) for turned in (False, True) if about_whom(plain, pair, turned, given) == said and not (turned and name in STANDS)]
        return min(found, key=len)

    def chosen(self):
        """The signs of each claim in the row, with the pairs that need the fewest."""
        known, highest = [], self.known
        for item in self.row:
            known.append(highest)
            if item[0] == "who" and type(item) is tuple:
                highest = max(highest, *(n for _, n in item[1:]))
        ways = {pair: (0, None) for pair in PAIRS}  # from the end: how many signs are needed from here on, and which come first
        for item, before in zip(reversed(self.row), reversed(known)):
            if type(item) is not tuple or item[0] not in ("who", "claim"):
                ways = {pair: (long + 1, ([item], pair, ways[pair])) for pair, (long, _) in ways.items()}
                continue
            stay = {}
            for pair in PAIRS:
                some = self.signs(item, pair, before)
                stay[pair] = (len(some) + ways[pair][0], (some, pair, ways[pair])) if some else (9e9, None)
            best = min(PAIRS, key=lambda pair: stay[pair][0])
            ways = {pair: stay[pair] if stay[pair][0] <= stay[best][0] + 1 else (stay[best][0] + 1, ([best, *stay[best][1][0]], best, stay[best][1][2])) for pair in PAIRS}
        out, (_, now) = [], ways["x-y"]
        while now:
            out.append(now[0])
            now = now[2][1]
        return out, highest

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


def by_text(latis, texts, known=1):
    """The signs of each text, and the highest number that someone has after them."""
    writer, claims = Writer(latis, known), []
    for n, text in enumerate(texts):
        tree = tree_of(latis, text) if isinstance(text, str) else folded(latis.parse(text))
        claims += [(n, some) for some in (tree[1:] if tree[0] == "&" else [tree])]
    owner, place = [], 0
    for tree in writer.side_by_side([some for _, some in claims]):
        writer.tree(tree)
        owner += [claims[place][0]] * (len(writer.row) - len(owner))
        place += len(tree) - 1 if tree[0] == "who" and type(tree[1]) is tuple and len(tree[1]) == 2 and type(tree[1][1]) is int else 1
    rows, highest = writer.chosen()
    out = [[] for _ in texts]
    for n, some in zip(owner, rows):
        out[n] += some
    return out, highest


def signs_of(latis, texts, known=1):
    """A sentence as signs, and the highest number that someone has after it."""
    out, highest = by_text(latis, texts, known)
    return [sign for some in out for sign in some], highest


def from_signs(latis, some, known=1):
    """Signs back into texts, and the highest number after them."""
    left, pair = list(some), "x-y"

    def take():
        if not left:
            raise Problem("the text stops too early")
        return left.pop(0)

    def number():
        n = ""
        while True:
            sign = take()
            if sign[0] not in signs().digit:
                raise Problem("a number doesn't end")
            n += str(signs().digit[sign[0]])
            if sign[1]:
                return n

    def is_pointer():
        at = 0
        while at < len(left) and latis.takes.get(left[at]) == 1:
            at += 1
        return at < len(left) and (left[at] in LONG or left[at] in ("below-0", "number-of") or left[at] in ("clause", "other") and at == 0)

    def about():
        sign = take()
        if sign in ("clause", "other"):
            return CLAUSE if sign == "clause" else OTHER
        if sign in LONG:
            return tree_of(latis, LONG[sign])
        if sign in ("below-0", "number-of"):
            return ("-" * (sign == "below-0") + number(),)
        return (sign, about())

    def over(before, tree):
        for sign in reversed(before):
            tree = ("not", ("potential", tree)) if sign == "cannot" else (sign, tree)
        return tree

    def claim():
        """The next claim."""
        nonlocal pair, known
        while left and left[0] in PAIRS:
            pair = take()
        given, before = [], []
        while is_pointer():
            given.append(about())
        while given and left and before_all(latis, left[0]):
            before.append(take())
        sign = take()
        if sign in ("another", "another-y", "another-both", "back-to", "back-to-y"):
            out = []
            for one in PAIRS[pair] if sign == "another-both" else PAIRS[pair][sign.endswith("-y"):][:1]:
                n = known + 1 if sign.startswith("another") else int(number())
                known = max(known, n)
                out.append(("equal", pointer(one), (str(-n),)))
            return out[0] if len(out) == 1 else ("&", *out)
        if sign == "only":
            return about()
        if sign == "is-it-so":
            said = claim()
            return ("or", said, ("not", said))
        if sign == "do-this":
            return ("want", AROUND, claim())
        if sign in ALL:
            return ("&", *(one for said in [claim() for _ in range(ALL[sign])] for one in (said[1:] if said[0] == "&" else [said])))
        if before_all(latis, sign):
            return over([sign], claim())
        name, turned = sign if type(sign) is tuple else (sign, False)
        if name not in latis.words and name not in getattr(latis, "made", {}):
            name = next((atom for atom, word in ATOMS.items() if word == name), name)
        elif name in latis.spelling:
            name = latis.find(name)
        plain = shape_of(latis, name)
        said = [claim() if one == CLAUSE else one for one in about_whom(plain, pair, turned, given)]
        if name not in latis.takes and name != "called":
            if said[1:] == [Y]:
                said.pop()
            if said == [X]:
                said = []
        return over(before, (name, *said))

    out = []
    while left:
        said = claim()
        out += said[1:] if said[0] == "&" else [said]
    return [text_from(tree) for tree in out], known


def write_each(latis, texts, known=1):
    """A sentence as glyphs, and the highest number that someone has after it."""
    some, known = signs_of(latis, texts, known)
    return [shape for sign in some for shape in signs().glyphs(sign)], known


def write(latis, *texts):
    """A sentence as glyphs. A text can also be a row of atoms."""
    return write_each(latis, texts)[0]


def from_cells(latis, cells, known=1):
    """The glyphs of a sentence back into texts, from nothing but their lines."""
    return from_signs(latis, signs().signs(cells), known)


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
    return meant(latis, from_cells(latis, write(latis, *texts))[0]) == meant(latis, texts)


def set_out(latis, sentences, width):
    """Sentences on one big grid, from side to side. After each sentence there is one empty cell. A row can end anywhere."""
    cells, known = [], 1
    for texts in sentences:
        some, known = write_each(latis, texts, known)
        cells += [*some, None]
    cells.pop()
    cells += [None] * (-len(cells) % width)
    return [cells[i:i + width] for i in range(0, len(cells), width)]


def read_page(latis, page):
    """The page back into sentences, from nothing but its cells."""
    sentences, glyphs, known = [], [], 1
    for cell in [*(cell for line in page for cell in line), None]:
        if cell is not None:
            glyphs.append(cell)
        elif glyphs:
            some, known = from_cells(latis, glyphs, known)
            sentences.append(some)
            glyphs = []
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


def pen(out):
    def put(x, y, step, shape, colour=INK, width=None):
        parts = [outline(shape)] if width is None else [outline([line], width / 2) for line in shape]  # a glyph, or lines that aren't one
        path = "".join("M" + "L".join(f"{x + a * step:.2f} {y + b * step:.2f}" for a, b in part) + "Z" for part in parts)
        out.append(f'<path d="{path}" fill="{colour}"/>')

    def text(x, y, words, size=15, colour=SOFT, anchor="start"):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{colour}">{words}</text>')

    return put, text


def page(name, out, width, height):
    (HERE / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="system-ui, sans-serif"><rect width="100%" height="100%" fill="{PAPER}"/>{"".join(out)}</svg>\n')
    print(f"wrote {name}")


def draw_page(put, page, x, y, step):
    """Puts a page into a drawing, and returns where it ends."""
    for i, line in enumerate(page):
        for j, shape in enumerate(line):
            if shape:
                put(x + j * 3 * step, y + i * 3 * step, step, shape)
    return y + len(page) * 3 * step


def draw_story(latis):
    """The whole story as it is written, and then every sentence next to its English."""
    out, lines = [], story(latis)
    put, text = pen(out)
    text(48, 56, "Rex and the snow", 24, INK)
    y = draw_page(put, set_out(latis, [words for _, words, _, _ in lines], WIDTH * 2), 48, 90, 16) + 50
    for english, words, _, says in lines:
        text(48 + WIDTH * 36 + 20, y + 10, english, 17, INK)
        text(48 + WIDTH * 36 + 20, y + 30, says, 12)
        text(48 + WIDTH * 36 + 20, y + 47, " ".join(words), 11)
        y = max(draw_page(put, set_out(latis, [words], WIDTH), 48, y, 12), y + 48) + 24
    page("grids-story.svg", out, 1360, y)


def legend(put, text, y):
    """All ideas and the grammar. Returns where it ends."""
    step = 11
    for title, some in (("Ideas: each line is one event", signs().idea), ("Grammar: the shapes that are the same upside down", signs().grammar)):
        text(48, y, title, 20, INK)
        for i, (name, shape) in enumerate(some.items()):
            x, top = 48 + i % 12 * 90, y + 34 + i // 12 * 76
            put(x, top, step, shape)
            text(x + step, top + 42, name, 12, anchor="middle")
        y += 34 + (len(some) - 1) // 12 * 76 + 100
    return y - 20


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
    for shape in shapes():
        wrong += [f"a shape {rule}" for rule in broken(shape)]
        edge = outline(shape)
        for axis, side in product((0, 1), (-0.09, 2.09)):  # its square's four sides: something must lie flat along each
            if not any(abs(a[axis] - side) + abs(b[axis] - side) < 1e-6 for a, b in zip(edge, edge[1:] + edge[:1])):
                wrong.append(f"the shape {sorted(shape)} doesn't lie flat against its square")
    every, known = signs(), set(shapes())
    for name, shape in [*every.idea.items(), *every.shape.items(), *every.grammar.items()]:
        if shape not in known:
            wrong.append(f"{name} {', '.join(broken(shape))}")
    for name, shape in every.grammar.items():
        if upside_down(shape) != shape:
            wrong.append(f"{name} is grammar, but isn't the same upside down")
    owner = {}
    for name, shape in [*every.grammar.items(), *every.shape.items()]:
        for way in {shape, upside_down(shape)}:
            if owner.setdefault(way, name) != name:
                wrong.append(f"{name} and {owner[way]} have the same lines")
    for name, some in latis.spelling.items():
        if unknown := [idea for idea in some if idea not in every.idea]:
            wrong.append(f"{name} is made of {', '.join(unknown)}, which {'are' if unknown[1:] else 'is'} not in {IDEAS.name}")
        elif name not in every.shape:
            if name not in every.row:
                wrong.append(f"{name} has too many ideas: four at most")
            elif every.joined[tuple(every.row[name][1:])] != name:
                wrong.append(f"{name} and {every.joined[tuple(every.row[name][1:])]} have the same ideas")
        elif odd := every.shape[name] - frozenset().union(*map(every.idea.get, some)):
            wrong.append(f"{name} has lines that no idea of it has: {code_of(odd)}")
    for name, row in latis.words.items():
        same[latis.meaning(row)].append(name)
        if latis.from_number(latis.number(row)) != row:
            wrong.append(f"{name} doesn't survive being a number")
        wrong += [f"{name} {rule}" for shape in write(latis, name) if shape for rule in broken(shape)]
        for how in (name, row):  # as a word, and as its atoms
            if not reads_back(latis, how):
                wrong.append(f"{name} can't be read back from its lines")
    lines = story(latis)
    for english, words, _, _ in lines:
        wrong += [f"'{english}' {rule}" for shape in write(latis, *words) if shape for rule in broken(shape)]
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
    print(f"The rules allow {len(known)} shapes. {len(every.names)} of them have a word, {len(every.grammar)} as grammar, and the others are events without a name.")
    print(f"{len(latis.words)} words from {len(latis.atoms)} atoms and their opposites")
    print(f"More than {LONGEST} atoms: {', '.join(n for n, row in latis.words.items() if len(row) > LONGEST) or 'none'}")
    print(f"{len(lines)} sentences, {sum(len(write(latis, *words)) for _, words, _, _ in lines) / len(lines):.1f} glyphs long on average")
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
    print(f"  ideas:       {' '.join(latis.spelling.get(name, ['none of its own']))}")
    for line in in_time(signs().shape.get(name, ())):  # none, if it's written as a row of ideas
        print(f"    {event(line)}")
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
        return print(f"{args[1]}: {' '.join(row)}  ({len(row)} atoms, {len(write(latis, args[1]))} glyphs)")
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
