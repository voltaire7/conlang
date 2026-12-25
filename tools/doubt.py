"""Says when translate.py could be wrong without having noticed.

Each check looks at one sentence and what became of it, and gives its reasons for doubt.
None of them knows that something is wrong.
"""
import re

import english
from vocabulary import HERE

CLOSE = 0.75  # when someone else is this near to being meant, "it" could be them
ONES = r"\b(?:the|this|that|next|last|new|other) (?:\w+ )?ones?\b(?! of)"
BARE = r"(?<!at )(?<!by )(?<!past )(?<!to )(?<!until )(?<!before )(?<!after )\b(?:two|three|four|five|six|seven|eight|nine|ten)(?=[.,!?])"
FITS = {"he": ("man", "someone", "name", ""), "she": ("woman", "someone", "name", ""), "it": ("thing", "")}
TWO = {word: meanings.split(" | ") for word, _, meanings in (line.partition(" = ") for line in (HERE / "english/doubts.txt").read_text().splitlines() if " = " in line and not line.startswith("#"))}


def reasons(text, signs, prons, reader):
    """Why a sentence could be wrong. signs: what was written. prons: who it, he, she and they were, and who else they could be."""
    out = {sign for row in signs for sign in row}
    for word in dict.fromkeys(b for w in re.findall(r"[a-z]+", text.lower()) for b in [w, *(b for b, _ in reader.english.forms(w))]):
        if word in TWO and {word, english.SAME.get(word)} & out:
            yield f"“{word}” was taken as: {TWO[word][0]}. It can also mean: {TWO[word][1]}"
    for pron, chosen, other in dict.fromkeys(prons):
        yield f"“{pron}” was taken as {chosen}, but it could be {other}" if chosen else f"“{pron}” was taken as someone or something new, but it could be {other}"
    found = re.match(r"([A-Z][a-z]+)('s)? (?:is|was|isn't|wasn't|[a-z]+(?:s|ed|ght|me|nt))\b", text)
    if found and found[1] in english.NAMELIKE - {"Summer", "Autumn", "Dawn", "Sky", "River"} and found[1] not in reader.english.names and found[1].lower() in out:
        yield f"“{found[1]}” was taken as the word, but it could be someone's name"
    if re.search(r"n't\b|\b(?:not|never|no|nobody|nothing|without)\b", text) and not out & {"not", "never", "none", "without", "without>", "false", "nothing"} and "until" not in text:
        yield "nothing says “not”"
    if found := re.search(ONES, text, re.I) or re.search(BARE, text, re.I):
        yield f"it had to guess what “{found[0]}” is about"
    if re.search(r"\bhow to\b", text):
        yield "“how to” often comes out as something else"
    if found := re.search(r"\b(?:for|of|about|by) (?!morning|evening|nothing|something|anything|everything|during|spring|string|king|wedding|building|ceiling)\w+ing\b", text, re.I):
        yield f"it had to guess who does it in “{found[0]}”"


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
