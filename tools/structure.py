#!/usr/bin/env python3
"""What every word means, in a few plain English words: which are explained down to the foundation, and which aren't.

  structure.py          say how far it is, and which words are missing
  structure.py page     also update the page that shows it (docs/structure.html reads docs/structure.json)
  structure.py good WORD ...   note that these words are good (english/good.txt); bad WORD ... takes them out

The definitions are in english/structure.txt.
"""
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from vocabulary import Vocabulary

HERE = Path(__file__).resolve().parent.parent
SMALL = set("a an the of on at around with that to than per from for between over after before against each everywhere any as is where there how another so its own it by across what but then yes nobody towards was are like way together through away itself for much other to since until some both".split())  # words that only seem to join others: they have no definition yet
ARTICLES = {"a", "an", "the"}  # these really say nothing
SIGNS = {"∈": "in", "=": "same", "∪": "union", "+": "sum", "×": "product", "^": "power", "<": "less", "⊆": "part", "∩": "intersection"}
FORM = {}  # {word: how it's used}, such as "union a b"
SAME = {}  # {other name: word}, for names that mean exactly the same
NUMBERS = set("zero one two three four five six seven eight nine ten first second third fourth fifth sixth seventh eighth ninth tenth".split())


class Problem(Exception):
    pass


RULES = {"What you may do": [], "What is always true": [], "Rules you can add": [], "The ladder of numbers": [], "What follows": [], "The rainbow": [], "A lesson": []}


def read():
    """The foundation as {word: what it says} (the first words say nothing), its rules in RULES, and the rest as {word: (branch, [definitions])} and [(word, what people used to think, until when)]."""
    foundation, words, former, branch = {}, {}, [], ""
    for some in RULES.values():
        some.clear()
    SAME.clear()
    FORM.clear()
    for number, line in enumerate((HERE / "english/structure.txt").read_text().splitlines(), 1):
        if line.startswith("## "):
            branch = line[3:]
        elif line and line[0] != "#":
            name, equals, says = line.partition(" = ")
            some = says.split(" | ")
            form, *others = name.split(", ")
            name = form if form.endswith(" was") else form.split()[0]
            if branch == "First words":
                name, *others = line.split(", ")
                foundation[name] = ""
                SAME.update(dict.fromkeys(others, name))
            elif branch in RULES:
                RULES[branch].append([one.strip() for one in line.split("|")])
            elif not equals:
                raise Problem(f"structure.txt line {number} isn't 'word = definition'")
            elif name.endswith(" was"):
                former.append((name.removesuffix(" was"), *some))
            elif name in words or name in foundation:
                raise Problem(f"{name} is there twice")
            else:
                words[name] = branch, some
                if form != name:
                    FORM[name] = form
                SAME.update(dict.fromkeys(others, name))
    if twice := {*SAME} & {*words, *foundation}:
        raise Problem(f"{', '.join(twice)} is there twice")
    return foundation, words, former


def known(word, names):
    """The word that a form belongs to: dimensions, changing, repeating."""
    for stem in (word, word.removesuffix("s"), word.removesuffix("es"), word.removesuffix("ing"), word.removesuffix("ing") + "e", word.removesuffix("ed"), word.removesuffix("r"), word.removesuffix("er"), word.removesuffix("est"), re.sub(r"(.)\1ing$", r"\1", word)):
        if stem in names or stem in NUMBERS or stem in SAME:
            return SAME.get(stem, stem)
    return word


def used(definition, names):
    """The words of a definition, without those that only join the others. A sign is a word, a single letter isn't, and brackets with commas are pairs."""
    found = [SIGNS.get(word) or known(word, names) for word in re.findall(r"[a-z][a-z-]+|[∈=∪+×^<⊆∩]", definition.lower()) if word not in SMALL]
    return found + ["pair"] * bool(re.match(r"\(.*,", definition))


def hidden(name, words, seen=None):
    """The words without a definition that a word needs somewhere below it."""
    seen = {name} if seen is None else seen
    if name not in words:
        return {name} & SMALL
    out = {word for word in re.findall(r"[a-z][a-z-]*", words[name][1][0].lower()) if word in SMALL - ARTICLES}
    for part in used(words[name][1][0], {*words, *read()[0]}):
        if part not in seen:
            seen.add(part)
            out |= hidden(part, words, seen)
    return out


def standing():
    """{word: how many levels it is above the foundation}, or None if a word in it has no definition yet, and those words."""
    foundation, words, former = read()
    words = dict(words)
    names, level, missing = {*foundation, *words}, {}, Counter()

    def go(name, above=()):
        if name in foundation or name in NUMBERS and name not in words:
            return 0
        if name in above:
            raise Problem(f"{name} is explained by itself: {' > '.join([*above, name])}")
        if name not in words:
            return None
        if name not in level:
            below = [go(part, (*above, name)) for part in used(words[name][1][0], names) if part != name]  # a word may use itself, as number does
            level[name] = None if None in below else 1 + max(below, default=0)
        return level[name]

    for name, (_, some) in words.items():
        go(name)
        missing.update({part for part in used(some[0], names) if part not in names and part not in NUMBERS})
    for _, says in RULES["A lesson"]:  # what the teacher and the student say, and what isn't explained yet
        missing.update({part for part in used(says, names) if part not in names and part not in NUMBERS})
    for name, *_ in former:
        if name not in words:
            raise Problem(f"{name} only has a definition from the past")
    return level, missing


def shared():
    """{definition: the words that it can mean}, for those that can mean several."""
    _, words, _ = read()
    out = {}
    for name, (_, some) in words.items():
        for one in some:
            out.setdefault(one.lower(), []).append(name)
    return {one: names for one, names in out.items() if names[1:]}


def line(name):
    """A word with its definitions as they are now, or only the word if it has none."""
    says = " | ".join(read()[1].get(name, ("", []))[1])
    return f"{name} = {says}" if says else name


def good():
    """The words that were said to be good and still have the same definition."""
    lines = {one.strip() for one in (HERE / "english/good.txt").read_text().splitlines() if one.strip() and one[0] != "#"}
    words = read()[1]
    return {name for name in (*words, *SMALL, *NUMBERS) if line(name) in lines}


def judge(names, are_good):
    path = HERE / "english/good.txt"
    words = read()[1]
    if wrong := [name for name in names if name not in words and name not in SMALL | NUMBERS]:
        raise Problem(f"there's no word {', '.join(wrong)}")
    lines = [one for one in path.read_text().splitlines() if one[:1] == "#" or one.split(" = ")[0].strip() not in names]
    path.write_text("\n".join([*lines, *(line(name) for name in names if are_good)]) + "\n")


def page():
    foundation, words, former = read()
    level, missing = standing()
    path = HERE / "docs/structure.json"
    new = {
        "foundation": list(foundation), "rules": RULES,
        "words": [[name, branch, some, level[name]] for name, (branch, some) in words.items()],
        "former": former,
        "missing": sorted(missing.items(), key=lambda one: (-one[1], one[0])),
        "small": sorted(SMALL), "articles": sorted(ARTICLES), "signs": SIGNS, "same": SAME, "form": FORM, "good": sorted(good()), "numbers": sorted(NUMBERS),
        "every": sorted({*Vocabulary().kind, *words, *missing, *SAME}, key=str.lower),
    }
    old = json.loads(path.read_text()) if path.exists() else {}
    if {k: v for k, v in old.items() if k != "changed"} != json.loads(json.dumps(new)):
        path.write_text(json.dumps({"changed": datetime.now(timezone.utc).isoformat(timespec="seconds"), **new}, ensure_ascii=False, separators=(",", ":")))
        print("wrote docs/structure.json")


def main(args):
    if args[:1] in (["good"], ["bad"]):
        judge(args[1:], args[0] == "good")
        args = ["page"]
    level, missing = standing()
    built = sum(one is not None for one in level.values())
    if RULES["A lesson"]:
        names = {*read()[0], *read()[1]}
        gone = [len([part for part in used(one, names) if part not in names and part not in NUMBERS]) for _, says in RULES["A lesson"] for one in says.split(" -> ")[:1] if " -> " in says], [len([part for part in used(one, names) if part not in names and part not in NUMBERS]) for _, says in RULES["A lesson"] for one in says.split(" -> ")[-1:] if " -> " in says]
        print(f"In the lesson, {sum(gone[0])} unexplained words stand before the arrows, and {sum(gone[1])} after them.")
    print(f"{built} words are explained down to the foundation, and {len(level) - built} are started. {len({*Vocabulary().kind, *level})} words in all.")
    words = read()[1]
    print(f"{sum(not hidden(name, words) for name in words)} of them without any undefined joining word below them.")
    print(f"{len(good())} are good, and {len({*words, *SMALL, *NUMBERS}) - len(good())} need work.")
    for one, names in shared().items():
        print(f"  \"{one}\" can mean {', '.join(names)}")
    if missing:
        print("Missing:", ", ".join(sorted(missing)))
    if args == ["page"]:
        page()


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Problem as problem:
        sys.exit(f"WRONG: {problem}")
