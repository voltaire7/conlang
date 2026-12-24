"""Contractions in English, for translate.py: dont, I're and ain't.

One that is spelt wrong is corrected, and that is reported. One that can't be read
at all is an error, and its sentence is left out: better no Latis than wrong Latis.
Those that are only informal, like "ain't", are written out, and nothing is said.
"""
import re

swap = re.sub

HELPERS = "do does did is are was were has have had could should would might must need ought dare".split()
NOT = {f"{verb}n't" for verb in HELPERS} | {"can't", "won't", "shan't", "ain't", "mightn't", "daren't"}
MISSING = {short.replace("'", ""): short for short in NOT} | {
    "im": "I'm", "ive": "I've", "youre": "you're", "youve": "you've", "youll": "you'll", "youd": "you'd", "theyre": "they're", "theyve": "they've", "theyll": "they'll", "theyd": "they'd",
    "weve": "we've", "itll": "it'll", "thatll": "that'll", "hes": "he's", "shes": "she's", "thats": "that's", "whats": "what's", "wheres": "where's", "theres": "there's", "heres": "here's",
    "hows": "how's", "whos": "who's", "yall": "y'all", "oclock": "o'clock"}
MOVED = {short.replace("n't", "'nt"): short for short in NOT} | {short.replace("n't", "nt'"): short for short in NOT} | {"yall'": "y'all", "ya'll": "y'all", "i'am": "I'm"}
AFTER = {  # what can follow who
    **dict.fromkeys(["i"], ("m", "ve", "ll", "d")),
    **dict.fromkeys(["he", "she", "it"], ("s", "ll", "d")),
    **dict.fromkeys(["you", "we", "they"], ("re", "ve", "ll", "d"))}
BE = {"i": "I'm", "he": "he's", "she": "she's", "it": "it's", "you": "you're", "we": "we're", "they": "they're"}
SINGLE = {"don't": "doesn't", "haven't": "hasn't", "aren't": "isn't", "weren't": "wasn't"}
OTHERS = {other: single for single, other in SINGLE.items()}
INFORMAL = [  # real ones that the grammar doesn't have
    (r"\b(I) ain't(?= (?:got|been|done|seen|gone)\b)", "have not"), (r"\b(you|we|they) ain't(?= (?:got|been|done|seen|gone)\b)", "have not"), (r"\b(he|she|it) ain't(?= (?:got|been|done|seen|gone)\b)", "has not"),
    (r"\b(I) (?:ain't|amn't)\b", "am not"), (r"\b(you|we|they|these|those|[a-z]+[^s\W]s) ain't\b", "are not"), (r"([a-z]+) ain't\b", "is not")]
WRITTEN = {"y'all": "you", "'tis": "it is", "'twas": "it was", "'cause": "because", "'em": "them", "c'mon": "come on", "ma'am": "madam", "how're": "how are", "what're": "what are", "who're": "who are", "where're": "where are", "why're": "why are",
           "there're": "there are", "that'd": "that would", "there'd": "there would", "it'd": "it would", "who'd": "who would", "dunno": "do not know", "mightn't": "might not", "daren't": "do not dare to"}
WORD = r"[A-Za-z]+(?:'[A-Za-z]+)+"


def like(old, new):
    """With a capital if the old one had it, or if there it has to be one: dont, Dont."""
    return new[0].upper() + new[1:] if old.lstrip("'")[:1].isupper() else new


def corrected(text, english):
    """The text as it should be, and what was wrong with it."""
    text = text.replace("’", "'").replace("‘", "'")
    errors, seen = [], set()
    noun = lambda word: any(english.is_noun(base) for base, _ in english.forms(word))

    def wrong(old, new, where):
        new = like(old, new)
        if (old.lower(), new.lower()) not in seen:
            seen.add((old.lower(), new.lower()))
            errors.append(f"“{old}” should be “{new}”.")
        return where.replace(old, new)

    for table, pattern in ((MOVED, r"(?<![\w'])[A-Za-z]+'(?:[A-Za-z]+)?(?![\w'])"), (MISSING, r"(?<![\w'])[A-Za-z]+(?![\w'])")):
        text = swap(pattern, lambda m: wrong(m[0], table[m[0].lower()], m[0]) if m[0].lower() in table else m[0], text)
    # I're, he'm, they's
    text = swap(rf"(?<![\w'])({'|'.join(AFTER)})'(m|re|s)(?![\w'])", lambda m: m[0] if m[2].lower() in AFTER[m[1].lower()] else wrong(m[0], BE[m[1].lower()], m[0]), text, flags=re.I)
    # he don't, they isn't: only where it surely is who does it
    start = r"(?:^|(?<=[.!?,;\"] )|(?<=[.!?]  )|(?<=\band )|(?<=\bbut )|(?<=\bthat )|(?<=\bbecause ))"
    text = swap(rf"{start}((?:he|she|it) )({'|'.join(SINGLE)})\b", lambda m: m[1] + wrong(m[2], SINGLE[m[2].lower()], m[2]), text, flags=re.I)
    text = swap(rf"{start}((?:you|we|they) )({'|'.join(OTHERS)})\b", lambda m: m[1] + wrong(m[2], OTHERS[m[2].lower()], m[2]), text, flags=re.I)
    text = swap(rf"{start}(I )(doesn't|hasn't)\b", lambda m: m[1] + wrong(m[2], OTHERS[m[2]], m[2]), text)
    # Its cold, your welcome, lets go; and the other way around: in it's nest
    said = lambda word: english.is_adjective(word.lower()) or word.lower() == "welcome"
    text = swap(r"(?<![^.!?\"] )\b(its|your)((?: (?:not|very|so|too|really))? ([a-z]+))(?=[.!?])", lambda m: wrong(m[1], {"its": "it's", "your": "you're"}[m[1].lower()], m[1]) + m[2] if said(m[3]) else m[0], text, flags=re.I)
    text = swap(r"\b(its|your)(?= (?:a|an|the|not|been|going to)\b)", lambda m: wrong(m[1], {"its": "it's", "your": "you're"}[m[1].lower()], m[1]), text, flags=re.I)
    text = swap(r"(?:^|(?<=[.!?\"] ))(lets)(?= ([a-z]+))", lambda m: wrong(m[1], "let's", m[1]) if english.is_verb(m[2]) or m[2] == "not" else m[0], text, flags=re.I)
    for before in (r"in|on|of|at|to|by", "with|from|into|near"):
        text = swap(rf"(?<=\b(?:{before}) )(it's)(?= ([a-z]+)\b)", lambda m: wrong(m[1], "its", m[1]) if noun(m[2]) else m[0], text)

    # informal, but right
    for pattern, full in INFORMAL:
        text = swap(pattern, lambda m: f"{m[1]} {full}", text, flags=re.I)
    text = swap(r"(?<!\w)'?[A-Za-z]+(?:'[A-Za-z]+)?(?![\w'])", lambda m: like(m[0], WRITTEN[m[0].lower()]) if m[0].lower() in WRITTEN else m[0], text)
    text = swap(r"\b((?:the|my|your|his|her|our|their|this|that) [a-z]+)'s (?=(?:in|on|at|under|behind|near|here|there|not|a|an|the|very|so|too)\b)", r"\1 is ", text, flags=re.I)
    text = swap(r"\b([A-Za-z]+)'d(?:'ve| 've)\b", r"\1 would have", text)
    text = swap(r"\b([A-Za-z]+)'ll've\b", r"\1 will have", text)
    text = swap(r"\b([A-Za-z]+)n't've\b", r"\1n't have", text)
    text = swap(r"\b([a-z]{2,}in)'(?= |[.,!?]|$)", lambda m: m[1] + "g" if any(form == "ing" for _, form in english.forms(m[1] + "g")) else m[0], text)

    # whatever is left has to be one that can be read
    def readable(word):
        low = word.lower()
        first, _, end = low.partition("'")
        if low in NOT or low in ("let's", "o'clock") or re.fullmatch(r"(?:O|D|L)'[A-Z][a-z]+(?:'s)?", word):
            return True
        if end == "s":
            return True
        if first in AFTER:
            return end in AFTER[first]
        if end in ("ll", "d", "re", "ve"):
            return word[0].isupper() or first in ("who", "that", "there", "what", "this", "how", "where") or first in HELPERS + ["could", "should", "would", "might", "must"] and end == "ve" or noun(first) and end != "d"
        return False

    out = []
    for part in re.split(r"(?<=[.!?])(?=\s)", text):
        bad = [word for word in re.findall(rf"(?<![\w']){WORD}(?![\w'])", part) if not readable(word)]
        for word in dict.fromkeys(bad):
            errors.append(f"“{word}” isn't a contraction in English, so its sentence is left out.")
        if not bad:
            out.append(part)
    return "".join(out).strip(), errors
