#!/usr/bin/env python3
"""The structure of every word, in plain English: which are built down to the foundation, and which aren't.

  structure.py          check the structures and say how far they are
  structure.py page     also update the page that shows it (docs/structure.html reads docs/structure.json)

The structures are in english/structure.txt.
"""
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from vocabulary import Vocabulary

HERE = Path(__file__).resolve().parent.parent


class Problem(Exception):
    pass


FORMER = []  # what people used to think: (word, its tree then, what it says, until when)


def tree(text):
    """'each(moment, place)' as [operation, part, ...], and a plain word as itself."""
    tokens, at = re.findall(r"[\w-]+|[(),]", text), 0

    def go():
        nonlocal at
        name = tokens[at]
        at += 1
        if at == len(tokens) or tokens[at] != "(":
            return name
        parts = [name]
        while tokens[at] != ")":
            at += 1
            parts.append(go())
        at += 1
        return parts

    try:
        found = go()
    except IndexError:
        raise Problem(f"can't read '{text}'") from None
    if at != len(tokens):
        raise Problem(f"can't read '{text}'")
    return found


def structures():
    """The foundation as {name: (how many parts, what it says)}, and the words as {word: (branch, its tree, what it says)}."""
    foundation, words, branch = {}, {}, ""
    FORMER.clear()
    for number, line in enumerate((HERE / "english/structure.txt").read_text().splitlines(), 1):
        if line.startswith("## "):
            branch = line[3:]
        elif line and line[0] != "#":
            what, colon, says = line.partition(": ")
            name, equals, built = what.partition(" = ")
            if equals and name.endswith(" was"):
                says, _, until = says.partition(" | ")
                FORMER.append((name.removesuffix(" was"), tree(built), says, until))
                continue
            if not colon or bool(equals) == (branch == "Foundation"):
                raise Problem(f"structure.txt line {number} isn't 'word = structure: sentence'")
            if name.split("(")[0] in foundation or name in words:
                raise Problem(f"{name} is there twice")
            if equals:
                words[name] = branch, tree(built), says
            else:
                foundation[name.split("(")[0]] = name.count(",") + ("(" in name), says
    return foundation, words


def parts(some):
    """The words that a tree is made of, without the operations."""
    return [some] if isinstance(some, str) else [part for one in some[1:] for part in parts(one)]


def standing():
    """{word: how many levels it is above the foundation}, or None if it isn't built yet, and what's still missing."""
    foundation, words = structures()
    level, missing = {}, Counter()

    def check(name, some):
        if isinstance(some, str):
            if some in foundation and foundation[some][0]:
                raise Problem(f"{name}: '{some}' needs parts")
            return
        if some[0] not in foundation or not foundation[some[0]][0]:
            raise Problem(f"{name}: '{some[0]}' isn't an operation of the foundation")
        most = foundation[some[0]][0]
        if len(some) - 1 != most and not (some[0] == "together" and len(some) > 2):
            raise Problem(f"{name}: '{some[0]}' has {most} {'part' if most == 1 else 'parts'}, and not {len(some) - 1}")
        for one in some[1:]:
            check(name, one)

    def go(name, above=()):
        if name in foundation or name.isdigit():
            return 0
        if name in above:
            raise Problem(f"{name} is explained by itself: {' > '.join([*above, name])}")
        if name not in words:
            return None
        if name not in level:
            below = [go(part, (*above, name)) for part in parts(words[name][1])]
            level[name] = None if None in below else 1 + max(below)
        return level[name]

    for name, some, _, _ in FORMER:
        check(f"{name}, as it was", some)
        if name not in words:
            raise Problem(f"{name} only has a structure from the past")
        if some == words[name][1]:
            raise Problem(f"{name} is the same now as it was")
    for name, (_, some, _) in words.items():
        check(name, some)
        go(name)
        missing.update({part for part in parts(some) if part not in words and part not in foundation and not part.isdigit()})
    return level, missing


def page():
    foundation, words = structures()
    level, missing = standing()
    every = sorted({*Vocabulary().kind, *words, *missing}, key=str.lower)
    path = HERE / "docs/structure.json"
    new = {
        "foundation": [[name, says] for name, (_, says) in foundation.items()],
        "words": [[name, branch, some, says, level[name]] for name, (branch, some, says) in words.items()],
        "former": [list(one) for one in FORMER],
        "missing": sorted(missing.items(), key=lambda one: (-one[1], one[0])),
        "every": every,
    }
    old = json.loads(path.read_text()) if path.exists() else {}
    if {k: v for k, v in old.items() if k != "changed"} != json.loads(json.dumps(new)):
        path.write_text(json.dumps({"changed": datetime.now(timezone.utc).isoformat(timespec="seconds"), **new}, ensure_ascii=False, separators=(",", ":")))
        print("wrote docs/structure.json")


def main(args):
    level, missing = standing()
    built = sum(one is not None for one in level.values())
    print(f"{built} words are built down to the foundation, and {len(level) - built} are started. {len({*Vocabulary().kind, *level})} words in all.")
    if missing:
        print("Missing parts:", ", ".join(name for name, _ in missing.most_common(20)))
    if args == ["page"]:
        page()


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Problem as problem:
        sys.exit(f"WRONG: {problem}")
