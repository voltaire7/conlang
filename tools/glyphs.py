#!/usr/bin/env python3
"""The signs of Latis: which shapes are glyphs, and which sign has which.

  glyphs.py               check every sign and every phrase
  glyphs.py show WORD     what the lines of a word say
  glyphs.py read ROW      what a row of signs says: "man dead in> morning"
  glyphs.py try LINES     whether a shape is free for a new sign: "1-2 2-5 5-9"
  glyphs.py draw          draw all signs (glyphs.svg) and the texts (texts.svg)

The points of a glyph are numbered row by row, and "1-2" is the line between two of them:

  1 2 3
  4 5 6
  7 8 9

What the lines say is a law, and laws.py works it out. In the mirror, a glyph is the same
thing told from the other side: "dog bite man" and "man bite< dog". What kind of thing
every sign is, and so which laws it may have, is in words/kinds.txt.
"""
import re
import sys
from collections import defaultdict
from functools import cache
from itertools import combinations, product
from math import atan2, hypot
from pathlib import Path

import laws

HERE = Path(__file__).resolve().parent.parent  # the folder of the project
SIGNS, KINDS, PHRASES, TEXTS = HERE / "words/glyphs.txt", HERE / "words/kinds.txt", HERE / "words/phrases.txt", HERE / "texts/texts.txt"
WIDTH = 13  # cells in a row of text
INK, SOFT, PAPER = "#5dff62", "#3f8f49", "#000000"
POINTS = list(product(range(3), repeat=2))
LINES = [(a, b) for a, b in combinations(POINTS, 2) if max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1]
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


def caption(shape):
    """What the lines of a glyph say."""
    name = signs().name.get(shape, "")
    if not name and laws.law(shape) == laws.FREE:
        return "It says nothing about what’s beside it."
    return laws.general(signs().law[name] if name else laws.law(shape), signs().role.get(name.rstrip("<")) in ("thing", "narrow", "alone"))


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
    """What every glyph means, from glyphs.txt and kinds.txt, and the words that are phrases or share a sign, from phrases.txt."""

    def __init__(self):
        self.shape, self.kind, self.phrase, self.same, self.law, self.says, self.other = {}, {}, {}, {}, {}, {}, {}
        self.family, self.role, self.sides, self.allowed = {}, {}, {}, {}
        for title, name, some in table(SIGNS):
            if name in self.shape:
                raise Problem(f"{SIGNS.name}: {name} is there twice")
            code, law, says = [*some.split(" | "), ""][:3]
            self.law[name], self.kind[name] = law, title
            if says:
                self.says[name] = says
            if code.startswith("mirror of "):
                self.other[name] = code.removeprefix("mirror of ")
            self.shape[name] = None if name in self.other else shape_of(code)
        for name, other in self.other.items():
            if not self.shape.get(other):
                raise Problem(f"{SIGNS.name}: {name} is the mirror image of {other}, but that has no lines of its own")
            self.shape[name] = laws.mirror(self.shape[other])
        self.other |= {other: name for name, other in self.other.items()}
        for name in self.kind:
            if name + ">" in self.kind:
                self.says[name + ">"], self.says[name] = self.says[name], self.says[name] + ", pointing back"
        for number, line in enumerate(KINDS.read_text().splitlines(), 1):
            if line and line[0] != "#":
                parts = line.split(" | ")
                if len(parts) != 4:
                    raise Problem(f"{KINDS.name} line {number}: expected 'kind | role, sides | laws | signs'")
                role, sides = parts[1].split(", ")
                self.allowed[parts[0]] = parts[2].split(" ; ")
                for name in parts[3].replace("/", " ").split():
                    self.family[name], self.role[name], self.sides[name] = parts[0], role, sides == "two sides"
        for name in [name for name in self.kind if self.sides.get(name) and name not in self.other]:  # its mirror image has no name of its own
            back = name + "<"
            self.shape[back], self.other[back], self.other[name] = laws.mirror(self.shape[name]), name, back
            self.law[back] = laws.law(self.shape[back])
        for _, name, some in table(PHRASES):
            if " " in some:
                self.phrase[name] = tuple(some.split())
            else:
                self.same[name] = some
        self.name = {shape: name for name, shape in self.shape.items()}
        self.meant = {some: name for name, some in self.phrase.items()}

    def row(self, name):
        """A word as signs: one, or the few that say it."""
        name = NAMES.get(name, name)
        name = self.same.get(name, name)
        return (name,) if name in self.shape else self.phrase.get(name)

    def shapes(self, row):
        if unknown := [name for name in row if name not in self.shape]:
            raise Problem(f"no sign is called {', '.join(unknown)}")
        return [self.shape[name] for name in row]

    def read(self, shapes):
        """Glyphs back into the names of their signs."""
        return [self.name[shape] for shape in shapes]

    def turned(self, name):
        """The same thing told from the other side: "take" for "give", and "bite<" for "bite"."""
        return self.other.get(name)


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
    """How a sign is shown to people: "in>" as "in→", "in" as "←in", and "bite<" as "←bite"."""
    return ("←" + name if name + ">" in signs().shape else "←" + name[:-1] if name.endswith("<") else name.replace(">", "→")).replace("-", " ")


def unwritten(text):
    """The signs that a text like "man dead in→ morning" names."""
    back = lambda sign: sign if sign + ">" in signs().shape else sign + "<"
    return [back(sign[1:]) if sign[0] == "←" else sign.replace("→", ">") for sign in text.split()]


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


def checked(row):
    """What is wrong with a row of signs: a link needs something on the side that its arrow shows."""
    kind, out = signs().kind, []
    for k, sign in enumerate(row):
        if sign.endswith(">") and k + 1 == len(row):
            out.append(f"ends with {sign}, which has to link something")
        if k == 0 and sign + ">" in kind:
            out.append(f"begins with {sign}, which has to link something")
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
        for other, second in some[:k]:
            if len(shape ^ second) < CLOSE:
                wrong.append(f"{name} and {other} look too much alike")
    for name in every.kind:
        kind, law = every.family.get(name), laws.law(every.shape[name])
        if law != every.law[name]:
            wrong.append(f"the lines of {name} say '{law}', not '{every.law[name]}'")
        if kind is None:
            wrong.append(f"{name} isn't in {KINDS.name}")
        elif law not in every.allowed[kind] and laws.law(laws.mirror(every.shape[name])) not in every.allowed[kind]:
            wrong.append(f"{name} says '{law}', but {KINDS.name} doesn't allow that for its kind, {kind}")
        if law not in laws.texts():
            wrong.append(f"{laws.LAWS.name} doesn't say what '{law}' means")
        if mirrored := every.name.get(laws.mirror(every.shape[name])):
            if every.sides.get(name) and mirrored != name and every.other.get(name) != mirrored:
                wrong.append(f"{name} is {mirrored} in the mirror by accident")
    wrong += [f"{name} is in {KINDS.name}, but has no glyph" for name in every.family if name not in every.kind]
    for name, other in every.same.items():
        if name in every.shape or name in every.phrase:
            wrong.append(f"{name} is {other}, so it needs no sign or phrase of its own")
        if other not in every.shape and other not in every.phrase:
            wrong.append(f"{name} is {other}, but that has no sign and no phrase")
    for name, row in every.phrase.items():
        if name in every.shape:
            wrong.append(f"{name} has a sign, so it needs no phrase")
        if unknown := [sign for sign in row if sign not in every.shape]:
            wrong.append(f"{name} is made of {', '.join(unknown)}, which {'have' if unknown[1:] else 'has'} no sign")
        wrong += [f"the phrase for {name} {what}" for what in checked(row)]
        if not 2 <= len(row) <= LONGEST:
            wrong.append(f"{name} should be 2 to {LONGEST} words")
        if every.meant[row] != name:
            wrong.append(f"{name} and {every.meant[row]} are the same phrase")
    rows = [row for _, lines in texts() for row, _ in lines]
    for row in rows:
        wrong += [f"'{' '.join(row)}' {what}" for what in checked(row)]
    if read_page(set_out(rows)) != rows:
        wrong.append("the texts can't be read back from their page")
    print(f"The rules allow {len(allowed)} shapes. {len(every.kind)} of them are signs, and {len(every.phrase)} more words are phrases. {len(every.same)} share the sign or phrase of another word.")
    print(f"{sum(name in every.kind and other in every.kind for name, other in every.other.items()) // 2} pairs of signs are the same thing told from two sides. {len(set(every.law.values()))} different laws.")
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
        print(f"{sign}: {code_of(every.shape[sign])}" + (f" ({every.says[sign]})" if sign in every.says else ""))
        print(f"    {caption(every.shape[sign])}  ({every.law[sign]})")
        if other := every.turned(sign):
            print(f"  in the mirror: {written(other)}")


def attempt(code):
    """Whether a new sign could have these lines."""
    shape, every = shape_of(code), signs()
    wrong = broken(shape)
    if not wrong:
        print(caption(shape), f"({laws.law(shape)})")
    near = [name for name, other in every.shape.items() if len(shape ^ other) < CLOSE]
    for problem in [*(f"it {rule}" for rule in wrong), *(f"it's too much like {written(name)}" for name in near)]:
        print(f"no: {problem}")
    if not wrong and not near:
        print("yes, it's free")


def explain(row):
    """What each sign of a row does, or what its lines say, and then what the lines say together."""
    import reading
    for sign, shape in zip(row, signs().shapes(row)):
        print(f"{written(sign):12} {signs().says.get(sign) or caption(shape)}")
    for problem in checked(row):
        print(f"WRONG: this {problem}")
    print("\nTogether, the lines say:")
    print("\n".join(f"  {text}" for text in reading.tell(row)) or "  nothing certain")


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
