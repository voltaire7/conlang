#!/usr/bin/env python3
"""Finds what a text says against itself, for translate.py and the website.

  contradictions.py "The cat is alive. The cat is dead."

grids.py knows from the atoms alone what can't be true together. But it takes every
sentence for a moment later than the one before, and then the cat has simply died in
between. This says which sentences are about the same moment: those in the present, as
long as nothing happens in them. It also looks for a word and its opposite in
contradictions.txt, for something that is and isn't so, and for what breaks a rule
like "all dogs are animals".
"""
import re
import sys
from collections import defaultdict

import grids

HERE = grids.HERE
# words that say it's another moment
LATER = re.compile(r"\b(then|now|later|soon|again|finally|suddenly|once|after|afterwards|before|when|while|until|since|during|already|sometimes|often|usually|occasionally|rarely|always|never|yesterday|today|tonight|tomorrow|(?:in|at|on|this|last|next|every) (?:the )?(?:mornings?|evenings?|afternoons?|nights?|noon|midnight|day|week|month|year|summer|winter|spring|autumn|mondays?|tuesdays?|wednesdays?|thursdays?|fridays?|saturdays?|sundays?|weekends?|work|home|school|\d+)|becomes?|gets?|turns?|will|used to|anymore|any more|no longer|longer|if|would|could|might|may)\b", re.I)
# after these, something can be different
EVENTS = set("close-it open-it die kill make break give take put go come leave buy sell lose find eat drink move begin stop stop-it finish-it wake wake-up fall change build burn clean- wash fill empty-it write send bring win paint cut arrive return enter grow".split())


class Table:
    def __init__(self, latis):
        self.latis, self.groups, self.means, self.dead = latis, [], {}, set()
        for line in (HERE / "contradictions.txt").read_text().splitlines():
            if not (line := line.split("#")[0].strip()):
                continue
            kind, words = line.split(": ")
            words = [self.name(w) for w in words.split(", ")]
            if unknown := [w for w in words if w not in latis.words and w not in latis.made]:
                raise grids.Problem(f"contradictions.txt: {', '.join(unknown)} isn't a word")
            if kind == "dead":
                self.dead |= set(words)
            elif kind == "means":
                self.means |= {w: words[-1] for w in words[:-1]}
            else:
                self.groups.append((kind, words))
        self.always = {w for kind, words in self.groups if kind == "always" for w in words}
        self.seen = {}

    def name(self, word):
        return self.latis.same.get(word, word)

    def kinds(self, word):
        """What a word is by its definition, and by the definition of that: a king is male."""
        if word not in self.seen:
            self.seen[word] = {word}
            some = [self.means[word]] if word in self.means else []
            for part in grids.split(self.latis.made.get(word, ""), " "):
                if found := re.fullmatch(r"([a-z'-]+)(?:\(x\))?|equal\(interior x, ([a-z'-]+)\)", part):
                    some.append(self.name(found[1] or found[2]))
            for other in some:
                if other != word:
                    self.seen[word] |= self.kinds(other)
        return self.seen[word]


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


def find(it, lines):
    """Everything that is wrong, as (what to say about it, [(sentence, word)])."""
    if not hasattr(it.latis, "opposites"):
        it.latis.opposites = Table(it.latis)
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
                wrong(places)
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
                if not so or not so2 or len(whom) > 1:
                    continue
                mine, other = (table.kinds(w) & table.always | {w} for w in (name, name2))
                for kind, group in table.groups:
                    a, b = mine & set(group), other & set(group)
                    if a and b and a != b and not a & b and (kind == "always" or when == when2 and (kind == "now" or s != s2 and not re.search(r"\b(also|too|and)\b", lines[s][0]))):
                        wrong([(s2, place2), (s, place)], f"nothing can be “{min(b)}” and “{min(a)}” at once")
                if when == when2 and {name, name2} & {"dead"} and {name, name2} & table.dead:
                    wrong([(s2, place2), (s, place)], f"nothing can be “dead” and “{({name, name2} - {'dead'}).pop()}” at once")
        for first, then, s, place in rules:  # every bird can fly, and this one can't
            first, (no, then) = re.sub(r"\([xy](?:, _)?\)$", "", first), (then.startswith("not("), re.sub(r"^not\((.*)\)$", r"\1", then))
            then = re.sub(r"^([a-z'-]+)\([xy](?:, _)?\)$", r"\1", then)
            those = [c for c in some if c[3] and len(whom) == 1 and first in table.kinds(c[1])]
            for _, name, _, so, s2, place2 in some:
                if those and name == then and so == no and s2 != s:
                    wrong([(s, place), (those[0][4], those[0][5]), (s2, place2)])
    return [(text, places) for text, places, _ in out]


def main(args):
    if not args:
        print(__doc__)
        return 0
    import translate
    it = translate.Translator()
    found = find(it, it.text(" ".join(args)))
    print("\n".join(text for text, _ in found) or "Nothing in it contradicts itself, as far as this can tell.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
