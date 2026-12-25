#!/usr/bin/env python3
"""The signs of Latis: which shapes are glyphs, and which sign has which.

  glyphs.py               check every sign and every phrase
  glyphs.py show WORD     a word: its lines, what they say, and the words it turns into
  glyphs.py read ROW      what a row of signs says: "man dead in> morning"
  glyphs.py try LINES     what a shape says, and which words are in it: "1-2 2-5 5-9"
  glyphs.py draw          draw all signs (glyphs.svg) and the texts (texts.svg)

The points of a glyph are numbered row by row, and "1-2" is the line between two of them:

  1 2 3
  4 5 6
  7 8 9

What the lines say, lines.py reads from them. A sign is the fewest lines that say a word.
A shape that contains them says the word too, and more.
"""
import re
import sys
from collections import defaultdict
from functools import cache
from itertools import combinations, product
from math import atan2, hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent  # the folder of the project
SIGNS, PHRASES, TEXTS = HERE / "words/glyphs.txt", HERE / "words/phrases.txt", HERE / "texts/texts.txt"
WIDTH = 13  # cells in a row of text
INK, SOFT, PAPER = "#5dff62", "#3f8f49", "#000000"
POINTS = list(product(range(3), repeat=2))
LINES = [(a, b) for a, b in combinations(POINTS, 2) if max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1]
SMALL = ("Grammar", "Links")  # the parts of glyphs.txt with small words
BETWEEN = ("Links", "Between two things")
LONGEST = 8  # signs in a phrase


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


# ---- Lines as text ----


def shape_of(code):
    """The lines of "1-2 2-5"."""
    out = set()
    for line in code.split():
        if not re.fullmatch(r"[1-9]-[1-9]", line):
            raise Problem(f"'{line}' isn't a line: it should be like 1-2")
        out.add(tuple(sorted(((int(n) - 1) % 3, (int(n) - 1) // 3) for n in line.split("-"))))
    return frozenset(out)


def code_of(shape):
    return " ".join(sorted("-".join(map(str, sorted(3 * y + x + 1 for x, y in line))) for line in shape))


# ---- Turning a glyph ----


def turned(shape, move):
    return frozenset(tuple(sorted(map(move, line))) for line in shape)


def mirror(shape):
    """The same thing, the other way round in time."""
    return turned(shape, lambda p: (2 - p[0], p[1]))


def over(shape):
    """Upside down: what was in it is now what it's in, and what went into it is now what it comes out of."""
    return turned(shape, lambda p: (p[0], 2 - p[1]))


def quarter(shape):
    """A quarter turn to the right: time and space change places. "Goes on as" becomes "is in", and "goes into" becomes "comes out of"."""
    return turned(shape, lambda p: (2 - p[1], p[0]))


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


class Shapes(dict):
    """The lines of every sign. A name such as "Lena" isn't in the list: it gets a glyph without a word that sounds like it."""

    def __missing__(self, name):
        if not is_name(name):
            raise KeyError(name)
        import sounds
        return sounds.named(name)


def is_name(sign):
    return sign[:1].isupper() and sign != "I" and sign.isalnum()


class Signs:
    """The lines of every sign, from glyphs.txt, and the words that are phrases or share a sign, from phrases.txt."""

    def __init__(self):
        self.shape, self.kind, self.says, self.phrase, self.other, self.same = Shapes(), {}, {}, {}, {}, {}
        for title, name, some in table(SIGNS):
            if name in self.shape:
                raise Problem(f"{SIGNS.name}: {name} is there twice")
            code, _, says = some.partition(" | ")
            self.shape[name], self.kind[name] = shape_of(code), title
            if says:
                self.says[name] = says
        for name, says in list(self.says.items()):  # "in" and "in>"
            if name + "<" in self.shape:
                self.says[name + "<"] = says + ", the other way round"
        for _, name, some in table(PHRASES):
            if " " in some:
                self.phrase[name], *self.other[name] = [tuple(row.split()) for row in some.split(" | ")]
            else:
                self.same[name] = some
        self.name = {shape: name for name, shape in self.shape.items()}
        self.own = dict(self.name)  # without the mirror images that have no name of their own
        for shape, name in self.own.items():
            self.name.setdefault(mirror(shape), name + "<")
        self.shape |= {name: shape for shape, name in self.name.items()}
        self.meant = {some: name for name in self.phrase for some in self.rows(name)}

    def row(self, name):
        """A word as signs: one, or the few that say it."""
        name = self.same.get(name, name)
        return (name,) if name in self.shape else self.phrase.get(name)

    def rows(self, name):
        """Every way to say a word. They mean the same thing, but each one looks at it from another side."""
        first = self.row(name)
        return [first, *self.other.get(self.same.get(name, name), [])] if first else []

    def shapes(self, row):
        if unknown := [name for name in row if name not in self.shape and not is_name(name)]:
            raise Problem(f"no sign is called {', '.join(unknown)}")
        return [self.shape[name] for name in row]

    def read(self, shapes):
        """Glyphs back into the names of their signs."""
        return [self.name[shape] for shape in shapes]

    def is_small(self, name):
        return self.kind.get(name) in SMALL or name in ("not", "none", "more", "less")

    def is_between(self, name):
        """Whether it stands between two things, and doesn't go through from one side to the other."""
        return self.kind.get(name, self.kind.get(name.rstrip("<"))) in BETWEEN or name in ("more", "less")

    def images(self, name):
        """The words that a sign turns into: {how: name}."""
        shape = self.shape[name]
        some = {"mirrored": mirror(shape), "upside down": over(shape), "both": mirror(over(shape)), "a quarter to the right": quarter(shape)}
        return {how: self.own[one] for how, one in some.items() if one in self.own and self.own[one] != name}

    def inside(self, shape):
        """The words that a shape says: all signs whose lines it contains, the largest first. Without those that are only part of another one."""
        some = [name for one, name in self.own.items() if one <= shape and self.kind[name] not in SMALL + ("Numbers", "Signs of mathematics")]
        some = [name for name in some if not any(self.shape[name] < self.shape[other] for other in some)]
        return sorted(some, key=lambda name: (-len(self.shape[name]), name))


@cache
def signs():
    return Signs()


def number(n):
    """A number as signs: the powers of two that make it up."""
    if not 0 <= n < 2 ** 21:
        return ["many", "big", "number"]
    return [{0: "one", 1: "two"}.get(k, str(2 ** k)) for k in reversed(range(21)) if n >> k & 1] or ["zero"]


def about(shape):
    """What a shape says, in words."""
    import lines
    return " ".join(lines.tell([shape]))


def told(row):
    """What the lines of a sentence say: about what stands between two things, or else about the one thing it's all about."""
    import lines
    every, parts, out = signs(), [[]], []
    for sign in row:  # things, and what stands between them, by turns
        if every.is_between(sign):
            parts += [sign, []]
        else:
            parts[-1].append(sign)
    names = [next((f"the {written(sign)}" for sign in reversed(part) if not every.is_small(sign)), "something") if isinstance(part, list) else "" for part in parts]
    for k in range(1, len(parts), 2):
        out += lines.tell([every.shape[parts[k]]], names[k - 1] if names[k - 1] != "something" else "one thing", names[k + 1] if names[k + 1] != "something" else "another one", True)
    if len(parts) == 1 and (said := [sign for sign in row if not every.is_small(sign)]):
        out = lines.tell(every.shapes(said), brief=True)
    return out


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
            out[-1].append(signs().name.get(cell, "?"))
    return [row for row in out if row]


# ---- Drawing ----


HALF = 0.09  # half the width of a line


def outline(shape, half=HALF):
    """The edge of a glyph, as one row of points. All lines are equally wide, ends are cut straight across, and corners come to a point. The website draws them the same way."""
    ways = {p: sorted(some, key=lambda way: atan2(way[1], way[0])) for p, some in meeting(shape).items()}
    p = min(ways)
    start = here = p, ways[p][0]
    out = []
    while True:  # walk around the glyph, with the line always on the same side
        p, way = here
        q = p[0] + way[0], p[1] + way[1]
        size = hypot(*way)
        d = way[0] / size, way[1] / size
        back = -way[0], -way[1]
        after = ways[q][ways[q].index(back) - 1]
        if after == back:  # an end: it reaches as far as the line is wide, and a slanted one a little less, or it would look longer
            far = half if size == 1 else 0.6 * half
            out += [(q[0] + d[0] * far - side * d[1] * half, q[1] + d[1] * far + side * d[0] * half) for side in (1, -1)]
        else:
            e = after[0] / hypot(*after), after[1] / hypot(*after)
            turn = d[0] * e[1] - d[1] * e[0]
            slip = 0 if abs(turn) < 1e-9 else (d[0] * e[0] + d[1] * e[1] - 1) / turn * half
            out.append((q[0] - d[1] * half + d[0] * slip, q[1] + d[0] * half + d[1] * slip))
        here = q, after
        if here == start:
            return out


def path(shape, x=0, y=0, step=1):
    """The edge of a glyph as a path for SVG."""
    return "M" + "L".join(f"{x + a * step:.2f} {y + b * step:.2f}" for a, b in outline(shape)) + "Z"


def pen(out):
    def put(x, y, step, shape, colour=INK):
        out.append(f'<path d="{path(shape, x, y, step)}" fill="{colour}"/>')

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
    """How a sign is shown to people: "in>" as "in→", "in" as "←in", and "bite<" as "←bite"."""
    return ("←" + name if name + ">" in signs().shape else "←" + name[:-1] if name.endswith("<") else name.replace(">", "→")).replace("-", " ")


def unwritten(text):
    """The signs that a text like "man dead in→ morning" names. Words that are phrases are written out."""
    back = lambda sign: sign if sign + ">" in signs().shape else sign + "<"
    out = []
    for word in text.split():
        sign = back(word[1:]) if word[0] == "←" else word.replace("→", ">")
        out += [sign] if sign in signs().shape or is_name(sign) else signs().row(sign) or [sign]
    return out


def draw():
    out = []
    put, text = pen(out)
    page("pictures/glyphs.svg", out, 1160, legend(put, text, 56))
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
    page("pictures/texts.svg", out, 1200, y)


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


def checked(row, phrase=False):
    """What is wrong with a row of signs: a link needs something on the side that its arrow shows. A deed can wait for it: to sign a paper is "put name in>"."""
    kind, out = signs().kind, []
    for k, sign in enumerate(row):
        if sign.endswith(">") and k + 1 == len(row) and not phrase:
            out.append(f"ends with {sign}, which has to link something")
        if k == 0 and sign + ">" in kind:
            out.append(f"begins with {sign}, which has to link something")
    return out


def check():
    wrong, every, allowed = [], signs(), set(shapes())
    if len(every.own) != len(every.kind):
        wrong.append("two signs have the same lines")
    for name in every.kind:
        shape = every.shape[name]
        wrong += [f"{name} {rule}" for rule in broken(shape)]
        if shape not in allowed:
            wrong.append(f"{name} isn't a shape that the rules allow")
        middle = [any(p == (x, 1) for line in shape for p in line) for x in (0, 2)]
        if every.kind[name] != "Signs of mathematics" and not all(middle):
            wrong.append(f"{name} can't join its neighbours, because it doesn't reach the middle of both sides")
        if (name.isdigit() or name in ("one", "two")) and {(0, 0), (2, 2)} & {p for line in shape for p in line}:
            wrong.append(f"{name} joins the next number in more places than the middle, so a sum could go wrong")
        through = shape_of("4-5 5-6") <= shape
        if every.kind[name] != "Signs of mathematics" and through == every.is_between(name):
            wrong.append(f"{name} {'goes through, but should stand between two things' if through else 'should go through from one side to the other'}")
        if every.kind[name] != "Signs of mathematics" and any(every.shape[sign] <= shape for sign, kind in every.kind.items() if kind == "Signs of mathematics" and not sign.startswith(("step-", "set-"))):  # half a sign says nothing yet
            wrong.append(f"{name} contains a sign of mathematics")
    for name, other in every.same.items():
        if name in every.shape or name in every.phrase:
            wrong.append(f"{name} is {other}, so it needs no sign or phrase of its own")
        if other not in every.shape and other not in every.phrase:
            wrong.append(f"{name} is {other}, but that has no sign and no phrase")
    for name, row in ((name, row) for name in every.phrase for row in every.rows(name)):
        if name in every.shape:
            wrong.append(f"{name} has a sign, so it needs no phrase")
        if unknown := [sign for sign in row if sign not in every.shape]:
            wrong.append(f"{name} is made of {', '.join(unknown)}, which {'have' if unknown[1:] else 'has'} no sign")
        wrong += [f"the phrase for {name} {what}" for what in checked(row, True)]
        if not 2 <= len(row) <= LONGEST:
            wrong.append(f"{name} should be 2 to {LONGEST} signs")
        if every.meant[row] != name:
            wrong.append(f"{name} and {every.meant[row]} are the same phrase")
    rows = [row for _, lines_ in texts() for row, _ in lines_]
    for row in rows:
        wrong += [f"'{' '.join(row)}' {what}" for what in checked(row)]
        wrong += [f"'{' '.join(row)}': no sign is called {sign}" for sign in row if sign not in every.shape and not is_name(sign)]
    if not wrong and read_page(set_out(rows)) != [["?" if is_name(sign) else sign for sign in row] for row in rows]:
        wrong.append("the texts don't come back from the grid as they were")
    said = sum(bool(every.inside(shape)) for shape in allowed)
    print(f"{len(allowed)} shapes, and every one says something")
    print(f"{len(every.kind)} of them are signs, and {said} contain the lines of a word, so they say it more exactly")
    print(f"{len(every.phrase)} words are phrases, and {len(every.same)} share a sign")
    for problem in wrong[:60]:
        print(f"WRONG: {problem}")
    print(f"{len(wrong)} problems" if wrong else "Everything is right.")
    return 1 if wrong else 0


def show(word):
    row = signs().row(word)
    if not row:
        raise Problem(f"there is no word '{word}'")
    if len(row) > 1:
        print(f"{word} = {' '.join(map(written, row))}")
        return
    shape = signs().shape[row[0]]
    print(f"{written(row[0])}: {code_of(shape)}\n{about(shape)}")
    if row[0] in signs().says:
        print(f"In a sentence: {signs().says[row[0]]}.")
    for how, name in signs().images(row[0]).items():
        print(f"{how}: {written(name)}")
    if some := [name for name in signs().inside(shape) if name != row[0]] + [name for one, name in signs().own.items() if one < shape and name in ("one", "two")]:
        print(f"It contains: {', '.join(dict.fromkeys(some))}")


def attempt(code):
    shape = shape_of(code)
    if wrong := broken(shape):
        raise Problem(f"that's no glyph: it {', and '.join(wrong)}")
    print(about(shape))
    name = signs().own.get(shape)
    print(f"It's the sign {written(name)}." if name else f"It has no name of its own. It contains: {', '.join(map(written, signs().inside(shape))) or 'no word'}")


def explain(row):
    for sign, shape in zip(row, signs().shapes(row)):
        print(f"{written(sign):12} {signs().says.get(sign) or about(shape)}")
    for problem in checked(row):
        print(f"WRONG: this {problem}")
    print(f"\nIts lines say: {' '.join(told(row))}")


def main(args):
    if not args:
        return check()
    if args == ["draw"]:
        return draw()
    if args[0] == "show" and len(args) == 2:
        return show(args[1])
    if args[0] == "try" and len(args) > 1:
        return attempt(" ".join(args[1:]))
    if args[0] == "read" and len(args) > 1:
        return explain(unwritten(" ".join(args[1:])))
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]) or 0)
    except Problem as problem:
        print(f"Problem: {problem}", file=sys.stderr)
        sys.exit(2)
