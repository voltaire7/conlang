#!/usr/bin/env python3
"""Checks atoms.txt, the ideas underneath the particles.

  atoms.py              which ideas break down into atoms, and which collide
  atoms.py pairs        which ideas are opposites, and which opposites have no name
  atoms.py NAME         take one idea apart
"""
import re
import sys
from collections import Counter, defaultdict

import lang

TABLE = lang.HERE / "atoms.txt"
POINT = "something"


def parse(text):
    """Words and brackets into (describers, head), with the last word as the head."""
    rest = re.findall(r"[()]|[^\s()]+", text)

    def group(closing):
        items = []
        while rest and rest[0] != ")":
            token = rest.pop(0)
            items.append(group(True) if token == "(" else token)
        if closing and not rest:
            raise lang.Problem("a bracket is never closed")
        if closing:
            rest.pop(0)
        if not items:
            raise lang.Problem("there is nothing in the brackets")
        return items[0] if len(items) == 1 else (tuple(items[:-1]), items[-1])

    tree = group(False)
    if rest:
        raise lang.Problem("a bracket is closed but never opened")
    return tree


class Ideas:
    def __init__(self, path=TABLE):
        self.atoms, self.ideas, self.refused = [], {}, {}
        for where, line in lang.lines(path):
            if line.startswith("atoms "):
                self.atoms = line.split()[1:]
                continue
            match = re.fullmatch(r"(\S+) ([=~?]) (.+)", line)
            if not match:
                raise lang.Problem(f"{where}: expected 'name = atoms : what that says'")
            name, mark, rest = match.groups()
            if name in self.ideas or name in self.refused:
                raise lang.Problem(f"{where}: '{name}' is defined twice")
            if mark == "?":
                self.refused[name] = rest
                continue
            text, colon, says = rest.partition(" : ")
            if not colon:
                raise lang.Problem(f"{where}: '{name}' doesn't say what it means")
            try:
                self.ideas[name] = (parse(text), mark == "~", says, text)
            except lang.Problem as problem:
                raise lang.Problem(f"{where}: {problem}") from None
        self.full = {name: self.expand(name) for name in self.ideas}

    def expand(self, node, path=()):
        """All the way down to atoms."""
        if isinstance(node, tuple):
            describers, head = node
            parts, head = [self.expand(d, path) for d in describers], self.expand(head, path)
            if isinstance(head, tuple):
                parts, head = parts + list(head[0]), head[1]
            return settle(parts, head)
        if node == POINT or node.removeprefix("-") in self.atoms:
            return node
        if node in path:
            raise lang.Problem(f"'{node}' is defined in terms of itself: {' > '.join([*path, node])}")
        if node.startswith("-") or node not in self.ideas:
            hint = "only an atom can be negated" if node.removeprefix("-") in self.ideas else "it's neither an atom nor an idea"
            raise lang.Problem(f"'{path[-1] if path else node}' uses '{node}', but {hint}")
        return self.expand(self.ideas[node][0], (*path, node))


def settle(parts, head):
    """A bare atom describes everything after it, so it stays put. Groups next to each other can swap."""
    out, groups = [], []
    for part in [*parts, None]:
        if isinstance(part, tuple):
            groups.append(part)
            continue
        out += sorted(groups, key=repr)
        groups = []
        if part is not None:
            out.append(part)
    return tuple(out), head


def turn(tree):
    """The same idea seen from the other side: from becomes to, and to becomes from."""
    if isinstance(tree, tuple):
        return settle([turn(d) for d in tree[0]], turn(tree[1]))
    return {"from": "to", "to": "from", "-from": "-to", "-to": "-from"}.get(tree, tree)


def flips(tree):
    """Every idea that is one minus away."""
    if isinstance(tree, tuple):
        describers, head = tree
        for i, d in enumerate(describers):
            for new in flips(d):
                yield settle([*describers[:i], new, *describers[i + 1 :]], head)
        for new in flips(head):
            yield settle(describers, new)
    elif tree != POINT:
        yield tree[1:] if tree[0] == "-" else "-" + tree


def leaves(tree):
    if isinstance(tree, tuple):
        return sum((leaves(d) for d in tree[0]), []) + leaves(tree[1])
    return [tree]


def show(tree):
    if isinstance(tree, tuple):
        return " ".join([*(f"({show(d)})" if isinstance(d, tuple) else d for d in tree[0]), show(tree[1])])
    return tree


def check(ideas):
    particles, _, _ = lang.load_particles()
    stretched = [n for n, idea in ideas.ideas.items() if idea[1]]
    groups = [("particles", list(particles)), ("ideas from the charts", [n for n in [*ideas.ideas, *ideas.refused] if n not in particles])]
    for title, names in groups:
        lost = [n for n in names if n not in ideas.ideas and n not in ideas.refused]
        good = [n for n in names if n in ideas.ideas and n not in stretched]
        print(f"{len(names)} {title}: {len(good)} break down, {sum(n in stretched for n in names)} are a stretch, {sum(n in ideas.refused for n in names)} refuse" + (f", {len(lost)} missing: {', '.join(lost)}" if lost else ""))

    same, pieces = defaultdict(list), defaultdict(list)
    for name, tree in ideas.full.items():
        same[tree].append(name)
        pieces[frozenset(Counter(leaves(tree)).items())].append(name)
    collisions = [names for names in same.values() if len(names) > 1]
    print(f"\nIdeas that come out the same: {len(collisions) or 'none'}")
    for names in collisions:
        print(f"  {' = '.join(names)}  ({show(ideas.full[names[0]])})")
    twins = [names for names in pieces.values() if len(names) > 1 and names not in collisions]
    print(f"Same atoms, told apart only by how they join: {len(twins) or 'none'}")
    for names in twins:
        print("  " + ", ".join(names))
    print(f"\nA stretch: {', '.join(stretched)}")
    for name, why in ideas.refused.items():
        print(f"Refuses: {name}, {why}")

    uses = Counter(leaf.removeprefix("-") for tree in ideas.full.values() for leaf in set(leaves(tree)))
    print("\nIdeas that need each atom: " + ", ".join(f"{a} {uses[a]}" for a in sorted(ideas.atoms, key=lambda a: -uses[a])))
    sizes = {n: len(leaves(t)) for n, t in ideas.full.items()}
    print(f"Size: {sum(sizes.values()) / len(sizes):.1f} atoms on average, {max(sizes.values())} at most ({max(sizes, key=sizes.get)})")
    return 1 if collisions else 0


def pairs(ideas):
    named = {tree: name for name, tree in ideas.full.items()}
    turned, own, minus, nameless = set(), [], set(), []
    for name, tree in ideas.full.items():
        other = turn(tree)
        if other == tree:
            if {"from", "to"} & {leaf.removeprefix("-") for leaf in leaves(tree)}:
                own.append(name)
        elif other in named:
            turned.add(tuple(sorted((name, named[other]))))
        else:
            nameless.append((name, other))
        minus |= {tuple(sorted((name, named[f]))) for f in flips(tree) if f in named and named[f] != name}
    for title, found in (("Opposites by turning around", turned), ("Opposites by one minus", minus)):
        print(f"{title}: {len(found)}")
        print("  " + ", ".join(" / ".join(p) for p in sorted(found)))
    print(f"Their own opposite, the same from both sides: {', '.join(own) or 'none'}")
    print(f"Turned around, these have no name yet: {len(nameless)}")
    for name, tree in nameless:
        print(f"  {name:14} {show(tree)}")
    return 0


def explain(ideas, name):
    if name in ideas.refused:
        print(f"{name} doesn't break down: {ideas.refused[name]}")
        return 1
    if name not in ideas.ideas:
        raise lang.Problem(f"I don't know '{name}'")
    _, stretch, says, text = ideas.ideas[name]
    print(f"{name}: {says}" + (" (a stretch)" if stretch else ""))
    print(f"  built from: {text}")
    tree = ideas.full[name]
    print(f"  in atoms:   {show(tree)}")
    named = {t: n for n, t in ideas.full.items()}
    print(f"  turned:     {named.get(turn(tree), show(turn(tree)) + ' (no name)')}")
    return 0


if __name__ == "__main__":
    try:
        if len(sys.argv) > 2:
            print(__doc__.strip(), file=sys.stderr)
            sys.exit(2)
        if len(sys.argv) == 1:
            sys.exit(check(Ideas()))
        sys.exit(pairs(Ideas()) if sys.argv[1] == "pairs" else explain(Ideas(), sys.argv[1]))
    except lang.Problem as problem:
        print(f"Problem: {problem}", file=sys.stderr)
        sys.exit(2)
