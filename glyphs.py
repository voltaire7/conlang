#!/usr/bin/env python3
"""The signs of Latis: how a glyph is read, and which sign means what.

  glyphs.py               check every sign and every phrase
  glyphs.py show WORD     what the lines of a word say
  glyphs.py read ROW      what a row of signs is made of: "old man : sea see"
  glyphs.py try PATHS     whether a shape is free for a new sign: "B>O I>A"
  glyphs.py draw          draw all signs (glyphs.svg) and the texts (texts.svg)

A glyph is a compass. Its centre is the thing itself, and each line is one step
from there. Only its direction counts:

  R really is     O around it     M more
  B before it        it           A after it
  L less          I inside it     C could be

Steps add up: B>O is what was around it before. Branches are all true together. Half
a turn makes the opposite of every line.
"""
import re
import sys
from collections import defaultdict
from functools import cache
from itertools import combinations, product
from math import atan2, hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIGNS, PHRASES, TEXTS = HERE / "glyphs.txt", HERE / "phrases.txt", HERE / "texts.txt"
WIDTH = 13  # cells in a row of text
INK, SOFT, PAPER = "#5dff62", "#3f8f49", "#000000"
POINTS = list(product(range(3), repeat=2))
LINES = [(a, b) for a, b in combinations(POINTS, 2) if max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1]
CENTRE = (1, 1)
STEPS = {"O": (0, -1), "I": (0, 1), "B": (-1, 0), "A": (1, 0), "M": (1, -1), "L": (-1, 1), "C": (1, 1), "R": (-1, -1)}
SAYS = {"O": "around", "I": "inside", "B": "before", "A": "after", "M": "more", "L": "less", "C": "could be", "R": "really is"}
TURNED = dict(zip("OIBAMLCR", "IOABLMRC"))
DIGITS = "zero one two three four five six seven eight nine".split()
NAMES = {"toward": "to", "everything": "all", "connections": "with"}  # what the signs of some words in the dictionary are called
CLOSE = 2  # two signs differ in at least this many lines
LONGEST = 4  # words in a phrase


class Problem(Exception):
    pass


# ---- Shapes ----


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
    if CENTRE not in points:
        out.append("doesn't go through the centre")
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


# ---- The compass ----


def shape_of(code):
    """The lines of "B>O A": from the centre, one step at a time."""
    out = set()
    for path in code.split():
        at = CENTRE
        for step in path.split(">"):
            if step not in STEPS:
                raise Problem(f"'{step}' isn't a direction")
            to = at[0] + STEPS[step][0], at[1] + STEPS[step][1]
            if to not in POINTS:
                raise Problem(f"'{path}' leaves the grid")
            out.add(tuple(sorted((at, to))))
            at = to
    return frozenset(out)


def branches(shape):
    """A shape as a tree of steps, from the centre: [(direction, branches)]."""
    def grow(at, seen):
        out = []
        for step, (x, y) in STEPS.items():
            to = at[0] + x, at[1] + y
            if to not in seen and tuple(sorted((at, to))) in shape:
                out.append((step, grow(to, seen | {to})))
        return out
    return grow(CENTRE, {CENTRE})


def paths(shape):
    def walk(tree):
        return [[step, *rest] for step, more in tree for rest in (walk(more) or [[]])]
    return walk(branches(shape))


def code_of(shape):
    return " ".join(">".join(path) for path in paths(shape))


def caption(shape):
    """What the lines of a glyph say: "before, around; after"."""
    return "; ".join(", ".join(SAYS[step] for step in path) for path in paths(shape))


def half_turn(shape):
    """Every step the other way: the opposite."""
    return frozenset(tuple(sorted((2 - x, 2 - y) for x, y in line)) for line in shape)


# ---- Signs ----


def table(path):
    """Lines like "name = something", with the last heading above each."""
    title = ""
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if line.startswith("## "):
            title = line[3:].strip()
        elif line and line[0] != "#":
            name, _, rest = line.partition(" = ")
            if not rest:
                raise Problem(f"{path.name} line {number}: expected 'name = ...'")
            yield title, name.strip(), rest.strip()


class Signs:
    """What every glyph means, from glyphs.txt, and the words that are phrases, from phrases.txt."""

    def __init__(self):
        self.shape, self.kind, self.phrase, self.turned, self.says = {}, {}, {}, {}, {}
        for title, name, code in table(SIGNS):
            if name in self.shape:
                raise Problem(f"{SIGNS.name}: {name} is there twice")
            code, _, says = code.partition(" | ")
            if says:
                self.says[name] = says
            turned = code.removeprefix("turned ")
            if turned != code and turned not in self.shape:
                raise Problem(f"{SIGNS.name}: {name} is {turned} turned, but that comes later or not at all")
            if name.endswith(">"):
                self.says[name] = self.says[name[:-1]] + ", said after the claim"
            self.shape[name], self.kind[name] = half_turn(self.shape[turned]) if turned != code else shape_of(code), title
            if turned != code:
                self.turned[name] = turned
        for _, name, some in table(PHRASES):
            self.phrase[name] = tuple(some.split())
        self.name = {shape: name for name, shape in self.shape.items()}
        self.meant = {some: name for name, some in self.phrase.items()}

    def row(self, name):
        """A word as signs: one, or the few that say it."""
        name = NAMES.get(name, name)
        return (name,) if name in self.shape else self.phrase.get(name)

    def shapes(self, row):
        if unknown := [name for name in row if name not in self.shape]:
            raise Problem(f"no sign is called {', '.join(unknown)}")
        return [self.shape[name] for name in row]

    def read(self, shapes):
        """Glyphs back into the names of their signs."""
        return [self.name[shape] for shape in shapes]

    def opposite(self, name):
        """The sign that is this one after half a turn, if there is one."""
        return self.name.get(half_turn(self.shape[name]))


@cache
def signs():
    return Signs()


def set_out(rows, width=WIDTH):
    """Sentences on one big grid. After each one there is one empty cell, and a line can end anywhere."""
    cells = [cell for row in rows for cell in [*signs().shapes(row), None]][:-1]
    cells += [None] * (-len(cells) % width)
    return [cells[i:i + width] for i in range(0, len(cells), width)]


def read_page(page):
    """The page back into sentences, from nothing but its cells."""
    out = [[]]
    for cell in (cell for line in page for cell in line):
        if cell is None:
            out.append([])
        else:
            out[-1].append(signs().name[cell])
    return [row for row in out if row]


def groups(row):
    """What a row of signs is made of: who, the claim, what is said, and the links that follow it."""
    who, claim, said, links, deep, at = [], [], [], [], 0, None
    for sign in row:
        if deep == 0 and sign.endswith(">"):
            links.append([sign])
            at = links[-1]
        elif at is not None:
            at.append(sign)
        elif deep == 0 and (sign in CLAIM or sign == ":") and not said:
            claim.append(sign)
        else:
            (said if claim else who).append(sign)
        deep += (sign == "[") - (sign == "]")
    if not claim and len(who) > 1:  # no claim sign: the last word is what is said, or all that follows a word like "I"
        cut = 1 if who[0] in ALONE else last(who)
        who, said = who[:cut], who[cut:]
    return who, claim, said, links


def last(row):
    """Where the last word or pack of a row begins. What a deed says, "know [ ... ]", goes with the deed."""
    deep, k = 0, len(row)
    closed = row.count("[") - row.count("]")  # packs that end with the sentence
    deep = closed
    if closed:
        k = next(i for i, sign in enumerate(row) if sign == "[")
        return max(k - 1, 1)
    while k:
        k -= 1
        deep += (row[k] == "]") - (row[k] == "[")
        if deep == 0 and not (row[k] == "[" and k > 0 and row[k - 1] in ALONE):
            return max(k, 1)
    return 1


CLAIM = ("is-it-so", "was", "is", "will-be", "not", "never", "can", "must", "want")
ALONE = ("I", "you", "we", "this", "someone", "who", "none", "all")


# ---- Drawing ----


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


def legend(put, text, y, kinds=None):
    """The signs. Returns where they end."""
    step, every = 11, signs()
    for title in dict.fromkeys(every.kind.values()):
        some = [name for name, kind in every.kind.items() if kind == title]
        if kinds and title not in kinds:
            continue
        text(48, y, title, 20, INK)
        for i, name in enumerate(some):
            x, top = 48 + i % 12 * 90, y + 34 + i // 12 * 76
            put(x, top, step, every.shape[name])
            text(x + step, top + 42, written(name), 12, anchor="middle")
        y += 34 + (len(some) - 1) // 12 * 76 + 100
    return y - 20


def written(name):
    """How a sign is shown to people: in> as in→."""
    return name.replace(">", "→").replace("-", " ") if name.endswith(">") else name.replace("-", " ")


def draw():
    out = []
    put, text = pen(out)
    page("glyphs.svg", out, 1160, legend(put, text, 56))
    out = []
    put, text = pen(out)
    y = 56
    for k, (title, lines) in enumerate(texts()):
        text(48, y, title, 24, INK)
        y += 34
        if k == 0:  # the whole story, as it is written
            y = draw_page(put, set_out([row for row, _ in lines], 23), 48, y, 16) + 50
        for row, english in lines:
            text(48 + WIDTH * 36 + 20, y + 14, english, 17, INK)
            text(48 + WIDTH * 36 + 20, y + 34, " ".join(map(written, row)), 12)
            y = max(draw_page(put, set_out([row]), 48, y, 12), y + 36) + 24
        y += 40
    page("texts.svg", out, 1200, y)


# ---- Checking ----


def texts():
    """The texts in texts.txt: [(title, [(signs, English)])]."""
    out = []
    for number, line in enumerate(TEXTS.read_text().splitlines(), 1):
        if line.startswith("# "):
            out.append((line[2:], []))
        elif line.strip():
            row, bar, english = line.partition(" | ")
            if not bar or not out:
                raise Problem(f"{TEXTS.name} line {number}: expected 'signs | English'")
            out[-1][1].append((row.split(), english))
    return out


def checked(row):
    """What is wrong with a row of signs: only the brackets at its end may be left out."""
    deep, out = 0, []
    for k, sign in enumerate(row):
        deep += (sign == "[") - (sign == "]")
        if deep < 0:
            out.append("closes a pack that never began")
            break
        if sign == "[" and row[k + 1:k + 2] in ([], ["]"]):
            out.append("has an empty pack")
    if row and row[-1] == "]":
        out.append("closes a pack at its end")
    if row and row[-1].endswith(">"):
        out.append(f"ends with {row[-1]}, which has to link something")
    return out


def check():
    wrong, every, allowed = [], signs(), set(shapes())
    for shape in allowed:
        edge = outline(shape)
        for axis, side in product((0, 1), (-0.09, 2.09)):  # its square's four sides: something must lie flat along each
            if not any(abs(a[axis] - side) + abs(b[axis] - side) < 1e-6 for a, b in zip(edge, edge[1:] + edge[:1])):
                wrong.append(f"the shape {code_of(shape)} doesn't lie flat against its square")
    some = list(every.shape.items())
    for k, (name, shape) in enumerate(some):
        wrong += [f"{name} {rule}" for rule in broken(shape)]
        if shape not in allowed:
            wrong.append(f"{name} isn't a shape that the rules allow")
        if shape_of(code_of(shape)) != shape:
            wrong.append(f"{name} can't be read back from its paths")
        for other, second in some[:k]:
            if len(shape ^ second) < CLOSE:
                wrong.append(f"{name} and {other} look too much alike")
            if half_turn(shape) == second and every.turned.get(name) != other:
                wrong.append(f"{name} is {other} upside down, but not its opposite")
    for n, name in enumerate(DIGITS):
        if 3 <= n <= 8 and (len(every.shape[name]) != n or max(map(len, meeting(every.shape[name]).values())) > 2):
            wrong.append(f"{name} should be one line with {n} steps")
    for name, row in every.phrase.items():
        if name in every.shape:
            wrong.append(f"{name} has a sign, so it needs no phrase")
        if unknown := [sign for sign in row if sign not in every.shape]:
            wrong.append(f"{name} is made of {', '.join(unknown)}, which {'have' if unknown[1:] else 'has'} no sign")
        if not 2 <= len(row) <= LONGEST:
            wrong.append(f"{name} should be 2 to {LONGEST} words")
        if every.meant[row] != name:
            wrong.append(f"{name} and {every.meant[row]} are the same phrase")
    rows = [row for _, lines in texts() for row, _ in lines]
    for row in rows:
        wrong += [f"'{' '.join(row)}' {what}" for what in checked(row)]
    if read_page(set_out(rows)) != rows:
        wrong.append("the texts can't be read back from their page")
    print(f"The rules allow {len(allowed)} shapes. {len(every.shape)} of them are signs, and {len(every.phrase)} more words are phrases.")
    print(f"{len(every.turned)} signs are the opposite of another one, turned by half")
    print(f"{len(rows)} sentences in {TEXTS.name}, {sum(map(len, rows)) / len(rows):.1f} glyphs long on average")
    for problem in wrong[:20]:
        print(f"WRONG: {problem}")
    print("Every glyph follows the rules, and no two are too much alike." if not wrong else f"{len(wrong)} problems")
    return 1 if wrong else 0


def show(name):
    every = signs()
    row = every.row(name)
    if not row:
        raise Problem(f"I don't know '{name}'")
    if len(row) > 1:
        print(f"{name}: {' '.join(row)}")
    for sign in row:
        shape = every.shape[sign]
        print(f"{sign}: {code_of(shape)}" + (f" ({every.says[sign]})" if sign in every.says else ""))
        for path in paths(shape):
            print(f"    {', '.join(SAYS[step] for step in path)}")
        if other := every.opposite(sign):
            print(f"  turned by half: {other}")


def attempt(code):
    """Whether a new sign could have these paths."""
    shape, every = shape_of(code.replace("→", ">")), signs()
    print(f"{code_of(shape)}: {caption(shape)}")
    near = [name for name, other in every.shape.items() if len(shape ^ other) < CLOSE]
    turned = every.name.get(half_turn(shape))
    for problem in [*(f"it {rule}" for rule in broken(shape)), *(f"it's too much like {name}" for name in near)]:
        print(f"no: {problem}")
    if turned:
        print(f"only if it's the opposite of {turned}: it's that sign after half a turn")
    if not broken(shape) and not near and not turned:
        print("yes, it's free")


def explain(row):
    signs().shapes(row)
    who, claim, said, links = groups(row)
    print(f"who:   {' '.join(who) or 'nobody says'}")
    print(f"claim: {' '.join(claim) or 'it is so'}")
    print(f"what:  {' '.join(said) or '-'}")
    for link in links:
        print(f"link:  {written(link[0])} {' '.join(link[1:])}")


def main(args):
    if not args:
        return check()
    if args == ["draw"]:
        return draw()
    if args[0] == "show" and len(args) == 2:
        return show(args[1])
    if args[0] == "try" and len(args) == 2:
        return attempt(args[1])
    if args[0] == "read" and len(args) > 1:
        return explain(" ".join(args[1:]).replace("→", ">").split())
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]) or 0)
    except Problem as problem:
        print(f"Problem: {problem}", file=sys.stderr)
        sys.exit(2)
