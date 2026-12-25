#!/usr/bin/env python3
"""Finds glyphs for new signs: the plainest free shape whose lines say what the sign should say.

  kinds.py give animal zebra       a glyph for zebra, which is an animal
  kinds.py laws                    every law that a shape can have, and how many shapes have it

Then put the line that it prints into words/glyphs.txt, and the sign into words/kinds.txt.
"""
import sys
from collections import Counter

import glyphs
import laws


def free(shape, used):
    """Whether a shape differs from all signs, and from their mirror images, in at least two lines."""
    return shape not in used and not any(shape ^ {line} in used for line in glyphs.LINES)


def give(kind, two):
    """The free shapes for a kind, the best law first and then the plainest shape."""
    every, out = glyphs.signs(), []
    used = set(every.shape.values())
    by = {}
    for shape in sorted(glyphs.shapes(), key=lambda shape: (len(shape), glyphs.code_of(shape))):
        if free(shape, used) and (not two or free(laws.mirror(shape), used) and len(shape ^ laws.mirror(shape)) >= glyphs.CLOSE):
            by.setdefault(laws.law(shape), []).append(shape)
    for law in every.allowed[kind]:
        out += by.get(law, [])
    return out


def main(args):
    every = glyphs.signs()
    if args == ["laws"]:
        for law, n in Counter(map(laws.law, glyphs.shapes())).most_common():
            print(f"{n:5} {law:28} {laws.general(law)}")
        return 0
    if len(args) != 3 or args[0] != "give" or args[1] not in every.allowed:
        print(__doc__.strip() + "\n\nThe kinds are: " + ", ".join(every.allowed))
        return 2
    two = any(every.sides[name] for name, kind in every.family.items() if kind == args[1])
    found = give(args[1], two)
    if not found:
        print("No shape is free for that kind.")
        return 1
    print(f"{args[2]} = {glyphs.code_of(found[0])} | {laws.law(found[0])}")
    print(f"{len(found) - 1} more shapes are free. {laws.general(laws.law(found[0]), not two)}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except glyphs.Problem as problem:
        sys.exit(f"Problem: {problem}")
