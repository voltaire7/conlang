#!/usr/bin/env python3
"""Finds what a text says against itself, for translate.py and the website.

  contradictions.py "The cat is alive. The cat is dead."
  contradictions.py read "house old / house young"     the same for signs, with "/" for the empty cell
  contradictions.py read "man [1-4 4-5 4-7 5-6] / man [1-2 2-6 5-6 5-7]"     or for any shapes, also those without a word

There is no list of opposites. Two words can't both be true of a thing when one is made
of something that the other says there's none of: "dark" is little light. And the lines of a
glyph say a law, whether it's a word or not: nothing can fade and grow at once, and there
can't be both more and less of it than elsewhere.

grids.py also knows from the atoms alone what can't be true together. But it takes every
sentence for a moment later than the one before, and then the cat has simply died in
between. This says which sentences are about the same moment: those in the present, as
long as nothing happens in them. It also looks for something that is and isn't so, and
for what breaks a rule like "all dogs are animals".
"""
import re
import sys
from collections import defaultdict

import glyphs
import grids
import laws

# words that say it's another moment
LATER = re.compile(r"\b(then|now|later|soon|again|finally|suddenly|once|after|afterwards|before|when|while|until|since|during|already|sometimes|often|usually|occasionally|rarely|always|never|yesterday|today|tonight|tomorrow|(?:in|at|on|this|last|next|every) (?:the )?(?:mornings?|evenings?|afternoons?|nights?|noon|midnight|day|week|month|year|summer|winter|spring|autumn|mondays?|tuesdays?|wednesdays?|thursdays?|fridays?|saturdays?|sundays?|weekends?|work|home|school|\d+)|becomes?|gets?|turns?|will|used to|anymore|any more|no longer|longer|if|would|could|might|may)\b", re.I)
# after these, something can be different
EVENTS = set("close-it open-it die kill make break give take put go come leave buy sell lose find eat drink move begin stop stop-it finish-it wake wake-up fall change build burn clean- wash fill empty-it write send bring win paint cut arrive return enter grow".split())


class Opposites:
    """Which words can't be true of the same thing at once. Nobody wrote them down: it follows from what each word is made of."""

    def __init__(self, latis):
        self.latis, self.seen, self.told, self.signs = latis, {}, {}, glyphs.signs()
        self.light = same_order(latis.parse(latis.words[latis.find("light")]))

    def name(self, word):
        return self.latis.same.get(word, word)

    def kinds(self, word):
        """What a word is by its definition, and by the definition of that: a king is male."""
        if word not in self.seen:
            self.seen[word] = {word}
            parts = grids.split(self.latis.made.get(word, ""), " ")
            for part in parts if parts[:1] and parts[0] not in self.latis.takes else ():
                if found := re.fullmatch(r"([a-z'-]+)(?:\(x\))?|equal\(interior x, ([a-z'-]+)\)", part):
                    if (other := self.name(found[1] or found[2])) != word and other not in self.latis.takes:
                        self.seen[word] |= self.kinds(other)
        return self.seen[word]

    def tree(self, word):
        """The atoms of a word, or of something like "excess(big)"."""
        return same_order(self.latis.parse(self.latis.about(word)))

    def says(self, word):
        """What a word says there is, a lot, little or nothing of."""
        if word in self.told:
            return self.told[word]
        some, much, little, none = told = set(), set(), set(), set()
        parts = halves(self.tree(word))
        loose = len(parts) > 1 and word not in self.latis.core and not all(self.light in (part, *part[1:]) for part in parts)  # brown is an orange light, and little of it
        if len(parts) == 1:
            much.add(parts[0])
        for one in self.kinds(word):
            tree = self.tree(one)
            if not loose or one == word or len(halves(tree)) > 1:
                some.add(tree)
            for part in halves(tree):
                if part[0] in ("excess", "deficit"):  # a horse is fast, but that is only usual
                    if not loose or one in self.latis.core and part != tree or part[1] == LATER_ON and one == word and "(successor x)" in self.latis.made.get(word, ""):  # whether anything still comes of it isn't a matter of what's usual, but a thief can be dead
                        (much if part[0] == "excess" else little).add(part[1])
                    continue
                if loose and part[0] == "equal" and any(part[k][0] in ("excess", "deficit") and (part[3 - k] == EVERYTHING or grids.value(part[3 - k])) for k in (1, 2)):  # and so is it for butter to be yellow
                    continue
                some.add(part)
                if part[0] == "disjoint" and ("x",) in part[1:]:  # it is without that
                    none |= set(part[1:]) - {("x",), LATER_ON}  # apart from what it is next: that's only movement
                elif part[0] == "equal" and NOTHING in part[1:]:
                    none |= set(part[1:]) - {NOTHING}
                elif part[0] == "equal":  # its light is a 43, or all there is: so there is light
                    some |= {part[k] for k in (1, 2) if part[3 - k] == EVERYTHING or grids.value(part[3 - k]) is not None} - {CORE}
                elif part[0] == "or":  # that not all of it is so
                    none.add(denied(part))
                elif part[0] == "distinct":
                    none.add(("equal", *part[1:]))
                    none |= {side for side in part[1:] if side[0] == "potential" and side[1] in part[1:]}  # impossible: it isn't what it could be
        none |= {tree[1] for tree in none if tree[0] == "potential" and "y" not in grids.flat(tree)}  # what can't be, isn't
        none |= {same_order(("equal", part[k][1], part[3 - k])) for part in none if part[0] == "equal" for k in (1, 2) if part[k][0] == "potential" and grids.value(part[3 - k]) is None}  # and if it can't be that, it isn't
        some |= {MIND for one in self.kinds(word) if one in self.latis.core for tree in [self.tree(one)] if (one == word or not loose or one == "feel") and tree[0] == "equal" and HERE in tree[1:] and tree[3 - tree.index(HERE)][1:] and grids.amount(tree[3 - tree.index(HERE)]) is None}  # "in here is that ..." is what makes a mind
        if any(part in some | much | little for part in (MIND, SOMEONE, FEELING, CANFEEL)):
            some.add(SELF)  # what can feel or want something can also hold that it is itself
        some |= {CORE for part in some if part[0] == "equal" and CORE in part[1:] for other in [part[3 - part.index(CORE)]] if other == ("excess", LATER_ON) or other[0] == "equal" or grids.value(other) and any(CANFEEL in (p, *p[1:]) for p in some)}  # something is written there
        none -= {tree for tree in none if re.search(r"^equal equal ((?:in|ex)terior .*x) \1 ", " ".join(grids.flat(tree)))}  # what's inside it without a self isn't all that is inside it: a city has hills and people
        none = {tree for tree in none if "x" in grids.flat(tree) and tree != ("equal", ("x",), ("x",))}  # the other can be another one each time
        self.told[word] = [{tree for tree in trees if tree[0] == "equal" or not bare(tree) or tree in (("excess", LATER_ON), CORE) or trees in (much, little)} for trees in (some, much, little, none)]
        return self.told[word]

    def why(self, a, b):
        """What one of two words says there is, while the other says there isn't. Or None."""
        return self.clash(a, b) or self.other_number(self.says(a)[0], self.says(b)[0]) or self.turned(a, b)

    def clash(self, a, b):
        """The part of one word that there's nothing of in the other, or a lot and little."""
        for (some, much, little, _), (_, _, less, none) in ((self.says(a), self.says(b)), (self.says(b), self.says(a))):
            if found := (some | much | little) & none or much & less:
                return found.pop()
            for tree in none:  # all of it together: there's no alive, and the other says every part of that
                if (tree[0] == "and" or tree == ("excess", LATER_ON)) and all(part in some or part[0] == "excess" and part[1] in much for part in halves(tree)):
                    return tree

    def over(self, *words):
        """Whether one of them says that it's over: little comes after it."""
        return any(LATER_ON in self.says(word)[2] for word in words)

    @staticmethod
    def other_number(some, others):
        """Whether two words count the same thing, but not to the same number: a dog has 39 kinds in its core, and a cat 19."""
        def counted(there):
            return {(part[3 - k], EVERYTHING if part[k] == EVERYTHING else grids.value(part[k])) for part in there if part[0] == "equal" for k in (1, 2) if (part[k] == EVERYTHING or grids.value(part[k])) and grids.value(part[3 - k]) is None}  # nothing is no count: says() knows it
        return next((what for what, n in counted(some) for that, m in counted(others) if what == that and n != m), None)

    def turned(self, a, b):
        """Whether two words narrow a thing in opposite ways: "old" is "young" in the mirror, so there's more of it than elsewhere, or less."""
        rows = self.signs.row(a) or (), self.signs.row(b) or ()
        return len(rows[0]) == len(rows[1]) == 1 and self.signs.turned(rows[0][0]) == rows[1][0] and self.signs.family[rows[0][0]] in ("measure", "level difference")


LATER_ON = ("successor", ("x",))
HERE = ("interior", ("x",))
CORE = ("interior", HERE)
NOTHING, EVERYTHING = ("distinct", ("x",), ("x",)), ("union", ("exterior", ("x",)), ("x",))


def same_order(tree):
    """A tree where the order of two equal sides doesn't count."""
    inside = [same_order(some) for some in tree[1:]]
    return (tree[0], *(sorted(inside, key=str) if tree[0] in ("equal", "distinct", "union", "disjoint") else inside))


MIND = same_order(("equal", HERE, ("equal", HERE, ("equal", ("x",), ("x",)))))
SOMEONE, FEELING, CANFEEL = same_order(("equal", HERE, ("equal", ("x",), ("x",)))), same_order(("equal", HERE, same_order(("distinct", HERE, ("predecessor", HERE))))), same_order(("equal", ("potential", HERE), same_order(("distinct", HERE, ("predecessor", HERE)))))
SELF = same_order(("equal", ("potential", HERE), ("equal", ("x",), ("x",))))


def halves(tree):
    """What a word says, one thing at a time."""
    return halves(tree[1]) + halves(tree[2]) if tree[0] == "and" and grids.value(tree) is None else [tree]


def denied(tree):
    """The opposite of what a tree says."""
    if tree[0] == "or":
        return ("and", denied(tree[1]), denied(tree[2]))
    if tree[0] == "equal" and NOTHING in tree[1:]:
        return tree[2] if tree[1] == NOTHING else tree[1]
    return same_order(("equal" if tree[0] == "distinct" else "distinct", *tree[1:])) if tree[0] in ("equal", "distinct") else ("equal", NOTHING, tree)


def bare(tree):
    """Whether it only says where or when: it, inside it, before it."""
    return grids.value(tree) is not None or tree[1:] in ((), tree[1:2] * 2) or len(tree) == 2 and bare(tree[1])


def moments(it, lines):
    """When each sentence is: the same number for those about one moment."""
    times, now = [], 0
    for k, (said, words, _) in enumerate(lines):
        bare = [re.sub(r"\(.*", "", w) for w in words]
        event = any(w in EVENTS for w in bare)
        same = k and any(w == f"not({before})" for w in words for before in lines[k - 1][1])  # the cat eats, the cat does not eat
        if k and (it.story or LATER.search(said) or changed and not same):
            now += 1
        times.append(now)
        changed = event or bool(LATER.search(said))
    return times


def claims(it, lines, times):
    """What each word says about whom: (moment, word, whom, whether it's so, sentence, place). Rules apart: (if, then). And what there is none of, and is: the cat has a house, and has no house."""
    who, out, rules = {"x": "x", "y": "y"}, [], []
    none, subjects = [], []
    for s, (_, words, _) in enumerate(lines):
        for place, word in enumerate(words):
            if m := re.fullmatch(r"equal\(([xy]), (-\d+)\)", word):
                who[m[1]] = m[2]
            elif word in ("I", "I(y)", "you", "you(y)"):
                who["y" if word.endswith("(y)") else "x"] = word.split("(")[0]
        for place, word in enumerate(words):
            if m := re.fullmatch(r"if\((.+)\)", word):
                if len(two := grids.split(m[1].replace(", ", ","), ",")) == 2:
                    rules.append((two[0].replace(",", ", "), two[1].replace(",", ", "), s, place))
                continue
            so = True
            while m := re.fullmatch(r"not\((.+)\)", word):
                so, word = not so, m[1]
            if len(parts := grids.split(word, " ")) > 1 and not so:
                none.append((times[s], [p for p in parts if not p.startswith("exist(")], (who["x"], who["y"] if not any(re.fullmatch(r"[a-z'-]+\(y(, _)?\)|exist\(y\)", p) for p in parts) else None), s, place))  # not(house(y, _) have)
            if so and re.match(r"want\b", word):  # what it wants needn't be so, but it wants something
                out.append((times[s], "want", (who.get(m[1], m[1]) if (m := re.match(r"want\((\w+(?: \w)*),", word)) else who["x"], word), so, s, place))
            if len(parts) > 1 or re.match(r"(equal|or|predecessor|successor|and|called|want)\b", word):
                continue
            name, whom = word, ()
            if m := re.fullmatch(r"([a-z'-]+)\(([^()]*)\)", word):
                name, whom = m[1], tuple(m[2].split(", "))
            if name in ("I", "you", "it-is"):
                continue
            row = it.latis.words[it.latis.find(name)] if name in it.latis.made or name in it.latis.words or name in it.latis.same else ()
            if m and name in ("potential", "excess", "deficit"):  # potential(fly)
                name, whom = word, ()
            if not whom:
                whom = ("x", "y") if "y" in row else ("x",)
            whom = tuple(who.get(w, re.sub(r"\b[xy]\b", lambda m: who[m[0]], w)) for w in whom if w != "_")
            out.append((times[s], name, whom, so, s, place))
        subjects.append((who["x"], who["y"]))
    return out, rules, [(s, place, s2, [i for i, w in enumerate(lines[s2][1]) if w in parts]) for when, parts, x, s, place in none for s2 in range(len(lines))
                        if s2 != s and times[s2] == when and subjects[s2][0] == x[0] and x[1] in (None, subjects[s2][1]) and parts and set(parts) <= set(lines[s2][1])]


def was(it, english):
    """Whether a sentence is about the past."""
    words = re.findall(r"[a-z]+", english.lower())
    return any(w in ("was", "were", "had", "did") or "past" in [form for base, form in it.english.forms(w)[:1] if it.english.is_verb(base)] for w in words)


def find(it, lines):
    """Everything that is wrong, as (what to say about it, [(sentence, word)])."""
    if not hasattr(it.latis, "opposites"):
        it.latis.opposites = Opposites(it.latis)
    table = it.latis.opposites
    lines = [(next((lines[i][0] for i in range(k, -1, -1) if lines[i][0]), ""), *lines[k][1:]) for k in range(len(lines))]  # one English sentence can become two
    times, out = moments(it, lines), []

    def wrong(places, reason=""):
        places = sorted(set(places))
        said = list(dict.fromkeys(lines[s][0].strip() for s, _ in places))
        if any(old == said for _, _, old in out):
            return
        if len(said) == 1:
            text = f"“{said[0]}” contradicts itself"
        else:
            text = " and ".join([", ".join(f"“{one}”" for one in said[:-1]), f"“{said[-1]}”"]) + f" can't {'both' if len(said) == 2 else 'all'} be true"
        out.append((text + (f": {reason}" if reason else "") + ".", places, said))

    for when in (times, None):  # with the moments that the English shows, and as it's told
        if places := grids.clash(it.latis, [rows for _, _, rows in lines], when):
            if not any(re.search(r"\b(interior|exterior|successor)\b", lines[s][1][w]) or lines[s][1][w] == "time" for s, w in places):  # one of its parts, or a time around it: it can have others
                bare_ = [re.sub(r"\((?:x|I|-\d+)\)$", "", lines[s][1][w]) for s, w in places]
                known = len(places) == 2 and all(re.fullmatch("[a-z'-]+", w) for w in bare_) and table.why(*bare_)
                if known and table.over(*bare_) and len({s for s, _ in places}) == 1 and was(it, lines[places[0][0]][0]):  # the dead man worked here, when he lived
                    continue
                wrong(places, f"nothing can be “{bare_[0]}” and “{bare_[1]}” at once" if known else "")
    said, rules, none = claims(it, lines, times)
    for s, place, s2, places in none:
        wrong([(s, place), *((s2, i) for i in places)])
    by_whom = defaultdict(list)
    for claim in said:
        by_whom[claim[2]].append(claim)
        by_whom[claim[2][:1]] += [claim] * (len(claim[2]) > 1)
    for whom, some in by_whom.items():
        for n, (when, name, all_, so, s, place) in enumerate(some):
            for when2, name2, all2, so2, s2, place2 in some[:n]:
                if when == when2 and name == name2 and all_ == all2 and so != so2:
                    wrong([(s2, place2), (s, place)])
                if not so or not so2 or len(whom) > 1 or re.match("(in|ex)terior ", whom[0]):  # there are two atoms in water
                    continue
                if when == when2 and name != name2 and (why := table.why(name, name2)):
                    if s == s2 and why == table.light and re.search(r"\b(also|too|and)\b", lines[s][0]):  # a black and white dog: each part of it has a light of its own
                        continue
                    if s == s2 and table.over(name, name2) and was(it, lines[s][0]):
                        continue
                    wrong([(s2, place2), (s, place)], f"nothing can be “{name2}” and “{name}” at once")
        for first, then, s, place in rules:  # every bird can fly, and this one can't
            first, (no, then) = re.sub(r"\([xy](?:, _)?\)$", "", first), (then.startswith("not("), re.sub(r"^not\((.*)\)$", r"\1", then))
            then = re.sub(r"^([a-z'-]+)\([xy](?:, _)?\)$", r"\1", then)
            those = [c for c in some if c[3] and len(whom) == 1 and first in table.kinds(c[1])]
            for _, name, _, so, s2, place2 in some:
                if those and name == then and so == no and s2 != s:
                    wrong([(s, place), (those[0][4], those[0][5]), (s2, place2)])
    return [(text, places) for text, places, _ in out]


def spelled(text):
    """Signs, or shapes like [1-2 2-5 5-9], as shapes. With "/" for the empty cell between two sentences."""
    every = glyphs.signs()
    for part in text.split("/"):
        row = []
        for shape, word in re.findall(r"\[([^]]*)\]|(\S+)", part):
            drawn = glyphs.shape_of(shape) if shape else every.shapes(every.row(glyphs.unwritten(word)[0]) or [word])
            if shape and (wrong := glyphs.broken(drawn)):
                raise glyphs.Problem(f"[{shape}] isn't a glyph: it {', '.join(wrong)}")
            row += [drawn] if shape else drawn
        yield row


def read(opposites, rows):
    """What sentences in glyphs say against themselves, as a text for each. The glyphs needn't be words.

    A sentence that says its last thing about itself, "hot cold", or about what it narrowed, "hot water cold".
    And two sentences that are the same but for "not", or but for their end: "house old" and "house young"."""
    every, out = opposites.signs, []

    def called(shape):
        return glyphs.written(every.name[shape]) if shape in every.name else f"[{glyphs.code_of(shape)}]"

    def opposed(a, b, words=False):
        names = every.name.get(a), every.name.get(b)
        if a == b or any(every.kind.get(name) in ("Grammar", "Links", "Numbers") for name in names):
            return False
        if None in names:  # at least one of them isn't a word, so there are only the lines
            return laws.opposed(laws.law(a), laws.law(b))
        return bool(opposites.turned(*names) or words and opposites.clash(*names))

    def between(shape):
        """Whether it can stand between two things: what somebody does to something."""
        name = every.name.get(shape)
        if name is None or every.kind[name] in ("Grammar", "Links"):
            return True
        topic = opposites.latis.topic.get(name)
        return bool(re.search("doing|mind|verbs", topic)) if topic else "y" in opposites.latis.about(name)

    no = every.shape["not"]
    for row in rows:
        said = " ".join(map(called, row))
        if len(row) == 2 and opposed(*row) and not (every.name.get(row[0]) and between(row[0]) or every.name.get(row[1]) and between(row[1])):
            out.append(f"“{said}” contradicts itself: {called(row[1])} is the opposite of {called(row[0])}.")
        for a, thing, b in [row[-3:]] if len(row) > 2 else []:
            if opposed(a, b) and not between(thing) and not any(k in every.name and between(k) for k in (a, b)):
                out.append(f"“{said}” contradicts itself: {called(thing)} can't be both {called(a)} and {called(b)}.")
    for n, row in enumerate(rows):
        for before in rows[:n]:
            both = f"“{' '.join(map(called, before))}” and “{' '.join(map(called, row))}” can't both be true"
            if row != before and [k for k in row if k != no] == [k for k in before if k != no] and abs(row.count(no) - before.count(no)) == 1:
                out.append(f"{both}.")
            elif len(row) > 1 and row[:-1] == before[:-1] and opposed(row[-1], before[-1], True) and not (row[-2] in every.name and between(row[-2])):
                out.append(f"{both}: nothing can be {called(before[-1])} and {called(row[-1])} at once.")
    return out


def main(args):
    if not args:
        print(__doc__)
        return 0
    if args[0] == "read":
        import dictionary
        found = read(Opposites(dictionary.Dictionary()), list(spelled(" ".join(args[1:]))))
        print("\n".join(found) or "Nothing in it contradicts itself, as far as this can tell.")
        return 1 if found else 0
    import translate
    it = translate.Translator()
    found = find(it, it.text(" ".join(args)))
    print("\n".join(text for text, _ in found) or "Nothing in it contradicts itself, as far as this can tell.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
