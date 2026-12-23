#!/usr/bin/env python3
"""Works out the numbers in Latis.

  compute.py "equal(2, union(1, 1))"          is it true?
  compute.py "equal(union(x, 3), 5)"          what is x?
  compute.py 2 is equal to 1 plus 1           the same from English
  compute.py                                  check that all of this works

No atom is added for this. On numbers, an atom and its opposite undo each other:

  successor, predecessor    one more, one less
  excess, deficit           twice, half
  union, disjoint           put together, and how far apart they are
  and, or                   each of these with each of those, and how many times one goes into the other
"""
import re
import sys
from fractions import Fraction
from itertools import product

import grids
from dictionary import Dictionary
from grids import Problem, amount

POINTERS = ("x", "y")


def shown(n):
    """5, 3.5, 1/3"""
    n = Fraction(n)
    if n.denominator == 1:
        return str(n.numerator)
    rest = n.denominator
    for p in (2, 5):
        while rest % p == 0:
            rest //= p
    return f"{float(n):g}" if rest == 1 else f"{n.numerator}/{n.denominator}"


def work_out(tree, known):
    """The number that a tree is when some things are known, or None."""
    key = tuple(grids.flat(tree))
    if key in known:
        return known[key]
    if len(tree) == 1:
        return None
    if (n := grids.value(tree)) is not None:
        return n
    inside = [work_out(t, known) for t in tree[1:]]
    return None if None in inside else grids.reckon(tree[0], inside)


def undo(tree, n, known):
    """What has to be so if this tree is n: a list of (what, number). Every atom is undone by its opposite."""
    head = tree[0]
    if len(tree) == 1 or head in ("interior", "exterior", "potential", "actual", "equal", "distinct"):
        return [(tuple(grids.flat(tree)), n)]
    if len(tree) == 2:
        return undo(tree[1], {"successor": n - 1, "predecessor": n + 1, "excess": n / 2, "deficit": n * 2}[head], known)
    inside = [work_out(t, known) for t in tree[1:]]
    if inside.count(None) != 1:
        return []
    open_, m = tree[1 + inside.index(None)], next(k for k in inside if k is not None)
    if head == "union":
        found = {n - m}
    elif head == "disjoint":
        found = {m - n, m + n} if n >= 0 else set()
    elif head == "and":
        found = {n / m} if m else set()
    else:
        found = {m * n, m / n} if n >= 1 else set()
    return [one for k in sorted(found) for one in undo(open_, k, known)]


def judge(tree, known):
    """Whether a claim is true, or None if that can't be worked out."""
    if tree[0] in ("equal", "distinct"):
        a, b = (work_out(t, known) for t in tree[1:])
        return None if a is None or b is None else (a == b) == (tree[0] == "equal")
    return None


def pieces(tree):
    """A claim as separate ones: "and" puts claims together, unless it's about numbers."""
    if tree[0] == "and" and all(t[0] in grids.STATES and amount(t) is None for t in tree[1:]):
        return [one for t in tree[1:] for one in pieces(t)]
    return [tree]


def solve(rows, latis):
    """All there is to know about some claims that are true together: (ways it can be, whether each claim holds).

    A way it can be is what each unknown is. There are none if the claims can't all be true."""
    trees = [one for row in rows for one in pieces(latis.parse(row))]
    ways, done = [{}], []
    while ways:
        known = ways.pop()
        said = [judge(tree, known) for tree in trees]
        if False in said:
            continue
        for tree, so in zip(trees, said):
            if tree[0] != "equal" or so is not None:
                continue
            a, b = (work_out(t, known) for t in tree[1:])
            if (a is None) == (b is None):
                continue
            found = undo(tree[1] if a is None else tree[2], b if a is None else a, known)
            if found:
                ways += [{**known, key: n} for key, n in found]
                break
        else:
            much = {(tree[0], n) for tree in trees if tree[0] in ("excess", "deficit") and (n := work_out(tree[1], known)) is not None}
            if all(a > b for (one, a), (other, b) in product(much, much) if one == "excess" and other == "deficit"):  # this is much, that is little
                done.append(known)
    kept = []
    for one in done:
        kept += [one] if one not in kept else []
    more = any(tree[0] == "excess" for tree in trees) and any(tree[0] == "deficit" for tree in trees)
    sure = bool(trees) and all(judge(tree, kept[0]) is not None or more and tree[0] in ("excess", "deficit") and work_out(tree[1], kept[0]) is not None for tree in trees) if kept else True
    return kept, sure


def answer(rows, latis, asked=()):
    """What can be worked out, in words, or None if it isn't about numbers."""
    asked = [tuple(k) for k in asked]
    counts = [tree for row in rows for one in pieces(latis.parse(row)) for tree in grids.subtrees(one) if amount(tree) is not None and grids.value(tree) is None or tree[0] in ("union", "disjoint", "and", "or", "equal", "distinct") and sum(grids.value(t) is not None for t in tree[1:])]
    if not counts:
        return None
    ways, sure = solve(rows, latis)
    if not ways:
        return "False." if not asked else "Nothing is."
    if not asked and any(tree[0] == "excess" for row in rows for tree in [latis.parse(row)]):
        return "True." if sure else None
    names = sorted({key for way in ways for key in way if not asked or key in asked})
    if names:
        told = [", ".join(f"{latis_name(key)} is {shown(way[key])}" for key in names if key in way) for way in ways]
        return " or ".join(dict.fromkeys(told)) + "."
    return "True." if sure and not asked else None


def latis_name(key):
    return " ".join(key)


# ---- Sums in English ----

SIGNS = {"plus": "+", "and": "+", "added": "+", "minus": "-", "less": "-", "times": "*", "over": "/", "x": "*", "×": "*", "·": "*", "÷": "/", "−": "-"}
SAYS = [("is not equal to|does not equal|is not the same as|is not|are not|!=|≠", "distinct"), ("is (?:more|greater|bigger|larger|higher) than|>", "more"), ("is (?:less|smaller|fewer|lower) than|<", "less"),
        ("is equal to|is the same as|are equal to|equals|equal|is|are|makes?|gives?|=", "equal")]
NAMES = {"x": "x", "y": "y", "what": "x", "number": "x"}


class Sum:
    """Reads "twice 3 plus 1" as atoms. Every side is one tree over another, so that nothing has to be left as a fraction."""

    def __init__(self, text, numbers):
        text = re.sub(r"\b(multiplied by|times)\b", "*", re.sub(r"\bdivided by\b", "/", re.sub(r"\badded to\b", "+", text)))
        text = re.sub(r"\ba number\b|\bsome number\b", "number", re.sub(r"\b(twice|double|half)( of)?\b", r"\1", text))
        self.t, self.i, self.numbers = re.findall(r"[a-z]+(?:-[a-z]+)*|\d+(?:\.\d+)?|[-+*/()×·÷−]", text), 0, numbers
        if re.sub(r"\s|,", "", "".join(self.t)) != re.sub(r"\s|,", "", text):
            raise ValueError

    def all(self):
        out = self.plus()
        if self.i != len(self.t):
            raise ValueError
        return out

    def next(self):
        w = self.t[self.i] if self.i < len(self.t) else ""
        return SIGNS.get(w, w)

    def plus(self):
        a = self.times()
        while self.next() in ("+", "-"):
            minus = self.next() == "-"
            self.i += 1
            a = self.add(a, self.times(), minus)
        return a

    def times(self):
        a = self.one()
        while self.next() in ("*", "/"):
            over = self.next() == "/"
            self.i += 1
            (n, d), (m, e) = a, self.one()
            a = (times(n, e), times(d, m)) if over else (times(n, m), times(d, e))
        return a

    def add(self, a, b, minus):
        (n, d), (m, e) = a, b
        first, second = times(n, e), times(m, d)
        whole = [amount(t) for t in (first, second)]
        if not minus:
            return ("union", first, second), times(d, e)
        if None not in whole and whole[0] >= whole[1] >= 0:
            return ("disjoint", first, second), times(d, e)
        return ("union", first, tree_of(-whole[1]) if whole[1] is not None else ("and", tree_of(-1), second)), times(d, e)

    def one(self):
        w = self.t[self.i] if self.i < len(self.t) else ""
        self.i += 1
        if w == "(":
            out = self.plus()
            self.i += 1
            if self.t[self.i - 1:self.i] != [")"]:
                raise ValueError
            return out
        if w in ("-", "minus", "−"):
            n, d = self.one()
            return (tree_of(-amount(n)) if amount(n) is not None else ("and", tree_of(-1), n)), d
        if w in ("twice", "double", "half"):
            n, d = self.one()
            return ("deficit" if w == "half" else "excess", n), d
        if w in ("the", "sum", "product") or w == "of":
            if w == "the":
                return self.one()
            if self.t[self.i:self.i + 1] == ["of"]:  # the product of 3 and 4
                self.i += 1
                a = self.one()
                if self.t[self.i:self.i + 1] != ["and"]:
                    raise ValueError
                self.i += 1
                b = self.one()
                return self.add(a, b, False) if w == "sum" else (times(a[0], b[0]), times(a[1], b[1]))
        if w in NAMES:
            return (NAMES[w],), ONE
        if re.fullmatch(r"\d+(\.\d+)?", w):
            n, halves = Fraction(w), 0
            while n.denominator % 2 == 0:
                n, halves = n * 2, halves + 1
            out = tree_of(n.numerator)
            for _ in range(halves):  # 0.5 is half of 1
                out = ("deficit", out)
            return out, tree_of(n.denominator)
        n, some = 0, False
        while w in self.numbers or some and w in ("hundred", "thousand", "million") or some and "-" in w:
            if w in ("hundred", "thousand", "million"):
                n = (n // 1000 * 1000 + (n % 1000) * 100) if w == "hundred" else n * (1000 if w == "thousand" else 10 ** 6)
            else:
                n += self.numbers[w]
            some = True
            w = self.t[self.i] if self.i < len(self.t) else ""
            self.i += 1
        self.i -= 1
        if not some and "-" in w and all(p in self.numbers for p in w.split("-")):
            n, some = sum(self.numbers[p] for p in w.split("-")), True
            self.i += 1
        if not some:
            raise ValueError
        return tree_of(n), ONE


LATIS = None


def tree_of(n):
    global LATIS
    LATIS = LATIS or grids.Latis()
    return as_tree(LATIS.parse(list(grids.counted(int(n)))))


def as_tree(tree):
    return (tree[0], *(as_tree(t) for t in tree[1:]))


ONE = tree_of(1)


def times(a, b):
    return b if a == ONE else a if b == ONE else ("and", a, b)


def text_of(tree):
    """equal(2, union(1, 1))"""
    n = grids.value(tree)
    if n is not None and n.denominator == 1:
        return str(n)
    return tree[0] if len(tree) == 1 else f"{tree[0]}({', '.join(text_of(t) for t in tree[1:])})"


def claim(text, numbers):
    """A claim about numbers as words of Latis, or None."""
    for says, kind in SAYS:
        for match in re.finditer(rf"(?<![a-z])(?:{says})(?![a-z])", text):
            try:
                a, b = Sum(text[:match.start()].strip(), numbers).all(), Sum(text[match.end():].strip(), numbers).all()
            except ValueError:
                continue
            one, two = times(a[0], b[1]), times(b[0], a[1])
            if kind in ("equal", "distinct"):
                return [text_of((kind, one, two))]
            if (amount(a[1]) or 0) <= 0 or (amount(b[1]) or 0) <= 0:
                return None
            one, two = (one, two) if kind == "more" else (two, one)
            if amount(one) is None or amount(two) is None:
                return None
            return [f"equal(x, {text_of(one)})", f"equal(y, {text_of(two)})", "excess(x)", "deficit(y)"]
    return None


def read(english, numbers):
    """A sum in English as words of Latis and what it asks for, or None if it's something else."""
    text = re.sub(r"\s+", " ", english.strip().lower().replace("isn't", "is not").replace("doesn't", "does not").replace("what's", "what is"))
    asks, text = text.endswith("?"), text.rstrip(".!? ")
    if not re.search(r"\d|[-+*/=<>]", text) and not set(re.findall(r"[a-z]+", text)) & (set(numbers) | {"hundred"}):
        return None
    if match := re.fullmatch(r"if (.+?),? (?:then )?(?:what is (x|y|the number|it))", text):  # if x plus 3 is 5, what is x
        some = [claim(part, numbers) for part in re.split(r" and (?=[xy] )|, ", match[1])]
        who = match[2] if match[2] in POINTERS else "x"
        return ([w for one in some for w in one] + [f"unknown({who}, {who})"], [(who,)]) if all(some) else None
    if match := re.fullmatch(r"(?:what is|how much is|how many is) (.+)", text):
        try:
            n, d = Sum(match[1], numbers).all()
        except ValueError:
            return None
        return [text_of(("equal", times(("x",), d), n)), "unknown(x, x)"], [("x",)]
    if match := re.fullmatch(r"(?:is|does) (.+)", text) if asks else None:  # is 4 equal to 2 plus 2
        for k in range(1, len(words := match[1].split())):
            rest = " ".join(words[k:])
            middle = rest if re.match(r"equal\b(?! to)", rest) else f"is {rest}"
            if made := claim(f"{' '.join(words[:k])} {middle}", numbers):
                together = " ".join(made)
                return [f"or({together}, not({together}))"], None
        return None
    made = claim(text, numbers)
    if made is None or not re.search(r"\b[xy]\b|what|number|[-+*/=<>]|\b(plus|minus|times|divided|equals?|twice|half|double|sum|product|than|and|less)\b", text):
        return None
    if "what" in text.split():  # what plus 3 is 5
        return [*made, "unknown(x, x)"], [("x",)]
    return made, None


def reply(words, latis, asked=None):
    """What to say about some words of Latis that are about numbers."""
    if len(words) == 1 and (match := re.fullmatch(r"or\((.+), not\((.+)\)\)", words[0])) and match[1] == match[2]:  # a question is all of its answers
        said = answer([latis.together(w) for w in grids.split(match[1], " ")], latis)
        return {"True.": "Yes.", "False.": "No."}.get(said, said)
    return answer([latis.together(w) for w in words if not w.startswith("unknown(")], latis, asked or ())


TESTS = """
2 is equal to 1 plus 1 = True.
One plus one is two. = True.
1 plus 1 equals 3. = False.
What is 2 plus 3? = x is 5.
What is 7 minus 10? = x is -3.
3 times 4 is 12. = True.
What is twenty-one divided by six? = x is 3.5.
What is 1 divided by 3? = x is 1/3.
What is 2 plus 3 times 4? = x is 14.
What is (2 + 3) * 4? = x is 20.
What is half of 9? = x is 4.5.
What is the product of 6 and 7? = x is 42.
2 is more than 1. = True.
2 is less than 1. = False.
Is 4 equal to 2 plus 2? = Yes.
Is 2 plus 2 5? = No.
2 plus 2 is not 5. = True.
What plus 3 is 5? = x is 2.
If x plus 3 is 5, what is x? = x is 2.
If 3 times x minus 4 is 11, what is x? = x is 5.
If x minus y is 2 and y is 3, what is x? = x is 5.
What is three hundred and twelve minus twelve? = x is 300.
What is 0.1 plus 0.2? = x is 0.3.
5 times 5 is 25. = True.
If x times 3 times 3 is 18, what is x? = x is 2.
A dog is an animal. = None
Two dogs slept. = None
"""


def check():
    from english import NUMBERS
    latis, wrong = Dictionary(), 0
    for line in TESTS.strip().splitlines():
        english, _, hoped = line.rpartition(" = ")
        made = read(english, NUMBERS)
        said = made and reply(made[0], latis, made[1])
        if made:
            for word in made[0]:
                row = latis.together(word)
                if grids.from_grids(latis, grids.write(latis, row)) != row:
                    said = "can't be read back"
        if str(said) != hoped:
            wrong += 1
            print(f"WRONG: {english} {made}: {said}, not {hoped}")
    for a, b in product(range(13), range(13)):  # the atoms do what Python does, and their opposites undo it
        if latis.parse(latis.together(f"and({a}, {b})")) != latis.parse(["and", *grids.counted(a), *grids.counted(b)]):
            wrong += 1
            print(f"WRONG: {a} and {b} changes when it's written")
        for head, right in (("union", a + b), ("and", a * b), ("disjoint", abs(a - b)), ("or", Fraction(max(a, b), min(a, b)) if a and b else None)):
            tree = (head, tree_of(a), tree_of(b))
            if amount(tree) != right:
                wrong += 1
                print(f"WRONG: {head} {a} {b} is {amount(tree)}, not {right}")
    print("Every sum comes out right." if not wrong else f"{wrong} are wrong")
    return bool(wrong)


def main():
    from english import NUMBERS
    if len(sys.argv) == 1:
        return check()
    text, latis = " ".join(sys.argv[1:]), Dictionary()
    made = read(text, NUMBERS)
    words, asked = made or (grids.split(text, " "), None)
    try:
        said = reply(words, latis, asked)
    except Problem as problem:
        print(f"Problem: {problem}")
        return 1
    print(" ".join(words))
    print(said or "That can't be worked out.")


if __name__ == "__main__":
    sys.exit(main())
