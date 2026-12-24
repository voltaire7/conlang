"""Drawing the language.

Every particle is one line on a 4 by 4 grid of points, listed in lines.txt. A
word is the lines of its particles on top of each other, so its shape is its
definition. Nothing else has to be looked up:

  a solid line    it is this
  a dotted line   it isn't
  a thin line     it usually is

Four faint points mark the corners of each word, because where a line is
matters as much as how it runs.

Words are written side by side, with what they are about last. A line
underneath holds a group together, like brackets. A name is its number in a
frame, and numbers are written in twos, from the bottom up: full beads count
1, 2, 4, 8 and so on, and empty ones count nothing.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE / "lines.txt"
GRID = 4
INK, SOFT, PAPER, NAME = "#22283a", "#8b8794", "#fbf8f1", "#b8412f"


def all_lines():
    """Every line between two points next to each other."""
    steps = ((1, 0), (0, 1), (1, 1), (1, -1))
    points = [(x, y) for x in range(GRID) for y in range(GRID)]
    return [((x, y), (x + dx, y + dy)) for x, y in points for dx, dy in steps if (x + dx, y + dy) in points]


def cross(a, b):
    """Whether two lines make an X: they share a middle."""
    return a != b and all(a[0][i] + a[1][i] == b[0][i] + b[1][i] for i in (0, 1))


def load_lines():
    found, known = {}, all_lines()
    for number, text in enumerate(TABLE.read_text().splitlines(), 1):
        parts = text.split("#")[0].split()
        if not parts:
            continue
        try:
            name, a, b = parts
            line = tuple(sorted(tuple(map(int, p)) for p in (a, b)))
        except ValueError:
            raise ValueError(f"lines.txt line {number}: expected 'particle 01 02'") from None
        if line not in [tuple(sorted(k)) for k in known]:
            raise ValueError(f"lines.txt line {number}: {a} and {b} aren't next to each other")
        if name in found or line in found.values():
            raise ValueError(f"lines.txt line {number}: '{name}' or its line is already taken")
        found[name] = line
    return found


def free_line(taken):
    """A line for a new particle: the first one that is free and crosses nothing."""
    free = [line for line in (tuple(sorted(k)) for k in all_lines()) if line not in taken]
    return min(free, key=lambda line: sum(cross(line, t) for t in taken), default=None)


class Pen:
    """Collects shapes, and turns them into an SVG."""

    def __init__(self):
        self.out, self.right, self.bottom = [], 0, 0

    def line(self, x1, y1, x2, y2, width, colour=INK, dots=False):
        dash = f' stroke-dasharray="0 {width * 1.75:.1f}"' if dots else ""
        self.out.append(f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{colour}" stroke-width="{width:.1f}"{dash}/>')
        self.reach(max(x1, x2), max(y1, y2))

    def bead(self, x, y, r, full=True, colour=INK):
        look = f'fill="{colour}" stroke="none"' if full else f'stroke="{colour}" stroke-width="{r * 0.55:.1f}"'
        self.out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r if full else r * 0.75:.1f}" {look}/>')
        self.reach(x + r, y + r)

    def frame(self, x, y, w, h, r, width, colour=INK, dots=False):
        dash = f' stroke-dasharray="0 {width * 1.9:.1f}"' if dots else ""
        self.out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" stroke="{colour}" stroke-width="{width:.1f}"{dash}/>')
        self.reach(x + w, y + h)

    def text(self, x, y, words, size=15, colour=SOFT, style="normal"):
        safe = words.replace("&", "&amp;").replace("<", "&lt;")
        self.out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-style="{style}" fill="{colour}" stroke="none">{safe}</text>')
        self.reach(x + len(words) * size * 0.52, y)

    def reach(self, x, y):
        self.right, self.bottom = max(self.right, x), max(self.bottom, y)

    def svg(self, margin=40):
        w, h = self.right + margin, self.bottom + margin
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="none" stroke-linecap="round" stroke-linejoin="round"'
                f' font-family="Georgia, serif"><rect width="100%" height="100%" fill="{PAPER}"/>{"".join(self.out)}</svg>\n')


def strokes(has, lacks, usual):
    """What to draw for a word: (particle, look), with thin lines first so that others lie on top."""
    return [*((p, "thin") for p in sorted(usual)), *((p, "dotted") for p in sorted(lacks)), *((p, "solid") for p in sorted(has))]


def draw_word(pen, lines, x, y, size, has, lacks=(), usual=(), points=False):
    """One word in a square. `has` counts particles; one that is there twice gets a bead in the middle."""
    step, width = size / (GRID - 1), size * 0.092
    for i in range(GRID):
        for j in range(GRID):
            if points or {i, j} <= {0, GRID - 1}:  # the corners show where on the grid a line is
                pen.bead(x + i * step, y + j * step, size * 0.022, colour="#bdb7c6")
    if not (has or lacks or usual):  # something: a bare point
        pen.bead(x + size / 2, y + size / 2, size * 0.09)
    for particle, look in strokes(has, lacks, usual):
        (x1, y1), (x2, y2) = lines[particle]
        ends = x + x1 * step, y + y1 * step, x + x2 * step, y + y2 * step
        pen.line(*ends, width * {"solid": 1, "dotted": 0.8, "thin": 0.36}[look], dots=look == "dotted")
        if look == "solid" and has[particle] > 1:
            pen.bead((ends[0] + ends[2]) / 2, (ends[1] + ends[3]) / 2, width * 1.1)


def draw_number(pen, x, y, size, n, colour=INK):
    """Beads in columns of four, read from the bottom up and then to the right. Returns the width."""
    bits, r, step = f"{n:b}"[::-1], size * 0.062, size / 3.6
    for i, bit in enumerate(bits):
        pen.bead(x + r + i // 4 * step * 0.8, y + size - r - i % 4 * step, r, bit == "1", colour)
    return 2 * r + (len(bits) - 1) // 4 * step * 0.8


# Writing takes a flat list of cells, and the groups that hold some of them:
#   ("word", has, lacks, usual, number or None)   ("name", number)   ("not",)
#   groups are (first cell, last cell, how many groups are inside it)


def cell_width(cell, size):
    if cell[0] == "word" and cell[4] is not None:
        return size + size * 0.16 + number_width(cell[4], size)
    return size * 0.5 + number_width(cell[1], size) if cell[0] == "name" else size * (0.62 if cell[0] == "not" else 1)


def number_width(n, size):
    return size * 0.124 + (max(1, n.bit_length()) - 1) // 4 * size / 3.6 * 0.8


def draw_cell(pen, lines, x, y, size, cell):
    if cell[0] == "not":  # an empty place
        pen.frame(x, y + size * 0.19, size * 0.62, size * 0.62, size * 0.12, size * 0.07, dots=True)
    elif cell[0] == "name":
        w = cell_width(cell, size)
        pen.frame(x, y - size * 0.06, w, size * 1.12, size * 0.24, size * 0.07, NAME)
        draw_number(pen, x + size * 0.25, y + size * 0.04, size * 0.92, cell[1], NAME)
    else:
        draw_word(pen, lines, x, y, size, *cell[1:4])
        if cell[4] is not None:
            draw_number(pen, x + size * 1.16, y, size, cell[4])


def write(pen, lines, statements, x, y, size=52, width=980):
    """Statements one after the other, with a bead between them. Returns where the next line can start."""
    gap, start, tall = size * 0.55, x, 0  # tall: the height of the row so far, with the groups below it
    for s, (cells, groups) in enumerate(statements):
        deepest = max((g[2] + 1 for g in groups), default=0)
        row = size * 1.78 + deepest * size * 0.17
        if s:
            pen.bead(x + size * 0.12, y + size / 2, size * 0.085, colour=NAME)
            x += size * 0.24 + gap
        whole = sum(cell_width(c, size) + gap for c in cells)
        if s and x + whole - gap > start + width:
            x, y, tall = start, y + tall, 0
        tall, spots = max(tall, row), []
        for cell in cells:
            w = cell_width(cell, size)
            if x > start and x + w > start + width:
                x, y, tall = start, y + tall, row
            draw_cell(pen, lines, x, y, size, cell)
            spots.append((x, y, w))
            x += w + gap
        for first, final, inside in groups:
            by_row = {}
            for i in range(first, final + 1):
                by_row.setdefault(spots[i][1], []).append(i)
            for top, held in by_row.items():
                left, right = spots[held[0]][0], spots[held[-1]][0] + spots[held[-1]][2]
                level = top + size * 1.27 + inside * size * 0.17
                pen.line(left, level, right, level, size * 0.05, SOFT)
                if held[0] == first:  # it turns up where the group begins and ends
                    pen.line(left, level, left, level - size * 0.09, size * 0.05, SOFT)
                if held[-1] == final:
                    pen.line(right, level, right, level - size * 0.09, size * 0.05, SOFT)
    return y + tall


def page(lines, title, passages, size=52, width=980):
    """A whole text: (what it says in English, its statements) for each line."""
    pen, y = Pen(), 56
    if title:
        pen.text(44, y + 8, title, 30, INK)
        y += 60
    for english, statements in passages:
        y = write(pen, lines, statements, 44, y, size, width)
        if english:
            pen.text(44, y + 2, english, 16, SOFT, "italic")
            y += 44
        else:
            y += 14
    return pen.svg()


def chart(lines, particles):
    """Every particle's line on its grid. `particles` is a list of (name, prime)."""
    pen, across, w, h, size = Pen(), 6, 150, 150, 72
    for i, (name, prime) in enumerate(particles):
        x, y = 44 + i % across * w, 44 + i // across * h
        draw_word(pen, lines, x, y, size, {name: 1}, points=True)
        pen.text(x, y + size + 28, f"{name} {prime}", 15, INK)
    return pen.svg()
