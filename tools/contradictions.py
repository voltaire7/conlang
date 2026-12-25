#!/usr/bin/env python3
"""Finds contradictions in a text. Nothing here knows any opposites: what excludes what follows from the lines and the axioms.

  contradictions.py "The house is big. The house is small."    in English
  contradictions.py read "house big / house small"             in signs, with "/" between sentences
  contradictions.py words                                      all pairs of words that exclude each other

Two sentences about the same thing contradict each other if

  - one is the other with "not" in it
  - both say what it is at one time, and the axioms make that impossible: big and small
  - they compare things in a circle: a is more than b, and b is more than a
  - the laws of heat and light don't allow it: ice can't heat what is hotter

What a sentence says holds until something happens to that thing.
"""
import sys
from functools import cache

import axioms
import glyphs
import lines


KINDS = ("Counting", "More and less", "Life")  # the axioms that say something about words


@cache
def laws():
    every = axioms.axioms()
    return tuple(law for name, law in every.law.items() if every.group[name.removesuffix(", mirrored")] in KINDS)


@cache
def amount(name):
    """What the axioms make of a word by itself: whether it means more, less or the same as before."""
    shape, net = glyphs.signs().shape, lines.Net([(glyphs.signs().shape[name],)])
    ends = dict(net.ends)
    for _ in range(2):
        for law in laws():
            if len(law[1]) == 1:
                for place in list(lines.places(law, net)):
                    net = net.copy().add(law[1][0], dict(place))
    net.ends = ends
    return frozenset(sign for sign in ("less", "more", "zero") if lines.shows(net, (shape[sign],)))


@cache
def apart(one, two):
    """Whether the axioms exclude two of these signs at one time."""
    shape = glyphs.signs().shape
    return lines.impossible([(shape[one],), (shape[two],)], laws(), 2) is True


def exclude(one, two):
    """Whether two words can't be true of one thing at one time: they say the same change the other way round, and the axioms exclude that.

    Rich and old are no such pair: one says that something comes in, and the other that something else goes out."""
    return glyphs.mirror(glyphs.signs().shape[one]) == glyphs.signs().shape[two] and any(apart(a, b) for a in amount(one) for b in amount(two) if a != b)


TURNED = {"hotter": "colder", "colder": "hotter", "as-hot": "as-hot<", "faster": "slower", "slower": "faster", "as-fast": "as-fast<"}  # and how the other one of the two would put it
EXCHANGES = ("heat", "push", "attract", "illuminate")  # their own mirror images


@cache
def physics():
    every = axioms.axioms()
    return tuple(law for name, law in every.law.items() if every.group[name.removesuffix(", mirrored")] in ("Heat", "Light"))


@cache
def against_physics(one, two):
    """Whether two signs can't stand between the same two things, by the laws of heat and light."""
    shape = glyphs.signs().shape
    return lines.impossible([(shape[one],), (shape[two],)], physics(), 3) is True


@cache
def never(row):
    """Whether a part of one sentence is something that never happens: "car faster light"."""
    net = lines.Net([tuple(glyphs.signs().shapes(row))])
    return any(not law[1] and next(lines.places(law, net), None) for law in physics())


def between(row):
    """What a sentence says about two things, if the laws of heat and light know something about that: (the one, the sign, the other)."""
    at = [k for k, sign in enumerate(row) if sign in TURNED or sign == "heat"]
    if len(at) != 1 or any(glyphs.signs().is_between(sign) for k, sign in enumerate(row) if k != at[0]) or {"not", "none", "if", "if>", "is-it-so", "was", "will-be", "can", "never"} & set(row):
        return None
    return tuple(row[:at[0]]), row[at[0]], tuple(row[at[0] + 1:])


def is_word(sign):
    return not glyphs.signs().is_small(sign) and not glyphs.signs().is_between(sign)


def parts(row):
    """A sentence as (who it's about, what it says of it), if it only says how something is: "old house big". And nothing if something happens in it."""
    if any(glyphs.signs().is_between(sign) for sign in row):
        return None
    words = [sign for sign in row if sign not in ("is", "many", "most", "always")]
    if len(words) < 2 or any(sign in ("is-it-so", "who", "unknown", "if", "maybe", "can", "must", "want", "was", "will-be", "become", "or", "never", "called", "almost") for sign in words):
        return None
    return words


def find(rows):
    """[(sentence, the other one, why)] for rows of signs."""
    out, held, more, who, known = [], [], [], [], []
    for n, row in enumerate(rows):
        first = next((k for k, sign in enumerate(row) if glyphs.signs().is_between(sign)), None)
        if first == 0 or first is None and len([sign for sign in row if is_word(sign)]) == 1 and len(row) < 3:  # it's still about the same one
            row = [*who, *row]
        else:
            who = row[:first] if first else row[:-1]
            who = who[:-1] if who[-1:] in (["not"], ["is"], ["many"], ["always"]) else who
        plain = [sign for sign in row if sign != "not"]
        for k, other in held:  # the same with "not" in it
            if [sign for sign in other if sign != "not"] == plain and (row.count("not") - other.count("not")) % 2:
                out.append((k, n, "one says that it’s so, and the other that it isn’t"))
        words = parts(row)
        if words:
            for a, b in ((a, b) for i, a in enumerate(words) for b in words[i + 2:] if is_word(a) and is_word(b) and "not" not in words):
                if exclude(a, b):
                        out.append((n, n, f"nothing can be {glyphs.written(a)} and {glyphs.written(b)} at once"))
            for k, other in held:
                some = parts(other)
                if some and "not" not in words and "not" not in some:
                    same = next((i for i, (a, b) in enumerate(zip(words, some)) if a != b), min(len(words), len(some)))
                    if same and (left := words[same:]) and (right := some[same:]) and len(left) == len(right) == 1 and is_word(left[0]) and is_word(right[0]) and exclude(left[0], right[0]):
                        out.append((k, n, f"nothing can be {glyphs.written(right[0])} and {glyphs.written(left[0])} at once"))
        else:  # something happens, so what was said of these things may be over
            met = {sign for sign in row if is_word(sign)}
            held = [(k, other) for k, other in held if not parts(other) or not met & set(other)]
        if found := between(row):
            one, sign, two = found
            if sign in ("faster", "slower") and any(some[-1:] == ("light",) and never((how, "light")) for how, some in ((sign, two), (TURNED[sign], one))):
                out.append((n, n, "nothing is faster than light"))
            for k, (a, other, b) in known:
                same = other if (a, b) == (one, two) else TURNED.get(other) if (b, a) == (one, two) else None
                mine = sign
                if same is None and (b, a) == (one, two) and sign in TURNED:  # turn this one around instead
                    same, mine = other, TURNED[sign]
                if same and against_physics(same, mine):
                    out.append((k, n, "heat only goes to what is colder" if "heat" in (same, mine) else "that can’t be so for the same two things at once"))
            known.append((n, found))
        for sign in ("more", "less"):  # a, how, more, b
            if row.count(sign) == 1 and not {"not", "if", "if>", "is-it-so", "was", "will-be"} & set(row) and 2 <= (at := row.index(sign)) < len(row) - 1:
                a, how, b = tuple(row[:at - 1]), row[at - 1], tuple(row[at + 1:])
                more.append(((a, b) if sign == "more" else (b, a), how, n))
                chain, seen = [(more[-1][0][1], n)], set()  # does it go round?
                while chain:
                    here, k = chain.pop()
                    if here == more[-1][0][0]:
                        out.append((k, n, f"that goes round in a circle, and nothing is more {glyphs.written(how)} than itself"))
                        break
                    if here not in seen:
                        seen.add(here)
                        chain += [(d, m) for (c, d), kind, m in more if c == here and kind == how]
        held.append((n, row))
    return out


def main(args):
    if args == ["words"]:
        words = [name for name, kind in glyphs.signs().kind.items() if is_word(name) and kind not in ("Numbers", "Signs of mathematics")]
        for one in words:
            if "less" in amount(one) and (two := glyphs.signs().own.get(glyphs.mirror(glyphs.signs().shape[one]))) and exclude(one, two):
                print(f"{glyphs.written(one)} / {glyphs.written(two)}")
        return 0
    if len(args) < 1:
        print(__doc__.strip())
        return 2
    if args[0] == "read":
        shown = [text.strip() for text in " ".join(args[1:]).split("/") if text.strip()]
        rows = [glyphs.unwritten(text) for text in shown]
        glyphs.signs().shapes([sign for row in rows for sign in row])
    else:
        import translate
        shown, rows = [], []
        for english, some in translate.translate(" ".join(args)):
            shown += [english] * len(some)
            rows += some
    found = find(rows)
    for k, n, why in found:
        print(f"“{shown[n]}”" if k == n else f"“{shown[k]}” and “{shown[n]}”", f"{why}.", sep=": ")
    print("" if found else "No contradiction found.")
    return 1 if found else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except glyphs.Problem as problem:
        sys.exit(f"Problem: {problem}")
