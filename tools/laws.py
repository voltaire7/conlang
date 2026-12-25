#!/usr/bin/env python3
"""What the lines of a glyph say: they carry amounts, and the shape works like an equation.

  laws.py "1-2 1-4 2-3 3-6 4-5 6-9"     the law of a shape, with its points numbered row by row

There are four rules:

  1. At a corner or the centre, all lines carry the same amount.
  2. At the middle of a side, the amounts add to zero.
  3. Up a slanted line, an amount becomes its change.
  4. Between two glyphs it's the same: at the bottom is how much there is, and at the top is how
     that is changing. The middle points of two neighbours don't meet.

So a glyph is a law about two amounts: x, for what is on its left, and y, for what is on its
right. "dx" is how x is changing. A law is written as a formula, such as "dx = y, dy = -y":
the left one gains what the right one loses. "y = 1/d x" means that y gathers x.

All of it is worked out with whole numbers modulo a prime, where d is one fixed number. Only
how one side changes by itself has to be exact, and that is worked out for several values of d.
"""
import random
import sys
from functools import cache
from pathlib import Path

LAWS = Path(__file__).resolve().parent.parent / "words/laws.txt"
P, D = 2**31 - 1, 918273645
RAILS = [(0, 0), (0, 2), (2, 0), (2, 2)]  # dx, x, dy, y: the corners that a neighbour can see
FREE, NONE = "free", "x = 0, y = 0"
ALONE = {(1,): "{} = 0", (0, 1): "d{} = 0", (0, 0, 1): "dd{0} = 0", (0, 0, 0, 1): "ddd{0} = 0", (1, 1): "d{0} = -{0}", (0, 1, 1): "d{0} = -{0}", (-1, 1): "d{0} = {0}", (0, -1, 1): "d{0} = {0}", (0, 1, 0, 1): "dd{0} = -{0}"}


# ---- Numbers modulo a prime ----


def inverse(v):
    return pow(v % P, -1, P)


def reduced(rows):
    """The same equations in the simplest form."""
    rows, out = [[v % P for v in row] for row in rows], []
    for c in range(len(rows[0]) if rows else 0):
        i = next((k for k, row in enumerate(rows) if row[c]), None)
        if i is None:
            continue
        row = rows.pop(i)
        v = inverse(row[c])
        row = [a * v % P for a in row]
        rows = [[(a - some[c] * b) % P for a, b in zip(some, row)] if some[c] else some for some in rows]
        out = [[(a - some[c] * b) % P for a, b in zip(some, row)] if some[c] else some for some in out] + [row]
    return [tuple(row) for row in out]


def determinant(rows):
    rows, out, n = [row[:] for row in rows], 1, len(rows)
    for c in range(n):
        i = next((i for i in range(c, n) if rows[i][c] % P), None)
        if i is None:
            return 0
        if i != c:
            rows[c], rows[i] = rows[i], rows[c]
            out = -out
        v, out = inverse(rows[c][c]), out * rows[c][c] % P
        for j in range(c + 1, n):
            if f := rows[j][c] * v % P:
                rows[j] = [(a - f * b) % P for a, b in zip(rows[j], rows[c])]
    return out % P


# ---- The equations of a shape ----


def slanted(line):
    return line[0][0] != line[1][0] and line[0][1] != line[1][1]


def equations(shape, d, gaps=False):
    """One row of numbers for each equation, about every line and then dx, x, dy and y."""
    lines = sorted(shape)
    points, wide, out = {p for line in lines for p in line}, len(lines) + 4, []
    for p in sorted(points):
        at = [(i, d if slanted(line) and p[1] == min(line[0][1], line[1][1]) else 1) for i, line in enumerate(lines) if p in line]
        if p in RAILS:
            at.append((len(lines) + RAILS.index(p), 1))
        if sum(p) % 2 == 0:  # a corner or the centre
            for j, c in at[1:]:
                row = [0] * wide
                row[at[0][0]], row[j] = at[0][1], -c
                out.append(row)
        else:
            row = [0] * wide
            for j, c in at:
                row[j] = c
            out.append(row)
    for a, b in ((0, 1), (2, 3)) if gaps else ():
        row = [0] * wide
        row[len(lines) + a], row[len(lines) + b] = 1, -d
        out.append(row)
    return out


@cache
def relation(shape):
    """What a shape says about dx, x, dy and y, when its lines are left out."""
    n = len(shape)
    return tuple(row[n:] for row in reduced(equations(shape, D)) if not any(row[:n]))


def mirror(shape):
    return frozenset(tuple(sorted((2 - x, y) for x, y in line)) for line in shape)


# ---- How one side changes by itself ----


VALUES = range(2, 15)


def through(values):
    """The polynomial through these values, its lowest power first."""
    out = [0] * len(VALUES)
    for i, x in enumerate(VALUES):
        top, bottom = [1], 1
        for j, z in enumerate(VALUES):
            if j != i:
                top = [((top[k - 1] if k else 0) - z * (top[k] if k < len(top) else 0)) % P for k in range(len(top) + 1)]
                bottom = bottom * (x - z) % P
        c = values[i] * inverse(bottom) % P
        out = [(a + c * b) % P for a, b in zip(out, top)]
    while out and not out[-1]:
        out.pop()
    return out


def divided(a, b):
    """(a / b, what is left)."""
    a, out, v = a[:], [], inverse(b[-1])
    while len(a) >= len(b):
        f = a[-1] * v % P
        out.append(f)
        for i in range(len(b)):
            a[len(a) - len(b) + i] = (a[len(a) - len(b) + i] - f * b[i]) % P
        a.pop()
    while a and not a[-1]:
        a.pop()
    return out[::-1], a


def common(a, b):
    while b:
        a, b = b, divided(a, b)[1]
    v = inverse(a[-1])
    return [c * v % P for c in a]


@cache
def alone(shape):
    """The shortest equation that x has to obey by itself, as the numbers in front of x, dx, ddx and so on."""
    luck, wide = random.Random(7), len(shape) + 4
    rank = len(reduced(equations(shape, 7, True)))

    def order(zero):
        out = []
        for _ in range(3):
            count = len(equations(shape, 7, True)) + zero
            mix = [[luck.randrange(1, 99) for _ in range(count)] for _ in range(rank)]
            more = [[luck.randrange(1, 99) for _ in range(wide)] for _ in range(wide - rank)]
            values = []
            for d in VALUES:
                rows = equations(shape, d, True)
                if zero:
                    rows.append([int(i == len(shape) + 1) for i in range(wide)])
                values.append(determinant([[sum(a * b for a, b in zip(row, column)) % P for column in zip(*rows)] for row in mix] + more))
            some = through(values)
            out = common(out, some) if out else some
        return out
    found, left = divided(order(0), order(1))
    v = inverse(found[-1])
    return None if left else tuple(c if c < P // 2 else c - P for c in (c * v % P for c in found))


# ---- The law of a shape ----


def poly(some):
    """A small polynomial in d as text: (1, 1) is "d+1"."""
    out = ""
    for k in reversed(range(len(some))):
        if some[k]:
            out += ("-" if some[k] < 0 else "+" if out else "") + (str(abs(some[k])) if abs(some[k]) != 1 or not k else "") + ("d" * k)
    return out or "0"


@cache
def factors():
    """The simple factors that y = H x can have, by their value."""
    some = [one for one in ((c, b, a) for a in range(2) for b in range(-2, 3) for c in range(-2, 3)) if any(one) and next(v for v in reversed(one) if v) > 0]
    value = {one: (one[0] + one[1] * D + one[2] * D * D) % P for one in some}
    size = {one: sum(map(abs, one)) + 2 * max(k for k in range(3) if one[k]) for one in some}
    out = {}
    for a in some:
        for b in some:
            for sign in (1, -1):
                v, big = sign * value[a] * inverse(value[b]) % P, size[a] + size[b]
                if v not in out or big < out[v][0]:
                    over, under = (f"({text})" if "+" in text or "-" in text else text for text in (poly(a), poly(b)))
                    out[v] = big, "-" * (sign < 0) + (over if under == "1" else f"{over}/{under}")
    return {v: text for v, (_, text) in out.items()}


def term(v, name):
    """How much of something: "-y", "2 x", "dy"."""
    text = factors().get(v)
    return None if text is None else name if text == "1" else f"-{name}" if text == "-1" else f"{text}{name}" if text.strip("-d") == "" else f"{text} {name}"


def plus(terms):
    out = ""
    for text in terms:
        out += text if not out else f" - {text[1:]}" if text[0] == "-" else f" + {text}"
    return out or "0"


@cache
def law(shape):
    """The law of a shape as a formula. Two shapes with the same formula say the same."""
    rows = relation(shape)
    pairs = [pair for a, b, c, e in rows if any(pair := ((a * D + b) % P, (c * D + e) % P))]
    if not pairs:
        return FREE
    a, b = pairs[0]
    if all((a * q - b * p) % P == 0 for p, q in pairs):  # one statement
        if a and b:
            text = term(-a * inverse(b) % P, "x")
            if text:
                return f"y = {text}"
        elif (found := alone(shape if a else mirror(shape))) in ALONE:
            return ALONE[found].format("x" if a else "y")
    elif len(rows) == 2:
        (a, b, c, e), (f, g, h, i) = rows
        if whole := (a * h - c * f) % P:  # dx and dy follow from x and y
            v = inverse(whole)
            four = [-(b * h - g * c) * v, -(e * h - i * c) * v, -(a * g - f * b) * v, -(a * i - f * e) * v]
            texts = [term(n % P, name) if n % P else "" for n, name in zip(four, "xyxy")]
            if None not in texts:
                return f"dx = {plus(filter(None, texts[:2]))}, dy = {plus(filter(None, texts[2:]))}"
        elif rows == ((0, 1, 0, 0), (0, 0, 0, 1)):
            return NONE
    out = []
    for row in rows:
        k = next(i for i, v in enumerate(row) if v)
        out.append(f"{('dx', 'x', 'dy', 'y')[k]} = {plus([term(-v % P, name) or '? ' + name for v, name in zip(row[k + 1:], ('dx', 'x', 'dy', 'y')[k + 1:]) if v])}")
    return ", ".join(out)


# ---- In words ----


@cache
def texts():
    """laws.txt: for each formula, what it says between two things, about the left one only, about the right one only, and of one thing."""
    out = {}
    for number, line in enumerate(LAWS.read_text().splitlines(), 1):
        if line and line[0] != "#":
            formula, _, rest = line.partition(" : ")
            if not rest or formula in out:
                raise ValueError(f"{LAWS.name} line {number}: expected one 'formula : what it says' for each law")
            out[formula] = [part.strip() for part in rest.split(" | ")] + [""] * 3
    return out


def told(formula, left="the left one", right="the right one"):
    """A law in words, about these two. Either can be missing."""
    if formula not in texts():
        return ""
    both, first, second = texts()[formula][:3]
    text = both if left and right else first if left else second if right else ""
    text = text.replace("{L}", left or "").replace("{R}", right or "")
    return text[:1].upper() + text[1:]


SIDES = {"dx = 0": "The left one stays as it is.", "x = 0": "There’s nothing on the left.", "dy = 0": "The right one stays as it is.", "y = 0": "There’s nothing on the right.",
         "dx = -x": "The left one fades.", "dy = -y": "The right one fades.", "dx = x": "The left one grows, faster and faster.", "dy = y": "The right one grows, faster and faster."}


MORE, LESS = {"y = 1/2 x", "y = -1/2 x", "dx = -x, dy = x"}, {"y = 2 x", "y = -2 x", "dx = y, dy = -y"}
ALWAYS = {"dx = 0", "dx = -x", "dx = x", "ddx = 0", "ddx = -x", "x = 0"}  # how the left one goes on by itself


def opposed(a, b):
    """Whether two laws can't both be so of the same thing, unless there's nothing of it."""
    return a in MORE and b in LESS or a in LESS and b in MORE or a != b and a in ALWAYS and b in ALWAYS and {a, b} != {"dx = 0", "ddx = 0"}


def general(formula, thing=False):
    """What a law says, without saying about whom. A thing tells it about itself: "What comes in piles up"."""
    if formula in texts():
        return texts()[formula][3] if thing and texts()[formula][3] else told(formula) or texts()[formula][3]
    parts = formula.split(", ")
    if len(parts) == 4:
        return "There’s nothing at all."
    if all(part in SIDES for part in parts):
        if "x = 0" in parts:
            parts = [part for part in parts if part != "dx = 0"]
        if "y = 0" in parts:
            parts = [part for part in parts if part != "dy = 0"]
        return " ".join(SIDES[part] for part in parts)
    return f"As a formula: {formula}."


def main(args):
    if len(args) != 1:
        print(__doc__.strip())
        return 2
    import glyphs
    shape = glyphs.shape_of(args[0])
    if wrong := glyphs.broken(shape):
        print(f"This isn't a glyph: it {', '.join(wrong)}.")
        return 1
    print(f"{law(shape)}\n{general(law(shape))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
