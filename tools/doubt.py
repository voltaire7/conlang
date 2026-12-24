#!/usr/bin/env python3
"""Says when translate.py could be wrong without having noticed.

  doubt.py learn    write rewordings.txt again, from translate-tests.txt

Each check below looks at one sentence and what became of it, and gives its
reasons for doubt. None of them knows that something is wrong. How the grammar
reads a sentence, and how sure it is of that, turned out to say nothing about
mistakes, so it isn't used.
"""
import re
import sys
from collections import Counter

import english
from grids import HERE

CLOSE = 0.75  # when someone else is this near to being meant, "it" could be them
SMALL = set("""the a an i you he she it we they me him her us them my your his its our their this that these those is are was were am be been being do does did have has had will would can could should must may might
    shall and or but so if when while because until before after to of in on at for from by with about as than not no never very too just only also there here who what where why how which one some any all every each both
    more most less much many few lot lots into onto over under up down out off then now even still really quite last next please cannot probably perhaps maybe somewhere anywhere anything ever back""".split())  # words that say how the others belong together
ONES = r"\b(?:the|this|that|next|last|new|other) (?:\w+ )?ones?\b(?! of)"
BARE = r"(?<!at )(?<!by )(?<!past )(?<!to )(?<!until )(?<!before )(?<!after )\b(?:two|three|four|five|six|seven|eight|nine|ten)(?=[.,!?])"
FITS = {"he": ("man", "someone", "name", ""), "she": ("woman", "someone", "name", ""), "it": ("thing", "")}


def pairs(path):
    return [[part.strip() for part in line.split(" = ")] for line in (HERE / "english" / path).read_text().splitlines() if " = " in line and not line.startswith("#")]


def tokens(said):
    return set(re.findall(r"[a-z][a-z-]*", said)) - {"x", "y"}


class Doubt:
    def __init__(self, latis, reader, senses):
        self.latis, self.english, self.senses = latis, reader, senses
        self.two = {word: meanings.split(" | ") for word, meanings in pairs("doubts.txt")}
        self.usual = {word: set(said.split()) for word, said in pairs("rewordings.txt")} if (HERE / "english/rewordings.txt").exists() else {}

    def reasons(self, text, said, prons, again):
        """Why a sentence could be wrong. prons: who it, he, she and they were, and who else they could be."""
        out = tokens(said)
        return [*self.lost(text, out, again), *self.meanings(text, out), *self.mixed(prons), *self.named(text, out), *self.shape(text, out)]

    # ---- The checks ----

    def lost(self, text, out, again):
        """Words that nothing in the Latis comes from, though they normally leave a trace."""
        for word in dict.fromkeys(self.missing(text, out)):
            usual = self.usual.get(self.plain(word))
            if word not in again and self.plain(word) not in again and (usual is None or usual - {"?"} and not usual & out):
                yield f"nothing says “{word}”"

    def meanings(self, text, out):
        """Words with two meanings, where no rule chose one."""
        for word in dict.fromkeys(b for w in re.findall(r"[a-z]+", text.lower()) for b in self.bases(w)):
            if word in self.two and {word, english.SAME.get(word)} & out:
                yield f"“{word}” was taken as: {self.two[word][0]}. It can also mean: {self.two[word][1]}"

    def mixed(self, prons):
        """It, he, she or they, when someone else could be meant just as well."""
        for pron, chosen, other in prons:
            yield f"“{pron}” was taken as {chosen}, but it could be {other}" if chosen else f"“{pron}” was taken as someone or something new, but it could be {other}"

    def named(self, text, out):
        """A first word that could be a name: they all have a capital there."""
        found = re.match(r"([A-Z][a-z]+)('s)? (?:is|was|isn't|wasn't|[a-z]+(?:s|ed|ght|me|nt))\b", text)
        if found and found[1] in english.NAMELIKE - {"Summer", "Autumn", "Dawn", "Sky", "River"} and found[1] not in self.english.names and found[1].lower() in out:
            yield f"“{found[1]}” was taken as the word, but it could be someone's name"

    def shape(self, text, out):
        """Ways to say things that often go wrong."""
        if re.search(r"n't\b|\b(?:not|never|no|nobody|nothing|without)\b", text) and not out & {"not", "without", "nothing", "deficit", "reject"} and not (re.search(r"\buntil\b", text) and "predecessor" in out):  # not until noon: after noon
            yield "nothing says “not”"
        if found := re.search(ONES, text, re.I) or re.search(BARE, text, re.I):
            yield f"it had to guess what “{found[0]}” is about"
        if re.search(r"\bhow to\b", text):
            yield "“how to” often comes out as something else"
        if found := re.search(r"\b(?:for|of|about|by) (?!morning|evening|nothing|something|anything|everything|during|spring|string|king|wedding|building|ceiling)\w+ing\b", text, re.I):
            yield f"it had to guess who does it in “{found[0]}”"

    # ---- Words ----

    def bases(self, word):
        return list(dict.fromkeys([word, *(b for b, _ in self.english.forms(word))]))

    def plain(self, word):
        return next((b for b, form in self.english.forms(word) if form != "base" and (b in self.english.known or self.english.is_verb(b))), word)

    def missing(self, text, out):
        same = self.latis.same
        out = {some for w in out for part in (w, *w.split("-")) for some in (part, same.get(part, part))}
        for k, word in enumerate(re.findall(r"[A-Za-z]+(?:'[a-z]+)?", text)):
            word = re.sub(r"'s$", "", word)
            if "'" in word or len(word) < 3 or word.lower() in SMALL or k and word[0].isupper() or word in self.english.names or word in self.senses[0]:
                continue
            word = word.lower()
            could = {some for b in self.bases(word) for some in (b, english.SAME.get(b, b), *(table.get(b) for table in self.senses[1:]))}
            could |= {same.get(some, some) for some in could if some}
            if not could & out and not any(b in self.english.numbers for b in self.bases(word)):
                yield word

    def rewordings(self, tests):
        """What the rules say instead of a word, seen in sentences that are right: married, spouse. "?" when it differs."""
        often, seen = Counter(), {}
        for text, said in tests:
            out = tokens(said)
            often.update(out)
            for word in {self.plain(w) for w in self.missing(text, out)}:
                seen.setdefault(word, []).append(out)
        for word, some in sorted(seen.items()):
            left, usual = some, []
            while left and len(some) > 2:
                count = Counter(t for out in left for t in out)
                best = max(sorted(count), key=lambda t: count[t] - 3 * len(left) * often[t] / len(tests))
                if count[best] < 2 or count[best] / len(left) < 3 * often[best] / len(tests):
                    break
                usual.append(best)
                left = [out for out in left if best not in out]
            yield f"{word} = {'?' if left else ' '.join(usual)}"


def called(t, n):
    """The apple, the wolves, Tom."""
    if n not in t.nouns:
        return next(name for name, k in t.people.items() if k == n)
    word = t.nouns[n][0].split("-")[0]
    many = next((some for some, one in english.PLURAL.items() if one == word), word[:-1] + "ies" if re.search("[^aeiou]y$", word) else word + "es" if re.search("(s|x|ch|sh)$", word) else word + "s")
    return f"the {many if n in t.plural and word not in english.MANY | english.SAMES else word}"


def rivals(t, np, chosen, weight, last, taken, places=()):
    """Who a pronoun was taken to be, and who else it could be: whoever weighs about as much. t is the translator."""
    names = {n: name for name, n in t.people.items() if isinstance(name, str) and name[0].isupper()}
    known = chosen in t.nouns or chosen in names
    if not known and chosen in last or chosen in t.members:  # said before as she, or two people together
        return None
    folk = ("man", "woman", "someone", "name")
    for n in sorted(last, key=lambda n: -weight.get(n, 0)):
        if n == chosen or n in taken or n not in t.nouns and n not in names or n in t.nouns and t.nouns[n] == t.nouns.get(chosen):
            continue
        things = known and np.pron == "they" and t.kinds.get(chosen) not in folk and t.kinds.get(n) in folk  # they: the floors, or the people?
        if not things and ((n not in t.plural) if np.pron == "they" else (n in t.plural or t.kinds.get(n, "") not in FITS[np.pron])):
            continue
        if known and t.kinds.get(chosen) in folk[:3] and not t.kinds.get(n):  # she: the woman, and not the cat
            continue
        less = 1 if np.pron == "it" and t.nouns.get(n, ("",))[0] in places else 0  # "it" is seldom a place
        if not known or weight.get(chosen, 0) - weight.get(n, 0) + less < (2 * CLOSE if things else CLOSE):
            return called(t, chosen) if known else None, called(t, n)
    return None


def learned():
    from translate import TESTS, Translator
    it = Translator()
    tests = [line.split("#")[0].strip().partition(" = ")[::2] for line in TESTS.read_text().splitlines() if " = " in line.split("#")[0]]
    return "# What translate.py says instead of a word, for doubt.py. Made by tools/doubt.py learn: don't change it by hand.\n# A word with \"?\" is said in too many ways to tell.\n\n" + "\n".join(it.doubt.rewordings(tests)) + "\n"


if __name__ == "__main__":
    if sys.argv[1:] != ["learn"]:
        sys.exit(__doc__.strip())
    (HERE / "english/rewordings.txt").write_text(learned())
    print("wrote rewordings.txt")
