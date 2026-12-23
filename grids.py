#!/usr/bin/env python3
"""Latis on 3 by 3 grids: a glyph fills a grid and holds two to six atoms, and a word is a row of them.

  grids.py                 check every word in grids.txt, and the story in grids-story.txt
  grids.py show WORD       a word, its number and its opposite
  grids.py read NUMBER     a number back into atoms
  grids.py clash TEXT      whether a text contradicts itself: "young / stay old"
  grids.py count N         a number as a row of atoms
  grids.py read ATOMS...   whether a row of atoms can be read, and how
  grids.py draw            draw the atoms and all words (grids.svg),
                           and the story (grids-story.svg)
"""
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from heapq import heappop, heappush
from itertools import combinations, count, product
from math import atan2, hypot, inf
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
# A grid is 3 by 3 points, and holds two to six atoms. The first is in its level
# lines and the second in its upright lines.
#
# Many shapes show the same two atoms, and what follows is in which of them it is.
# The simplest shape means the two atoms and nothing more. The next simplest adds
# the likeliest atoms after them, and so on, until every shape that the rules allow
# has a meaning. LIKELY says how surprising each atom is after each other one.
#
# An atom is a number from 0 to 15, so it has two halves from 0 to 3, and each
# half is seen in its own half of the grid. There are three places for a line
# there, and what counts is the odd one out: the only one that is drawn, or the
# only one that is missing.
#
#   level     left half, right half:  0 none, 1 bottom, 2 top, 3 middle
#   upright   top half, bottom half:  0 none, 1 right, 2 left, 3 middle
#
# The number of an opposite is 15 minus its atom's: top is bottom, left is
# right, and middle is none.

# How surprising one atom is after another, from 1 to 9: a row for each atom, a column for
# what follows, both by number. "translate.py weigh" worked it out from the dictionary and
# the test sentences. Changing it changes what the glyphs mean.
LIKELY = """
3344445376463665
3783923999396964
7623385799832867
2547935699395633
3944929999295994
1796949899295992
5481829499349945
9137498989949459
9267495599957819
2398949599194893
1695959799396892
2995929998294993
2738929699398923
4256932699625866
1894935899599994
6344435286453665
""".split()
WIDTH = 13  # cells in a row of text
INK, SOFT, PAPER = "#5dff62", "#3f8f49", "#000000"
POINTS = list(product(range(3), repeat=2))
LINES = [(a, b) for a, b in combinations(POINTS, 2) if max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1]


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


def effort(shape):
    return 2 * len(shape) + 3 * sharp(shape)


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


def odd_one_out(first, second, third):
    return 2 * (first ^ second) + (second ^ third)


def level(shape, half):
    return odd_one_out(*(((half, y), (half + 1, y)) in shape for y in range(3)))


def upright(shape, half):
    return odd_one_out(*(((x, half), (x, half + 1)) in shape for x in range(3)))


def numbers(shape):
    """The two atoms in a shape, as numbers."""
    return tuple(4 * see(shape, 0) + see(shape, 1) for see in (level, upright))


def beauty(shape):
    """Which of the shapes with the same meaning to draw: the simplest, with the most loose ends."""
    ends = sum(len(ways) == 1 for ways in meeting(shape).values())
    return effort(shape), -ends, sorted(shape)


@cache
def glyphs():
    """Every shape the rules allow, by the two atoms it shows, simplest first."""
    found = defaultdict(list)
    crossed = {a: {b for b in LINES if b != a and all(a[0][k] + a[1][k] == b[0][k] + b[1][k] for k in (0, 1))} for a in LINES}

    def grow(start, lines, group):
        if len(lines) >= 3 and len({p for line in lines for p in line}) == len(lines) + 1:  # joined up
            shape = frozenset(lines)
            if not broken(shape):
                found[numbers(shape)].append(shape)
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
    return {key: sorted(shapes, key=beauty) for key, shapes in found.items()}


def rows_after(pair):
    """The rows of atoms that start with these two, likeliest first, without end."""
    waiting = [(0, 2, pair)]
    while True:
        cost, size, row = heappop(waiting)
        yield row
        for n in range(16):
            heappush(waiting, (cost + int(LIKELY[row[-1]][n]), size + 1, (*row, n)))


@cache
def meanings():
    """What each shape means, as numbers of atoms."""
    return {shape: row for pair, shapes in glyphs().items() for shape, row in zip(shapes, rows_after(pair))}


@cache
def shapes():
    """The shape for each row of atoms that has one."""
    return {row: shape for shape, row in meanings().items()}


def atom_numbers(latis):
    """An atom's number is its place in the table, and its opposite's is 15 minus that."""
    if len(latis.atoms) > 8:
        raise Problem("a grid has room for 8 atoms and their opposites, not more")
    return {name: n for i, pair in enumerate(latis.atoms) for name, n in zip(pair, (i, 15 - i))}


@cache
def fill(some):
    """The shape for a row of atoms, or for a single one at the end of a word: then the second can be anything."""
    return shapes()[some] if len(some) > 1 else min((shapes()[*some, n] for n in range(16)), key=beauty)


@cache
def cut(row):
    """A row of numbers in as few glyphs as possible, and then in the simplest."""
    longest = max(map(len, shapes()))
    best = [(0, 0, ())] * (len(row) + 1)  # for what is left from each place on: glyphs, effort, the parts
    for i in reversed(range(len(row))):
        ways = []
        for end in range(i + 1, min(i + longest, len(row)) + 1):
            part = row[i:end]
            if part in shapes() or end == i + 1 == len(row):
                needed, work, rest = best[end]
                ways.append((needed + 1, work + effort(fill(part)), (part, *rest)))
        best[i] = min(ways) if ways else (inf, 0, ())
    return best[0][2]


def write(latis, row):
    """A row of atoms as grids."""
    number = atom_numbers(latis)
    return [fill(part) for part in cut(tuple(number[atom] for atom in row))]


def from_grids(latis, drawn):
    """Lines back into atoms. A word is over when every atom has what it takes, and what comes after that says nothing."""
    names, row, open_places = {n: a for a, n in atom_numbers(latis).items()}, [], 1
    for n in (n for shape in drawn for n in meanings()[shape]):
        if not open_places:
            break
        row.append(names[n])
        open_places += latis.takes[names[n]] - 1
    latis.parse(row)
    return row


def set_out(latis, sentences, width):
    """Sentences on one big grid. Every cell is a glyph, or empty: that is a space. An empty row ends a sentence."""
    page = []
    for rows in sentences:
        line = []
        for row in rows:
            word = write(latis, row)
            if len(word) > width:
                raise Problem(f"a word needs {len(word)} cells, and a row has {width}")
            if len(line) + len(word) + bool(line) > width:
                page.append(line)
                line = []
            line = [*line, *([None] if line else []), *word]
        page += [line, []]
    return [line + [None] * (width - len(line)) for line in page[:-1]]


def read_page(latis, page):
    """The page back into sentences, from nothing but its cells."""
    names, sentences, words = {n: a for a, n in atom_numbers(latis).items()}, [], []
    for line in [*page, [None]]:
        if not any(line):
            sentences.append(words)
            words = []
            continue
        row, open_places = [], 1
        for cell in [*line, None]:
            if cell is None:
                if row:
                    raise Problem("there is a space inside a word")
                continue
            for n in meanings()[cell]:
                row.append(names[n])
                open_places += latis.takes[names[n]] - 1
                if not open_places:
                    words.append(row)
                    row, open_places = [], 1
                    break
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


def draw_story(latis):
    out, step, lines = [], 16, story(latis)
    put, text = pen(out)
    text(48, 56, "Rex and the snow", 24, INK)
    page_ = set_out(latis, [rows for _, _, rows, _ in lines], WIDTH)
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


def legend(latis, put, text, y):
    """All atoms, and how to see them in a grid."""
    text(48, y, "Atoms: the 1st in a glyph is in its level lines, the 2nd in its upright lines. In each half, look for the odd one out", 20, INK)
    level_at = {0: [], 1: [2], 2: [0], 3: [1]}
    for i, (name, n) in enumerate(atom_numbers(latis).items()):
        x, top = 48 + i // 2 * 124, y + 34 + i % 2 * 112
        parts = [
            [((h, k), (h + 1, k)) for h, v in enumerate(divmod(n, 4)) for k in level_at[v]],
            [((k, h), (k, h + 1)) for h, v in enumerate(divmod(n, 4)) for k in level_at[v]],
        ]
        for j, part in enumerate(parts):
            put(x + j * 44, top, 14, LINES, "#123216", 0.05)
            put(x + j * 44, top, 14, part, INK, 0.22)
        text(x + 36, top + 52, name, 14, anchor="middle")


def draw(latis):
    out = []
    put, text = pen(out)
    text(48, 56, "Words", 24, INK)
    half = (len(latis.words) + 1) // 2
    words, x = list(latis.words.items()), 48
    for column in (words[:half], words[half:]):
        beside = x + max(len(write(latis, row)) for _, row in column) * 36 + 24  # no word is under a caption
        for i, (name, row) in enumerate(column):
            y = 88 + i * 60
            for j, shape in enumerate(write(latis, row)):
                put(x + j * 36, y, 12, shape)
            text(beside, y + 11, name, 17, INK)
            text(beside, y + 29, latis.says[name], 12)
        x = beside + max(len(latis.says[name]) for name, _ in column) * 6.4 + 40
    y = 88 + half * 60 + 40
    legend(latis, put, text, y)
    height = y + 34 + 224
    page("grids.svg", out, max(round(x), 1090), height)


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
    wrong, same, drawn = [], defaultdict(list), defaultdict(list)
    for key in product(range(16), repeat=2):
        if fill(key) != glyphs()[key][0]:
            wrong.append(f"the simplest shape for {key} means more than that")
    if len(shapes()) != len(meanings()):
        wrong.append("two shapes mean the same")
    for shape, row in meanings().items():
        wrong += [f"the shape for {row} {rule}" for rule in broken(shape)]
        if numbers(shape) != row[:2]:
            wrong.append(f"the shape for {row} reads as {numbers(shape)}")
        edge = outline(shape)
        for axis, side in product((0, 1), (-0.09, 2.09)):  # its square's four sides: something must lie flat along each
            if not any(abs(a[axis] - side) + abs(b[axis] - side) < 1e-6 for a, b in zip(edge, edge[1:] + edge[:1])):
                wrong.append(f"the shape for {row} doesn't lie flat against its square")
    grids_used = 0
    for name, row in latis.words.items():
        same[latis.meaning(row)].append(name)
        if latis.from_number(latis.number(row)) != row:
            wrong.append(f"{name} doesn't survive being a number")
        word = write(latis, row)
        grids_used += len(word)
        drawn[tuple(word)].append(name)
        wrong += [f"{name} {rule}" for shape in word for rule in broken(shape)]
        if from_grids(latis, word) != row:
            wrong.append(f"{name} can't be read back from its lines")
    lines = story(latis)
    for english, _, rows, _ in lines:
        wrong += [f"'{english}' {rule}" for row in rows for shape in write(latis, row) for rule in broken(shape)]
    text = [rows for _, _, rows, _ in lines]
    if read_page(latis, set_out(latis, text, WIDTH)) != text:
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
    wrong += [f"{' and '.join(names)} look the same" for names in drawn.values() if len(names) > 1]
    print(f"The rules allow {len(meanings())} shapes. Every one of them means a row of {min(map(len, shapes()))} to {max(map(len, shapes()))} atoms, and reads back.")
    print(f"Lines in a glyph: {sum(map(len, meanings())) / len(meanings()):.1f} on average")
    print(f"{len(latis.words)} words from {len(latis.atoms)} atoms and their opposites, {grids_used / len(latis.words):.1f} glyphs long on average")
    print(f"More than {LONGEST} atoms: {', '.join(n for n, row in latis.words.items() if len(row) > LONGEST) or 'none'}")
    print(f"{len(lines)} sentences, {sum(len(write(latis, row)) for _, _, rows, _ in lines for row in rows) / len(lines):.1f} grids long on average")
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
        return print(f"{args[1]}: {' '.join(row)}  ({len(row)} atoms, {len(write(latis, row))} grids)")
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
