#!/usr/bin/env python3
"""Finds verbs that don't go with who they're about, for translate.py and the website.

  agreement.py "I am red. You am blue."

english.py says who does what. When it isn't sure who that is, or whether they are one
or many, this says nothing.
"""
import re
import sys

from english import Clause, Node

ME, ONE, MANY = "I", "one", "many"
BE = {"am": (ME,), "is": (ONE,), "are": (MANY,), "was": (ME, ONE), "were": (MANY,)}
SPECIAL = {"have": "has", "do": "does", "go": "goes"}
# "the police are", "the team is": either way is English, or the word is the same for one and for many
EITHER = set("upstairs downstairs police team family group crowd staff crew government band army class audience public majority minority rest number couple pair fish sheep deer species series means people cattle data media news lot half most none all any some more what which who one-of number-of politics mathematics physics economics other others same glasses trousers scissors jeans pants clothes stairs thanks goods nothing thing".split())

AMOUNTS = set("second minute hour day week month year mile kilometre metre meter kilometer dollar euro pound penny cent percent degree gram kilogram litre liter ton foot inch time point".split())


def who_is(np):
    """I, one or many. None when it isn't sure."""
    if np is None or np.gap or np.deed or np.asks:
        return None
    if np.items:
        return MANY if np.conj == "and" and all(who_is(item) for item in np.items) else None
    if np.pron:
        if np.words:
            return None
        return ME if np.pron == "i" else MANY if np.pron in ("you", "we", "they") else ONE if np.pron in ("he", "she", "it", "this", "someone", "everyone", "nobody") else None
    if np.name:
        return None if np.name.endswith("s") or np.many else ONE
    if not np.words or np.det == "no" or np.det in ("all", "some", "most", "half", "any", "such") and not np.many:
        return None
    if isinstance(np.number, (int, float)) and np.words[-1][0] in AMOUNTS or np.number not in (None, 1, "many", "few") and not np.many:  # ten years is a long time
        return None
    if np.words[-1][0] in EITHER or np.det == "the" and not np.many and len(np.words) == 1 and np.words[-1][0] in ("poor", "rich", "dead", "sick", "old", "young", "wise", "blind", "deaf"):
        return None
    return MANY if np.many else ONE


def clauses(some):
    """Every clause in a tree, also those inside of someone: the man who sleeps."""
    if isinstance(some, (list, tuple)):
        for one in some:
            yield from clauses(one)
    elif isinstance(some, Node):
        if isinstance(some, Clause):
            yield some, some.subj
        for name, one in some.__dict__.items():
            for c, who in clauses(one):  # in "the man who sleeps", the man sleeps
                yield c, some if name == "rels" and who is not None and who.gap else who


def right(verb, base, who):
    """The form of a verb that goes with I, one or many."""
    if verb in BE:
        return next(form for form, some in BE.items() if who in some and (form in ("was", "were")) == (verb in ("was", "were")))
    base = {"has": "have", "have": "have", "does": "do", "do": "do"}.get(verb, base)
    if who != ONE:
        return base
    return SPECIAL.get(base) or (base[:-1] + "ies" if re.search("[^aeiou]y$", base) else base + "es" if re.search("(s|x|z|ch|sh|o)$", base) else base + "s")


def find(trees, text):
    """[(what is wrong, what it should be)] for the trees that english.py made of a sentence."""
    if re.search(r"\b(none|neither|either|any|each|one|some|most|all|half|rest|number|lot|lots|plenty) of\b|\blet('s)?\b|\bnothing\b|\bit (take|took)|\bit'll take", text, re.I):  # neither of them is, neither of them are
        return []
    said, out = re.findall(r"[a-z]+(?:'[a-z]+)?", text.lower().replace("’", "'")), []
    for c, whom in clauses(trees):
        verb, who = c.fin, who_is(whom)
        if not verb or not who or verb in ("had", "did") or c.there and whom.items or c.tense == "before" or verb == "have" and c.modal and "have to" not in text:
            continue
        if who == ONE and whom.words and any(w.endswith("s") and w[:-1].startswith(one[:4]) and w != one for w in said for one, _ in whom.words):  # neighbours is the plural of neighbor
            continue
        if re.search(rf"\b(will|would|can|could|must|may|might|shall|should|to|not|n't|'ll|'d) {verb}\b", text):
            continue
        fits = who in BE[verb] if verb in BE else (who == ONE) == (c.agree == "s")
        if fits or verb == "were" and re.search(r"\b(if|wish|as though|rather|though|suppose|imagine)\b", text, re.I):  # if I were you
            continue
        short = next((w for w in said if w in (verb, f"{verb}n't")), None)
        if whom.pron == "this" and not {"this", "that"} & set(said) or re.fullmatch("quit|proofread|wed|broadcast|forecast|rid|sublet|fit", verb):
            continue
        if not short or whom.pron in ("i", "you", "he", "she", "it", "we", "they") and whom.pron not in said:  # it isn't what was written
            continue
        should = right(verb, c.base or c.verb, who)
        if short != verb:
            should = {"am": "am not"}.get(should, f"{should}n't")
        found, name = (short, should), whom.pron or whom.name or ""
        if near := name and re.search(rf"\b({re.escape(name)}) ({re.escape(short)})\b|\b({re.escape(short)}) ({re.escape(name)})\b", text.replace("’", "'"), re.I):  # with who it's about, if they stand next to each other
            one, two = (near[1], None) if near[1] else (None, near[4])
            found = (near[0], f"{one} {should}") if one else (near[0], f"{should.capitalize() if near[3][0].isupper() else should} {two}")
        if found not in out:
            out.append(found)
    return out


def main(args):
    if not args:
        print(__doc__)
        return 0
    import translate
    it = translate.Translator()
    it.text(" ".join(args))
    print("\n".join(f"{english}\n  “{wrong}” should be “{should}”" for english, wrong, should in it.mistakes) or "Every verb goes with who it's about, as far as this can tell.")
    return 1 if it.mistakes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
