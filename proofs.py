#!/usr/bin/env python3
"""Proofs in Latis. A foundation is a file of axioms, and you can swap it.

  proofs.py                  check every proof in every foundation
  proofs.py sets             only one
  proofs.py sets no-loop     show one axiom, word or theorem
  proofs.py duel 1           judge your proofs in duels/1/proof.txt
  proofs.py duel 1 help 2    the atoms of round 2, if you can't read the glyphs
  proofs.py draw             draw every foundation and duel

A proof adds the opposite of what is to be proved. If that contradicts the
axioms it names, it is proved. The checker doesn't look for proofs, it only
checks them, and it can only use what a proof names.
"""
import re
import sys

import grids
from grids import HERE, INK, SOFT, Problem, facts, fits, split

FOLDER = HERE / "foundations"
DUELS = HERE / "duels"
SLOTS = ("it", "that", *(str(-n) for n in range(1, 10)))
MEANS = {  # what "joined", "both" and "apart" do in each kind of foundation
    "sets": {},
    "numbers": {"joined": "sum", "both": "product"},
    "ways": {"joined": "sum", "both": "product", "apart": "way"},
}
KINDS = {"sets": {"many"}, "numbers": set(), "ways": {"way", "any"}}  # what a pointer can be, if not one thing


class Foundation:
    def __init__(self, path, *more):
        self.name, self.latis = path.stem, grids.Latis()
        self.latis.words = {"if": self.latis.words["if"]}  # a foundation only has the atoms, "if" and its own words
        self.about, self.known, self.says, self.other = "sets", {}, {}, {}
        self.kind, self.proofs, self.last = {}, {}, None
        self.written, self.steps = [], {}
        for file in (path, *more):
            self.last, self.written = None, []
            for number, line in enumerate(file.read_text().splitlines(), 1):
                line = line.split("#")[0].strip()
                try:
                    if line and file.name == "proof.txt" and line.split()[0] not in ("round", "by", "start", "step", "theorem", "word"):
                        raise Problem("in a duel you can write rounds, and theorems and words of your own, but no axioms")
                    if line:
                        self.read(line)
                except Problem as problem:
                    raise Problem(f"{file.name} line {number}: {problem}") from None
        self.who = {"it": "it", "that": "that", "free": MEANS[self.about]}

    def read(self, line):
        first, _, rest = line.partition(" ")
        if first == "about":
            if rest not in MEANS:
                raise Problem(f"a foundation can be about {', '.join(MEANS)}")
            self.about = rest
        elif first == "round":
            self.last = f"round-{rest}"
            if self.last not in self.proofs:
                raise Problem(f"there is no round '{rest}'")
            self.written.append(self.last)
        elif first == "steps" and self.last:
            self.steps[self.last] = int(rest)
        elif first in ("by", "start", "step") and self.last:
            self.proofs[self.last].setdefault(first, []).extend(split(rest, " "))
        elif match := re.fullmatch(r"(word|axiom|theorem) (\S+)((?: (?:many|way|any|it|that|-\d))*) = (.+) : (.+)", line):
            kind, name, pointers, text, says = match.groups()
            if name in self.kind:
                raise Problem(f"'{name}' is already taken")
            self.kind[name], self.says[name], self.other[name] = kind, says, self.pointers(pointers.split())
            self.last = name if kind == "theorem" else None
            self.written += [name] if kind == "theorem" else []
            if kind == "word":
                self.latis.words[name] = self.latis.piece(text) if len(split(text, " ")) == 1 else [a for p in split(text, " ") for a in self.latis.piece(p)]
                self.latis.parse(self.latis.words[name])
                return
            given, arrow, goal = text.rpartition("->") if kind == "theorem" else ("", "->", text)
            if not arrow:
                raise Problem("expected 'theorem name = what is given -> what is proved : what it says'")
            rows = [[self.latis.about(word) for word in split(part, " ")] for part in (given, goal)]
            if kind == "theorem":
                self.proofs[name] = {}
                if len(rows[1]) != 1 or rows[1][0][0] not in ("same", "different", "joined", "apart"):
                    raise Problem("what is proved has to be one word that starts with same, different, joined or apart")
            self.known[name] = rows
        else:
            raise Problem(f"can't read '{line}'")

    def pointers(self, words):
        """Which pointers aren't one thing: way it that -> {"it": "way", "that": "way"}"""
        out, kind = {}, None
        for word in words:
            if word in SLOTS and kind:
                out[word] = kind
            elif word in KINDS[self.about]:
                kind = word
            else:
                raise Problem(f"didn't expect '{word}' here")
        return out

    def facts(self, rows):
        return [f for row in rows for f in facts(self.latis.parse(row), self.who, 0)]

    def use(self, text, inside, sofar):
        """What an axiom or a proved theorem says about something, like pairing(it, that)."""
        match = re.fullmatch(r"([^\s()]+)(?:\((.+)\))?", text)
        name = match and match[1]
        if name not in self.known:
            raise Problem(f"there is no axiom or theorem '{name}'")
        if name not in sofar:
            raise Problem(f"'{name}' isn't proved yet at this point")
        given = [[a for part in split(some, " ") for a in self.latis.piece(part)] for some in split(match[2] or "", ",")]
        if len(given) > len(SLOTS) or self.about == "sets" and len(given) > 3:
            raise Problem(f"'{text}' has too many pointers")
        needs, kinds = self.other[name], []
        used = {t[0] if len(t) == 1 else str(grids.value(t)) for rows in self.known[name] for row in rows for t in grids.subtrees(self.latis.parse(row)) if len(t) == 1 or (grids.value(t) or 0) < 0}
        for i, slot in enumerate(SLOTS):
            if slot not in used or self.about == "numbers" or self.about == "sets" and slot == "-2":
                continue
            row = given[i] if i < len(given) else list(grids.counted(int(slot))) if slot[0] == "-" else [slot]
            kind, wanted = self.sort(self.latis.parse(row), inside), needs.get(slot, "one")
            if wanted == "any":
                kinds.append(kind)
            if wanted != "many" and not (wanted == "any" and kind & {"way", "size", "any"}) and wanted not in kind:
                raise Problem(f"in '{text}', '{' '.join(row)}' isn't {dict(one='one thing', way='a way', any='a way or a size')[wanted]}")
        if kinds and not set.intersection(*kinds):
            raise Problem(f"'{text}' mixes ways and sizes")
        for row in given:
            self.latis.parse(row)
        told, goal = ([self.latis.replace(row, given) for row in rows] for rows in self.known[name])
        return [("if", self.facts(told), self.facts(goal))] if told else self.facts(goal)

    def sort(self, tree, inside):
        """What a tree surely points at: one thing, a way, a size, or none of these if it could be many."""
        n = grids.value(tree)
        if len(tree) == 1 or n is not None and n < 0:
            kind = inside.get(tree[0] if len(tree) == 1 else str(n), "one")
            return {"any": {"any"}, "many": set()}.get(kind, {kind})
        if self.about == "sets":
            return {"one"} if tree[0] == "outside" else set()
        if n == 0:
            return {"way", "size", "any"}
        parts = [self.sort(t, inside) for t in tree[1:]]
        if tree[0] == "apart" and all("one" in part for part in parts):
            return {"way"}
        if tree[0] == "both" and all("way" in part for part in parts):
            return {"size"}
        if tree[0] in ("joined", "more", "less"):
            return set.intersection(*parts) - {"one"}
        return set()

    def prove(self, name, sofar):
        """None if a theorem is proved, or what is wrong."""
        told, (goal,) = self.known[name]
        proof, other = self.proofs[name], self.other[name]
        about = lambda row, what: self.latis.replace(row, [what])
        if set(proof) == {"by"}:
            parts = [("", told, goal, proof["by"])]
        elif set(proof) == {"start", "step"} and self.about == "numbers" and not told:
            parts = [("start: ", [], about(goal, ["different", "it", "it"]), proof["start"]), ("step: ", [goal], about(goal, ["after", "it"]), proof["step"])]
        else:
            return "it needs 'by', or 'start' and 'step' if everything is a number"
        for part, given, wanted, used in parts:
            known = self.facts(given) + [f for text in used for f in self.use(text, other, sofar)]
            if not fits(known):
                return part + "what it uses already contradicts itself"
            if fits(known + self.facts([[self.latis.turned[wanted[0]], *wanted[1:]]])):
                return part + "the opposite could still be true"
        return None

    def check(self):
        sofar, wrong = set(), []
        for name, kind in self.kind.items():
            if kind == "theorem":
                try:
                    problem = self.prove(name, sofar)
                except Problem as why:
                    problem = str(why)
                if problem:
                    wrong.append(f"{name}: {problem}")
                    continue
            sofar.add(name)
        count = lambda kind: sum(k == kind for k in self.kind.values())
        print(f"{self.name}: {count('axiom')} axioms, {count('theorem') - len(wrong)} of {count('theorem')} theorems proved")
        for problem in wrong:
            print(f"  WRONG: {problem}")
        return bool(wrong)

    def rows(self, name):
        if self.kind[name] == "word":
            return [self.latis.words[name]]
        told, goal = self.known[name]
        return told + goal


def open_duel(number):
    folder = DUELS / number
    if not (folder / "theorems.txt").exists():
        raise Problem(f"there is no duel '{number}'")
    name = (folder / "theorems.txt").read_text().split("foundation: ")[1].split()[0]
    return Foundation(FOLDER / f"{name}.txt", folder / "theorems.txt", folder / "proof.txt")


def judge(number):
    """Read the proofs in a duel, and say what is proved."""
    duel, won = open_duel(number), 0
    rounds = [name for name in duel.kind if name.startswith("round-")]
    mine = [name for name in duel.kind if name in duel.written and name not in rounds]
    sofar = {name for name in duel.kind if name not in rounds and name not in mine}
    if any(duel.prove(name, sofar - {name}) for name in duel.proofs if name in sofar):
        raise Problem("something in the foundation isn't proved any more")
    said = {}
    for name in dict.fromkeys(duel.written):
        used = [text for some in duel.proofs[name].values() for text in some]
        if not used:
            continue
        try:
            problem = duel.prove(name, sofar)
        except Problem as why:
            problem = str(why)
        if problem:
            said[name] = f"not proved yet: {problem}"
            continue
        extra = []
        for how, some in list(duel.proofs[name].items()):
            for text in some:  # leave out one after the other, as long as it's still proved
                kept = duel.proofs[name][how]
                duel.proofs[name][how] = [other for other in kept if other is not text]
                if duel.prove(name, sofar) is None:
                    extra.append(text)
                else:
                    duel.proofs[name][how] = kept
        sofar.add(name)
        said[name] = f"PROVED in {len(used)} steps" + (f". It works without these: {' '.join(extra)}" if extra else "")
    for name in mine:
        print(f"{name}: {said.get(name, 'no proof yet')}")
    for name in rounds:
        print(f"{name.replace('-', ' ')}: {said.get(name, 'no proof yet')}")
        if name in sofar:
            won += 1
            print(f"  It says: {duel.says[name]}. Claude needed {duel.steps[name]} steps.")
    print(f"{won} of {len(rounds)} won")
    return 0


def draw_duel(number):
    duel, out, step = open_duel(number), [], 14
    put, text = grids.pen(out)
    text(48, 56, f"Duel {number}", 26, INK)
    text(48, 82, "The first sentence is what is given, the second is what you have to prove.", 14)
    y = 124
    for name in (n for n in duel.kind if n.startswith("round-")):
        text(48, y, name.replace("-", " ").capitalize(), 18, INK)
        y += 24
        page = grids.set_out(duel.latis, duel.known[name], 20)
        for i, line in enumerate(page):
            for j, shape in enumerate(line):
                if shape:
                    put(48 + j * 3 * step, y + i * 3 * step, step, shape)
        y += len(page) * 3 * step + 50
    grids.legend(grids.Latis(), put, text, y)
    grids.page(f"duels/{number}/glyphs.svg", out, 1090, y + 258)


def draw(foundation):
    out, step = [], 9
    width = max(len(grids.write(foundation.latis, row)) for name in foundation.known for row in foundation.rows(name))  # no word is ever split
    put, text = grids.pen(out)
    y = 40
    for kind, title in (("axiom", "Axioms"), ("theorem", "Theorems")):
        text(48, y + 20, f"{title} of {foundation.name}", 24, INK)
        y += 52
        for name in (n for n, k in foundation.kind.items() if k == kind):
            page = grids.set_out(foundation.latis, [foundation.rows(name)], width)
            for i, line in enumerate(page):
                for j, shape in enumerate(line):
                    if shape:
                        put(48 + j * 3 * step, y + i * 3 * step, step, shape)
            text(48 + width * 3 * step + 24, y + 12, name.replace("-", " "), 16, INK)
            text(48 + width * 3 * step + 24, y + 30, foundation.says[name], 12)
            y += len(page) * 3 * step + 30
        y += 20
    height = y + 10
    grids.page(f"foundations/{foundation.name}.svg", out, 48 + width * 3 * step + 700, height)


def main(args):
    found = [Foundation(path) for path in sorted(FOLDER.glob("*.txt"))]
    if args == ["draw"]:
        for foundation in found:
            draw(foundation)
        for folder in sorted(DUELS.glob("*/theorems.txt")):
            draw_duel(folder.parent.name)
        return 0
    if args[:1] == ["duel"] and len(args) == 2:
        return judge(args[1])
    if args[:1] == ["duel"] and len(args) == 4 and args[2] == "help":
        duel, name = open_duel(args[1]), f"round-{args[3]}"
        if name not in duel.known:
            raise Problem(f"there is no round '{args[3]}'")
        for title, rows in zip(("given:   ", "to prove:"), duel.known[name]):
            for row in rows:
                print(title, " ".join(row))
        return 0
    if args:
        found = [f for f in found if f.name == args[0]]
        if not found:
            raise Problem(f"there is no foundation '{args[0]}'")
    if len(args) == 2:
        foundation, name = found[0], args[1]
        if name not in foundation.kind:
            raise Problem(f"{foundation.name} has no '{name}'")
        print(f"{foundation.kind[name]} {name}: {foundation.says[name]}")
        for row in foundation.rows(name):
            print(f"  {' '.join(row)}")
        for how, used in foundation.proofs.get(name, {}).items():
            print(f"  {how}: {' '.join(used)}")
        return 0
    if len(args) > 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    return int(any([foundation.check() for foundation in found]))


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Problem as problem:
        print(f"Problem: {problem}", file=sys.stderr)
        sys.exit(2)
