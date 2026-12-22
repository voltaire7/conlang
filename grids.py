#!/usr/bin/env python3
"""Latis on 3 by 3 grids: three atoms in a grid, and a word is a row of grids.

  grids.py                 check every word in grids.txt, and the story in grids-story.txt
  grids.py show WORD       a word, its number and its opposite
  grids.py read NUMBER     a number back into atoms
  grids.py read ATOMS...   whether a row of atoms can be read, and how
  grids.py draw            draw the atoms and all words (grids.svg),
                           and the story (grids-story.svg)
"""
import re
import sys
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, count, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE / "grids.txt"
STORY = HERE / "grids-story.txt"
LONGEST = 10
SWAPS = {"same", "different", "joined", "apart", "both", "either"}  # the order of what these take says nothing


class Problem(Exception):
    pass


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
        self.parse(row.split())
        self.words[name], self.says[name] = row.split(), says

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
            taken = [settle(t) for t in tree[1:]]
            return (tree[0], *(sorted(taken) if tree[0] in SWAPS else taken))

        return settle(self.parse(row))

    def about(self, text):
        """The atoms of a word in a sentence: cold, or cold(outside it), or dog(that, it)."""
        match = re.fullmatch(r"([^\s()]+)(?:\(([^()]+)\))?", text)
        if not match:
            raise Problem(f"can't read '{text}'")
        name, inside = match.groups()
        if name not in self.words:
            raise Problem(f"I don't know the word '{name}'")
        given = [part.split() for part in inside.split(",")] if inside else []
        if len(given) > 2:
            raise Problem(f"'{text}' can only say what 'it' and 'that' are")
        for part in given:
            self.parse(part)
        instead = dict(zip(("it", "that"), given))
        if missing := [slot for slot in instead if slot not in self.words[name]]:
            raise Problem(f"'{name}' has no '{missing[0]}' to replace")
        return [atom for slot in self.words[name] for atom in instead.get(slot, [slot])]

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


def primes():
    found = []
    for n in count(2):
        if all(n % p for p in found):
            found.append(n)
            yield n


# ---- Glyphs: the rules in AGENTS.md make every shape, and nothing is drawn by hand ----
#
# A grid is 3 by 3 points, and holds three atoms, one in each direction:
# the first in its level lines, the second in its upright lines, the third in
# its slanted ones. An atom is a number from 0 to 15, so it has two halves
# from 0 to 3, and each half is seen in its own half of the grid:
#
#   level     left half, right half:  0 none, 1 bottom, 2 top, 3 middle
#   upright   top half, bottom half:  0 none, 1 right, 2 left, 3 middle
#             If there are two lines, the one that is missing counts.
#             All three count as none.
#   slanted   left half, right half:  0 //, 1 /\, 2 \/, 3 \\ (upper, then lower)
#             If only the upper one is there, the lower one leans the same way.
#             If only the lower one is there, the upper one leans the other way.
#             None at all counts as //.
#
# The number of an opposite is 15 minus its atom's: top is bottom, left is
# right, middle is none, and / is \.

PER_GRID = 3
INK, SOFT, PAPER = "#5dff62", "#3f8f49", "#000000"
POINTS = list(product(range(3), repeat=2))
LINES = [(a, b) for a, b in combinations(POINTS, 2) if max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1]


def pieces(shape):
    rest, out = list(shape), 0
    while rest:
        out += 1
        joined = set(rest.pop())
        while near := [a for a in rest if joined & set(a)]:
            joined |= {p for a in near for p in a}
            rest = [a for a in rest if a not in near]
    return out


def broken(shape):
    """The rules in AGENTS.md that a shape breaks."""
    out, points = [], {p for a in shape for p in a}
    middles = [(a[0] + b[0], a[1] + b[1]) for a, b in shape]
    if pieces(shape) != 1:
        out.append("isn't joined up")
    if len(set(middles)) < len(middles):
        out.append("has lines that cross")
    if any({p[k] for p in points} != {0, 1, 2} for k in (0, 1)):
        out.append("doesn't fill the grid")
    if not 3 <= len(shape) <= 8 or not set(shape) <= set(LINES):
        out.append("doesn't have 3 to 8 lines between neighbours")
    if any(set(combinations(three, 2)) <= shape for three in combinations(sorted(points), 3)):
        out.append("has a small triangle")
    return out


def level(shape, half):
    top, middle, bottom = (((half, y), (half + 1, y)) in shape for y in range(3))
    return 2 * (top ^ middle) + (middle ^ bottom)


def upright(shape, half):
    left, middle, right = (((x, half), (x, half + 1)) in shape for x in range(3))
    return 2 * (left ^ middle) + (middle ^ right)


def slanted(shape, half):
    def lean(y):
        return 0 if ((half, y + 1), (half + 1, y)) in shape else 1 if ((half, y), (half + 1, y + 1)) in shape else None

    upper, lower = lean(0), lean(1)
    if upper is None:
        upper = 0 if lower is None else 1 - lower
    if lower is None:
        lower = upper if lean(0) is not None else 0
    return 2 * upper + lower


def numbers(shape):
    """The three atoms in a shape, as numbers."""
    return tuple(4 * see(shape, 0) + see(shape, 1) for see in (level, upright, slanted))


def beauty(shape):
    """Which of the shapes with the same meaning to draw: about six lines, then few loose ends."""
    ends = Counter(p for a in shape for p in a)
    return abs(len(shape) - 6), sum(n == 1 for n in ends.values()), sorted(shape)


@cache
def glyphs():
    """Every shape the rules allow, and for each three atoms the best of them."""
    found, size = {}, 0
    crossed = [{a, b} for a, b in combinations(LINES, 2) if all(a[0][k] + a[1][k] == b[0][k] + b[1][k] for k in (0, 1))]
    triangles = [{*combinations(t, 2)} for t in combinations(POINTS, 3) if {*combinations(t, 2)} <= set(LINES)]
    bit = {a: 1 << i for i, a in enumerate(LINES)}
    never = [sum(bit[a] for a in some) for some in crossed + triangles]
    sides = [sum(bit[a] for a in LINES if any(p[k] == edge for p in a)) for k in (0, 1) for edge in (0, 2)]

    def grow(start, lines, mask):
        nonlocal size
        if len(lines) >= 3 and all(mask & side for side in sides) and pieces(lines) == 1:
            size += 1
            shape = frozenset(lines)
            key = numbers(shape)
            if key not in found or beauty(shape) < beauty(found[key]):
                found[key] = shape
        if len(lines) < 8:
            for i in range(start, len(LINES)):
                new = mask | 1 << i
                if not any(new & some == some for some in never):
                    grow(i + 1, [*lines, LINES[i]], new)

    grow(0, [], 0)
    return found, size


def atom_numbers(latis):
    """An atom's number is its place in the table, and its opposite's is 15 minus that."""
    if len(latis.atoms) > 8:
        raise Problem("a grid has room for 8 atoms and their opposites, not more")
    return {name: n for i, pair in enumerate(latis.atoms) for name, n in zip(pair, (i, 15 - i))}


@cache
def fill(some):
    """The best shape for three atoms, or for fewer: then what is left can be anything."""
    found, _ = glyphs()
    return min((found[some + rest] for rest in product(range(16), repeat=PER_GRID - len(some))), key=beauty)


def write(latis, row):
    """A row of atoms as grids."""
    number = atom_numbers(latis)
    codes = [number[atom] for atom in row]
    return [fill(tuple(codes[i : i + PER_GRID])) for i in range(0, len(codes), PER_GRID)]


def from_grids(latis, drawn):
    """Lines back into atoms. A word is over when every atom has what it takes, and what comes after that says nothing."""
    names, row, open_places = {n: a for a, n in atom_numbers(latis).items()}, [], 1
    for n in (n for shape in drawn for n in numbers(shape)):
        if not open_places:
            break
        row.append(names[n])
        open_places += latis.takes[names[n]] - 1
    latis.parse(row)
    return row


def read_all(latis, drawn):
    """A row of grids into words, without any spaces: a word ends when its atoms have what they take."""
    names, words, row, open_places = {n: a for a, n in atom_numbers(latis).items()}, [], [], 1
    for shape in drawn:
        for n in numbers(shape):
            row.append(names[n])
            open_places += latis.takes[names[n]] - 1
            if not open_places:
                words.append(row)
                row, open_places = [], 1
                break
    if row:
        raise Problem("the last word isn't finished")
    return words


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
            words = re.findall(r"[^\s(]+(?:\([^)]*\))?", match[2])
            out.append((match[1], words, [latis.about(word) for word in words], match[3]))
        except Problem as problem:
            raise Problem(f"{STORY.name} line {number}: {problem}") from None
    return out


def pen(out):
    def put(x, y, step, shape, colour=INK, width=0.25):
        path = "".join(f"M{x + a[0] * step:.1f} {y + a[1] * step:.1f}L{x + b[0] * step:.1f} {y + b[1] * step:.1f}" for a, b in sorted(shape))
        out.append(f'<path d="{path}" stroke="{colour}" stroke-width="{step * width:.1f}"/>')

    def text(x, y, words, size=15, colour=SOFT, anchor="start"):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{colour}" stroke="none">{words}</text>')

    return put, text


def page(name, out, width, height):
    (HERE / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" fill="none" stroke-linecap="round" stroke-linejoin="round" font-family="system-ui, sans-serif"><rect width="100%" height="100%" fill="{PAPER}"/>{"".join(out)}</svg>\n')
    print(f"wrote {name}")


def draw_story(latis):
    out = []
    put, text = pen(out)
    text(48, 60, "Rex and the snow", 24, INK)
    y = 98
    for english, words, rows, says in story(latis):
        x = 48
        for row in rows:
            for shape in write(latis, row):
                put(x, y, 28, shape)
                x += 69
            x += 26
        text(620, y + 18, english, 19, INK)
        text(620, y + 39, says, 14)
        text(620, y + 57, " ".join(words), 12)
        y += 100
    page("grids-story.svg", out, 1200, y)


def draw(latis):
    out = []
    put, text = pen(out)
    text(48, 56, "Words", 24, INK)
    half = (len(latis.words) + 1) // 2
    for i, (name, row) in enumerate(latis.words.items()):
        x, y = 48 + i // half * 560, 88 + i % half * 84
        for j, shape in enumerate(write(latis, row)):
            put(x + j * 62, y, 25, shape)
        text(x + 262, y + 22, name, 19, INK)
        text(x + 262, y + 43, " ".join(row), 11)
    y = 88 + half * 84 + 40
    text(48, y, "Atoms: the 1st in a grid is in its level lines, the 2nd in its upright lines, the 3rd in its slanted lines", 20, INK)
    level_at = {0: [], 1: [2], 2: [0], 3: [1]}
    for i, (name, n) in enumerate(atom_numbers(latis).items()):
        x, top = 48 + i // 2 * 136, y + 34 + i % 2 * 112
        parts = [
            [((h, k), (h + 1, k)) for h, v in enumerate(divmod(n, 4)) for k in level_at[v]],
            [((k, h), (k, h + 1)) for h, v in enumerate(divmod(n, 4)) for k in level_at[v]],
            [((h, k), (h + 1, k + 1)) if lean else ((h, k + 1), (h + 1, k)) for h, v in enumerate(divmod(n, 4)) for k, lean in enumerate(divmod(v, 2))],
        ]
        for j, part in enumerate(parts):
            put(x + j * 40, top, 14, LINES, "#123216", 0.05)
            put(x + j * 40, top, 14, part, INK, 0.22)
        text(x + 54, top + 52, name, 14, anchor="middle")
    height = y + 34 + 224
    page("grids.svg", out, 1290, height)


# ---- Checking ----


def check(latis):
    wrong, same, drawn = [], defaultdict(list), defaultdict(list)
    found, size = glyphs()
    for key in product(range(16), repeat=PER_GRID):
        if key not in found:
            wrong.append(f"no shape for {key}")
            continue
        wrong += [f"the shape for {key} {rule}" for rule in broken(found[key])]
        if numbers(found[key]) != key:
            wrong.append(f"the shape for {key} reads as {numbers(found[key])}")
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
        whole = [shape for row in rows for shape in write(latis, row)]
        wrong += [f"'{english}' {rule}" for shape in whole for rule in broken(shape)]
        if read_all(latis, whole) != rows:
            wrong.append(f"'{english}' can't be read back from its lines")
    wrong += [f"{' and '.join(names)} mean the same" for names in same.values() if len(names) > 1]
    wrong += [f"{' and '.join(names)} look the same" for names in drawn.values() if len(names) > 1]
    print(f"The rules allow {size} shapes. All {len(found)} rows of three atoms have one, and it reads back.")
    print(f"{len(latis.words)} words from {len(latis.atoms)} atoms and their opposites, {grids_used / len(latis.words):.1f} grids long on average")
    print(f"More than {LONGEST} atoms: {', '.join(n for n, row in latis.words.items() if len(row) > LONGEST) or 'none'}")
    print(f"{len(lines)} sentences, {sum(len(write(latis, row)) for _, _, rows, _ in lines for row in rows) / len(lines):.1f} grids long on average")
    used = {atom for row in latis.words.values() for atom in row}
    print(f"Atoms that no word uses: {', '.join(a for pair in latis.atoms for a in pair if a not in used) or 'none'}")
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
    if len(args) == 2 and args[0] == "show":
        return show(latis, args[1])
    if len(args) > 1 and args[0] == "read":
        return read(latis, *args[1:])
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.set_int_max_str_digits(0)
    try:
        sys.exit(main(sys.argv[1:]) or 0)
    except Problem as problem:
        print(f"Problem: {problem}", file=sys.stderr)
        sys.exit(2)
