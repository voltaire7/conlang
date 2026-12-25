#!/usr/bin/env python3
"""What the lines of a whole sentence say about the things in it: "wolf hunt sheep".

  reading.py "fire destroy old house"

Every sign has a law about its two neighbours, and the grammar says which things those are.
What stands before a thing only narrows it. A link after a happening is about the one it
happens to. A small word such as "must" or "was" lets the law through, and "not" stops it.
"""
import sys

import glyphs
import laws

WHO = {"I": "the speaker", "you": "the listener", "we": "the group", "who": "someone", "someone": "someone", "self": "the same one", "this": "this", "unknown": "the unknown one", "called": "the one with that name", "people": "the people"}
LOOSE = {"then", "now", "when", "is-it-so", "maybe", "than", "so", "some", "here", "sudden", "there"}  # they aren't about anything
PASSING = {"was", "will-be", "is", "must", "want", "can", "is-it-so", "not", "never", "become", "more", "most"}  # they stand between a thing and what happens
MIDDLE = {"whole", "part", "hard", "soft"}
TIMES = {"stretch of time"}
COUNTS = {"count", "one", "two"}


def units(row):
    """Where each word starts and ends. A phrase of several signs is one word, unless it's somebody doing something."""
    every, out, at = glyphs.signs(), [], 0
    role = lambda k: every.role.get(row[k].rstrip("<"))
    acts = lambda k: every.sides.get(row[k].rstrip("<")) and role(k) != "thing"
    while at < len(row):
        size = 1
        for n in (4, 3, 2):
            last = at + n - 1
            if last < len(row) and tuple(row[at:at + n]) in every.meant and not any(role(k) in ("small", "both") for k in range(at, at + n)):
                deed = at and role(at - 1) == "thing" and acts(at) and role(last) == "thing"  # wolf (eat meat)
                doer = not at and last + 1 < len(row) and role(last + 1) == "thing" and acts(last) and all(role(k) == "thing" for k in range(at, last))  # (wind break) window
                if not deed and not doer:
                    size = n
                    break
        out.append((at, at + size - 1))
        at += size
    return out


def tell(row):
    """What the laws say, one text for each. A thing by itself only says how it answers, so that isn't in here."""
    every, whole = glyphs.signs(), units(row)
    heads = [row[last] for _, last in whole]
    names = [head.rstrip("<") for head in heads]
    called = [" ".join(sign.strip("<>") for sign in row[a:b + 1]) for a, b in whole]
    role, family = [every.role.get(name) for name in names], [every.family.get(name) for name in names]
    thing = [r == "thing" and name not in LOOSE for r, name in zip(role, names)]
    narrows = [r in ("narrow", "both") or name in LOOSE | MIDDLE for r, name in zip(role, names)]
    small = [r in ("small", "both") for r in role]

    def who(k):
        return None if k is None else WHO.get(called[k], f"the {called[k]}")

    def left(k):
        return next((i for i in range(k - 1, -1, -1) if thing[i]), None)

    def right(k):
        at, seen = k + 1, None
        while at < len(whole):
            if thing[at]:
                seen = at
            elif seen is not None or not (narrows[at] or names[at] in PASSING):
                break
            at += 1
        if seen is not None:
            return seen
        at = k + 1
        while at < len(whole) and names[at] in PASSING:
            at += 1
        return at if at < len(whole) and (names[at] == "self" or not small[at] and names[at] not in LOOSE) else None

    out = []
    for k, (head, name) in enumerate(zip(heads, names)):
        law, two = every.law[head], every.sides.get(name)
        if name in PASSING or family[k] == "no way through" or role[k] == "thing" and not two:
            continue
        a, b = left(k), right(k)
        if role[k] in ("narrow", "both") and (k == 0 or not thing[k - 1]) and b is not None:
            continue
        if k and names[k - 1] == "to>" and not thing[k]:  # "to drink": what for, not what happens
            continue
        if whole[k][0] < whole[k][1] and name in ("begin", "end"):
            continue
        if b is not None and not thing[b] and family[b] == "link":
            b = None
        if a is not None and family[a] in TIMES or b is not None and family[b] in TIMES | COUNTS:
            if two:
                continue
            a = None if a is not None and family[a] in TIMES else a
        if family[k] in ("link", "towards", "out of") and (b is None or not thing[b]):
            continue
        if name == "end" and k and not thing[k - 1] and not narrows[k - 1] and not small[k - 1]:
            out = [some for some in out if some[0] != k - 1] + [(k, "And that comes to an end: it fades.")]
            continue
        if family[k] == "following from":
            out.append((k, f"The {'first' if law == 'y = dx' else 'second'} part builds up as long as the {'second' if law == 'y = dx' else 'first'} one is there."))
            continue
        if name in ("if", "if>", "although", "although>"):
            out.append((k, "What happens to one part happens to the other." if name[:2] == "if" else "The more there is of one part, the less there is of the other."))
            continue
        if b is not None and names[b] == "have":  # "sell have bread": to whoever
            b = None
        if name == "have" and k and family[k - 1] == "taking":
            continue
        first, second = who(a), who(b)
        if first == second:
            second = None
        if not first and not second:
            continue
        if any(names[i] in ("not", "never") for i in range(0 if a is None else a + 1, k)):
            text = f"Nothing changes for {first} or {second}." if first and second and two else f"Nothing changes for {first or second}."
        elif two or law.startswith(("dx", "ddx", "x =")) and first or law.startswith(("dy", "ddy", "y = 0")) and second:
            text = laws.told(law, first, second)
        else:
            text = ""
        if text and text not in [some for _, some in out]:
            out.append((k, text))
    return [text for _, text in out]


def main(args):
    if not args:
        print(__doc__.strip())
        return 2
    row = glyphs.unwritten(" ".join(args))
    glyphs.signs().shapes(row)
    print("\n".join(tell(row)) or "The lines say nothing certain here.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except glyphs.Problem as problem:
        sys.exit(f"Problem: {problem}")
