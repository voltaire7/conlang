#!/usr/bin/env python3
"""The table of everything, in plain English. It doesn't use Latis at all.

  table.py          check that nothing is explained by something that only comes later
  table.py draw     draw it (pictures/table.svg)

The table is in english/table.txt.
"""
import re
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
BACK, INK, TEXT, SOFT, RULE = "#0b0d0b", "#7dff8a", "#e6ebe2", "#929c90", "#2b332b"
WIDTH, LEFT, NAME, SAYS, OTHER = 1500, 60, 330, 520, 1080


def table():
    """[(branch, [(name, what it is, other names, whether it belongs to the one above)])]"""
    out = []
    for line in (HERE / "english/table.txt").read_text().splitlines():
        if line.startswith("## "):
            out.append((line[3:], []))
        elif line.strip() and not line.startswith("#"):
            name, _, rest = line.partition(": ")
            says, _, other = rest.partition(" |")
            out[-1][1].append((name.strip(), says.strip(), other.strip(), line.startswith(" ")))
    return out


def problems():
    """Where something is explained by what only comes later, or by itself."""
    names, out = [row[0] for _, rows in table() for row in rows], []
    for at, (name, says) in enumerate((row[0], row[1]) for _, rows in table() for row in rows):
        words = set(re.findall(r"[a-z]+", says))
        out += [f"{name} is explained by {later}, which only comes later" for later in names[at:] if {later, later + "s"} & words]
    return out + [f"{name} is there twice" for name in set(names) if names.count(name) > 1]


def wrapped(text, most):
    lines = [""]
    for word in text.split():
        if len(lines[-1]) + len(word) > most:
            lines.append("")
        lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


def draw():
    out, y, last_top = [], 165, 110

    def text(x, y, words, size=19, colour=TEXT, more=""):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" {more}>{escape(words)}</text>')

    def line(path, colour=RULE, wide=1.5):
        out.append(f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="{wide}"/>')

    out.append(f'<rect x="{LEFT}" y="52" width="210" height="58" rx="10" fill="none" stroke="{SOFT}" stroke-width="1.5" stroke-dasharray="6 6"/>')
    text(LEFT + 24, 88, "Foundation", 24, SOFT, 'font-style="italic"')
    for x, words in ((NAME, "thing"), (SAYS, "what it is"), (OTHER, "other names, with their own connotation")):
        text(x, 132, words, 16, SOFT)
    trunk = LEFT + 16
    for title, rows in table():
        top = y + 34
        line(f"M{trunk} {last_top}V{top - 16}", INK, 2)
        last_top = top
        out.append(f'<circle cx="{trunk}" cy="{top - 8}" r="7" fill="{INK}"/>')
        text(trunk + 22, top, title, 27, INK)
        begin, branch, last = top - 8, NAME - 34, None
        line(f"M{trunk + 34 + 13.5 * len(title)} {begin}H{branch}")
        y = top - 34
        for name, says, other, deep in rows:
            says_, other_ = wrapped(says, 64), wrapped(other, 44)
            y += 34
            x = NAME + 26 * deep
            if deep:
                line(f"M{NAME + 4} {last}V{y - 6}H{x - 6}")
            else:
                line(f"M{branch} {begin}V{y - 6}H{x - 8}")
                last = y + 6
            text(x, y, name, 20, TEXT, 'font-weight="600"')
            for k, part in enumerate(says_):
                text(SAYS, y + 24 * k, part, 18, "#c3cabf")
            for k, part in enumerate(other_):
                text(OTHER, y + 24 * k, part, 17, SOFT, 'font-style="italic"')
            y += 24 * (max(len(says_), len(other_)) - 1)
        y += 44
    end = y - 50
    text(WIDTH - 330, end + 6, "and this describes the foundation", 16, SOFT, 'font-style="italic"')
    line(f"M{WIDTH - 90} {end}H{WIDTH - 40}V81H{LEFT + 222}", SOFT, 1.5)
    line(f"M{LEFT + 232} 74L{LEFT + 220} 81L{LEFT + 232} 88", SOFT, 1.5)
    height = y + 10
    (HERE / "pictures/table.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" font-family="Iowan Old Style, Palatino Linotype, Palatino, Georgia, serif"><rect width="{WIDTH}" height="{height}" fill="{BACK}"/>{"".join(out)}</svg>\n')
    print("drew pictures/table.svg")


def main(args):
    if args == ["draw"]:
        return draw()
    wrong = problems()
    print("\n".join(f"WRONG: {one}" for one in wrong) or f"{sum(len(rows) for _, rows in table())} things, and none is explained by something that only comes later.")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
