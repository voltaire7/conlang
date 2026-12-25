#!/usr/bin/env python3
"""The axioms of Latis, and proofs from them. They are glyphs only: a step is right if the shapes allow it.

  axioms.py                    check every axiom and every theorem
  axioms.py show NAME          an axiom or a theorem, and its proof
  axioms.py sum "2 * 3 = 6"    prove a sum, or show that it's a contradiction
  axioms.py run "busy beaver"  run a machine from words/machines.txt: every step is a proof
  axioms.py draw               draw the axioms and the theorems (axioms.svg)

The axioms are in words/axioms.txt, and the theorems in words/theorems.txt. How a proof works
is in lines.py. A row of numbers is their sum, and "times" is a row of one kind passing a
row of another: every meeting leaves a one behind.
"""
import re
import sys
from functools import cache

import glyphs
import lines
from glyphs import HERE, Problem, mirror

AXIOMS, THEOREMS, MACHINES = HERE / "words/axioms.txt", HERE / "words/theorems.txt", HERE / "words/machines.txt"


def back(rows):
    """A row in the mirror, by names or by shapes."""
    return tuple(mirror(shape) for shape in reversed(rows))


class Axioms:
    def __init__(self):
        self.phrase, self.law, self.text, self.group, self.forwards, title = {}, {}, {}, {}, set(), ""
        for number, line in enumerate(AXIOMS.read_text().splitlines(), 1):
            if line.startswith("## "):
                title = line[3:]
            elif line and line[0] != "#":
                name, colon, said = line.partition(": ")
                if colon:
                    self.text[name], self.group[name] = said.strip(), title
                    if "=>" in said:
                        self.forwards.add(name)
                        said = said.replace("=>", "->")
                    self.law[name] = self.read(said)
                elif " = " in line:
                    name, _, row = line.partition(" = ")
                    self.phrase[name] = (glyphs.shape_of(row),) if row[1:2] == "-" else tuple(glyphs.signs().shapes(row.split()))
                else:
                    raise Problem(f"{AXIOMS.name} line {number}: expected 'name: above -> below'")
        self.written = dict(self.law)
        for name, law in self.written.items():
            image = tuple(tuple(map(back, side)) for side in law)
            if name not in self.forwards and tuple(map(set, image)) != tuple(map(set, law)):
                self.law[name + ", mirrored"] = image

    def row(self, text):
        """Shapes for names. "x<" is x in the mirror."""
        out = ()
        for name in text.split():
            if name in self.phrase:
                out += self.phrase[name]
            elif name.endswith("<") and name[:-1] in self.phrase:
                out += back(self.phrase[name[:-1]])
            elif name in glyphs.signs().shape:
                out += (glyphs.signs().shape[name],)
            elif name.endswith("<") and name[:-1] in glyphs.signs().shape:
                out += (mirror(glyphs.signs().shape[name[:-1]]),)
            else:
                raise Problem(f"no sign is called {name}")
        return out

    def read(self, text):
        above, arrow, below = text.partition("->")
        if not arrow:
            raise Problem(f"expected 'above -> below' in '{text}'")
        return tuple(tuple(self.row(row) for row in side.split(",") if row.strip()) for side in (above, below))


@cache
def axioms():
    return Axioms()


# ---- Proofs ----


def check(goal, proof, laws):
    """Whether a proof reaches its goal: the number of steps, or a Problem. proof: [("see", row) or (name, rows, [the rest of each case])]."""
    steps = 0

    def go(rows, proof):
        nonlocal steps
        for name, new, rest in proof:
            steps += 1
            if name == "see":
                if not lines.shows(lines.Net(rows), new[0]):
                    raise Problem("a row isn't to be seen in what is there already")
            elif not any(lines.allows(laws[one], rows, new) for one in (name, name + ", mirrored") if one in laws):
                raise Problem(f"'{name}' doesn't allow that step")
            if not new:
                return
            if rest is None:
                rows += (new[0],)
                continue
            for row, more in zip(new, rest):
                go((*rows, row), more)
            return
        if not any(lines.shows(lines.Net(rows), row) for row in goal[1]):
            raise Problem("the proof doesn't reach its goal")

    go(tuple(goal[0]), proof)
    return steps


def theorems():
    """[(name, what it says, its proof as text, its proof)]"""
    every, out = axioms(), []
    blocks = re.split(r"^## ", THEOREMS.read_text(), flags=re.M)[1:]
    for block in blocks:
        name, says, *text = [line for line in block.splitlines() if line.strip()]
        text = [(len(line) - len(line.lstrip()), line.strip()) for line in text]

        def steps(at, deep):
            some = []
            while at < len(text) and text[at][0] == deep:
                line = text[at][1]
                if line.startswith("case "):
                    break
                if line.startswith("see "):
                    some.append(("see", (every.row(line[4:]),), None))
                    at += 1
                elif line.endswith("!"):
                    some.append((line[:-1], (), None))
                    at += 1
                elif line.endswith(":"):  # cases
                    rows, rest, inner = [], [], text[at + 1][0]
                    at += 1
                    while at < len(text) and text[at][0] == inner and text[at][1].startswith("case "):
                        rows.append(every.row(text[at][1][5:]))
                        more, at = steps(at + 1, text[at + 1][0]) if at + 1 < len(text) and text[at + 1][0] > inner else ([], at + 1)
                        rest.append(more)
                    some.append((line[:-1], tuple(rows), rest))
                else:
                    axiom, _, row = line.partition(": ")
                    some.append((axiom, (every.row(row),), None))
                    at += 1
            return some, at

        proof, at = steps(0, 0) if text else ([], 0)
        if at != len(text):
            raise Problem(f"{THEOREMS.name}: can't read the proof of '{name}' from '{text[at][1]}' on")
        out.append((name, says, "\n".join("  " * (deep // 2) + line for deep, line in text), proof))
    return out


def proved():
    """[(name, what it says, the steps of its proof, or a Problem)]. Each theorem may use the ones before it."""
    laws, out = dict(axioms().law), []
    for name, says, _, proof in theorems():
        goal = axioms().read(says)
        try:
            out.append((name, says, check(goal, proof, laws)))
            laws[name] = goal
        except Problem as problem:
            out.append((name, says, problem))
    return out


# ---- Sums ----

NUMBER = {name: 2 ** k for k, name in enumerate(["one", "two", *(str(2 ** k) for k in range(2, 21))])}


def chain(rows, laws=None):
    """Checks that each row follows from the one before it, by one axiom. Gives their names."""
    laws, used = laws or axioms().law, []
    for one, two in zip(rows, rows[1:]):
        above, below = axioms().row(one), axioms().row(two)
        name = next((name for name, law in laws.items() if len(law[1]) == 1 and lines.allows(law, (above,), (below,))), None)
        if not name:
            raise Problem(f"no axiom leads from '{one}' to '{two}'")
        used.append(name)
    return used


def halves(name):
    """The two halves of a power of two: 8 is 4 4."""
    n = NUMBER[name] // 2
    return [next(some for some, k in NUMBER.items() if k == n)] * 2


def swapped(a, b):
    """The rows between "a b" and "b a", if b is the larger one: "one two" to "two one"."""
    h = halves(b)[0]
    if a == h:
        return [[a, b], [a, a, a], [b, a]]
    inner = swapped(a, h)
    return [[a, b], *[[*row, h] for row in inner], *[[h, *row] for row in inner[1:]], [b, a]]


def together(row):
    """Rows that turn numbers side by side into as few signs as possible, the largest first, one step each."""
    out = [row]
    while True:
        row = out[-1]
        at = next((i for i, (a, b) in enumerate(zip(row, row[1:])) if a == b and NUMBER[a] < 32), None)
        if at is not None:
            out.append([*row[:at], next(some for some, k in NUMBER.items() if k == 2 * NUMBER[row[at]]), *row[at + 2:]])
            continue
        at = next((i for i, (a, b) in enumerate(zip(row, row[1:])) if NUMBER[a] < NUMBER[b]), None)
        if at is None:
            return out
        out += [[*row[:at], *some, *row[at + 2:]] for some in swapped(row[at], row[at + 1])[1:]]


def add(numbers):
    """Proves a sum: rows from the numbers side by side to the number that they make."""
    return [" ".join(row) for row in together([sign for n in numbers if n for sign in glyphs.number(n)] or ["zero"])]


def times(a, b):
    """Proves a product: a times "across" passes b times "along", and every meeting leaves a one behind."""
    out = [["across"] * a + ["along"] * b]
    moves = {("across", "along"): ["along", "one", "across"], ("across", "one"): ["one", "across"], ("one", "along"): ["along", "one"]}
    while (at := next((i for i, two in enumerate(zip(out[-1], out[-1][1:])) if two in moves), None)) is not None:
        row = out[-1]
        out.append([*row[:at], *moves[row[at], row[at + 1]], *row[at + 2:]])
    row = out[-1]
    out += [[*row[:b], *some, *row[-a:]] for some in together(row[b:-a])[1:]]
    return [" ".join(row) for row in out]


def prove(text):
    """A sum as (what stands above, what stands below, the rows between them, whether it's true)."""
    match = re.fullmatch(r"\s*(\d+)((?:\s*[+*×x]\s*\d+)+)\s*=\s*(\d+)\s*", text)
    if not match:
        raise Problem("write a sum like 2 + 3 = 5 or 2 * 3 = 6")
    numbers, signs, said = [int(n) for n in re.findall(r"\d+", match[1] + match[2])], set(re.findall(r"[+*×x]", match[2])), int(match[3])
    if signs <= {"+"}:
        if sum(numbers) > 60:
            raise Problem("that's too much for a proof: at most 60")
        rows, right = add(numbers), sum(numbers)
    elif len(numbers) == 2 and signs <= {"*", "×", "x"}:
        if numbers[0] * numbers[1] > 16 or not all(numbers):
            raise Problem("that's too much for a proof: at most 16")
        rows, right = times(*numbers), numbers[0] * numbers[1]
    else:
        raise Problem("one kind of sum at a time")
    chain(rows)
    return rows, right, said == right


# ---- Machines ----

EDGE = "step-e step-e<"  # where the written part of the tape ends


def machines():
    """{name: (what it does, the row that it starts with, the state it stops in, its laws as {name: (above, below)})}"""
    out = {}
    state = lambda q: f"step-{q} step-{q}<"
    for block in re.split(r"^## ", MACHINES.read_text(), flags=re.M)[1:]:
        name, says, start, stop, *lines_ = [line for line in block.splitlines() if line.strip()]
        laws = {}
        for line in lines_:
            when, _, then = line.partition(": ")
            (q, read), (write, way, after) = when.split(", "), then.split(", ")
            laws[f"{q} at the right edge"] = f"{state(q)} {EDGE}", f"{state(q)} zero {EDGE}"
            if way == "right":
                laws[when] = f"{state(q)} {read}", f"{write} {state(after)}"
            else:
                for left in ("zero", "one"):
                    laws[f"{when}, after {left}"] = f"{left} {state(q)} {read}", f"{state(after)} {left} {write}"
                laws[f"{when}, at the left edge"] = f"{EDGE} {state(q)} {read}", f"{EDGE} {state(after)} zero {write}"
        first, *rest = start.removeprefix("start: ").split()
        out[name] = says, " ".join([EDGE, state(first), *rest, EDGE]), state(stop.removeprefix("stop: ")), laws
    return out


def run(name, most=200):
    """The rows of a run. Each follows from the one before it by one law, and that's checked from the shapes."""
    _, row, stop, laws = machines()[name]
    rows, shapes = [row], {law: tuple((axioms().row(side),) for side in sides) for law, sides in laws.items()}
    while stop not in rows[-1]:
        found = [(rows[-1].replace(above, below, 1)) for above, below in laws.values() if f" {above} " in f" {rows[-1]} "]
        if not found or len(rows) > most:
            raise Problem(f"{name} doesn't get any further" if not found else f"{name} takes more than {most} steps")
        rows.append(found[0])
    chain(rows, shapes)
    return rows


# ---- What the file runs ----


def report():
    every, wrong = axioms(), []
    print(f"{len(every.written)} axioms, and with their mirror images {len(every.law)}. {len(every.forwards)} only hold forwards in time")
    for name, _, steps in proved():
        if isinstance(steps, Problem):
            wrong.append(f"{name}: {steps}")
        else:
            print(f"  proved in {steps} {'step' if steps == 1 else 'steps'}: {name}")
    for text in ("1 + 1 = 2", "2 + 3 = 5", "7 + 5 = 12", "2 * 3 = 6", "3 * 4 = 12"):
        try:
            rows, _, right = prove(text)
            print(f"  proved in {len(rows) - 1} steps: {text}")
            wrong += [] if right else [f"{text} came out wrong"]
        except Problem as problem:
            wrong.append(f"{text}: {problem}")
    for name in machines():
        try:
            print(f"  ran in {len(run(name)) - 1} steps, and each one is proved: {name}")
        except Problem as problem:
            wrong.append(f"{name}: {problem}")
    for problem in wrong:
        print(f"WRONG: {problem}")
    print(f"{len(wrong)} problems" if wrong else "Every step is right.")
    return 1 if wrong else 0


def cells(law):
    """A law on a page: two rows of cells that both begin with an empty one."""
    return [[None, *[cell for row in side for cell in (*row, None)][:-1]] for side in law]


def draw():
    out, y = [], 56
    put, text = glyphs.pen(out)
    every = axioms()
    for title in dict.fromkeys(every.group.values()):
        glyphs_, x = 9, 48
        text(48, y, title, 20, glyphs.INK)
        y += 24
        for name in [name for name in every.written if every.group[name] == title]:
            rows = cells(every.written[name])
            wide = max(map(len, rows)) * 3 * glyphs_ + 24
            wide = max(wide, 7 * len(name) + 24)
            if x + wide > 1100:
                x, y = 48, y + 96
            glyphs.draw_page(put, rows, x, y, glyphs_)
            text(x + 3 * glyphs_, y + 70, name, 12)
            x += wide
        y += 128
    text(48, y, "Theorems", 20, glyphs.INK)
    y += 24
    for name, says, _, _ in theorems():
        glyphs.draw_page(put, cells(every.read(says)), 48, y, 9)
        text(420, y + 30, name, 15)
        y += 80
    glyphs.page("pictures/axioms.svg", out, 1160, y)


def main(args):
    if not args:
        return report()
    if args == ["draw"]:
        return draw()
    if args[0] == "sum" and len(args) > 1:
        rows, right, true = prove(" ".join(args[1:]))
        print("\n".join(rows))
        print(f"\n{len(rows) - 1} steps, and every one is right." if true else f"\nIt's {right}. Anything else would be a contradiction.")
        return 0 if true else 1
    if args[0] == "run" and " ".join(args[1:]) in machines():
        rows = run(" ".join(args[1:]))
        print("\n".join(re.sub(r"step-(.) step-\1<", lambda m: "|" if m[1] == "e" else m[1], row) for row in rows))
        print(f"\n{len(rows) - 1} steps, and every one is right.")
        return 0
    if args[0] == "show" and len(args) > 1:
        name = " ".join(args[1:])
        if name in axioms().text:
            print(axioms().text[name])
            return 0
        for title, says, text, _ in theorems():
            if name.lower() in title.lower():
                print(f"{title}\n{says}\n{text}")
                return 0
        raise Problem(f"there's no axiom or theorem called '{name}'")
    print(__doc__.strip())
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Problem as problem:
        sys.exit(f"Problem: {problem}")
