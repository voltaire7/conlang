#!/usr/bin/env python3
"""Translates simple English into Latis.

  translate.py "She heard the dog."   words, atoms and what they say
  translate.py text.txt               the same for a file
  translate.py draw text.txt          draw it (translation.svg)
  translate.py test                   try the sentences in translate-tests.txt

It works by rules, so it never makes anything up: what it doesn't know, it leaves
out and says so. The rules, and why they are like this, are in grammar.md.
"""
import copy
import re
import sys
from pathlib import Path

import grids
from dictionary import Dictionary
from grids import HERE, Problem

TESTS = HERE / "translate-tests.txt"

DETS = set("a an the this that these those some any another".split())
OWNERS = {"my": "i", "your": "you", "his": "he", "her": "she", "its": "it", "our": "we", "their": "they"}
PRONOUNS = {"i": "i", "me": "i", "myself": "i", "you": "you", "yourself": "you", "he": "he", "him": "he", "himself": "he",
            "she": "she", "her": "she", "herself": "she", "it": "it", "itself": "it", "we": "we", "us": "we", "they": "they", "them": "they",
            "someone": "someone", "somebody": "someone", "something": "thing", "everyone": "everyone", "everybody": "everyone",
            "everything": "everything", "nobody": "nobody", "nothing": "nobody", "who": "who", "what": "who"}
SELF = set("myself yourself himself herself itself themselves ourselves".split())
BE = set("be am is are was were been being".split())
MODALS = {"can": "potential", "could": "potential", "may": "potential", "might": "potential", "must": "must", "should": "must",
          "will": "successor", "shall": "successor", "would": "potential"}
HAVE, DO = set("have has had having".split()), set("do does did".split())
NOT = {"not", "never", "n't"}
MORE = {"very": "excess", "really": "excess", "extremely": "excess", "so": "excess", "often": "excess", "always": "excess", "a-lot": "excess",
        "hardly": "deficit", "barely": "deficit", "seldom": "deficit", "rarely": "deficit", "slightly": "deficit"}
PLACE = {"in": "", "at": "", "on": "", "inside": "", "by": "", "near": "", "beside": "", "under": "", "over": "", "behind": "", "around": "",
         "through": "", "across": "", "along": "", "above": "", "below": "", "between": "", "among": "", "against": "", "with": "", "of": "",
         "to": "successor ", "into": "successor ", "onto": "successor ", "toward": "successor ", "towards": "successor ",
         "from": "predecessor ", "off": "predecessor ", "out-of": "predecessor "}
OTHERS = {"about", "for", "without", "like", "during", "after", "before", "since", "until", "than", "as"}
JOINS = {"because": "because", "although": "although", "though": "although", "if": "if", "since": "because", "when": "when", "while": "when",
         "after": "after", "before": "before", "until": "before"}
HOLD = {"think": "have", "believe": "have", "know": "true", "hope": "want", "wish": "want", "want": "want", "try": "goal", "decide": "goal",
        "fear": "fear", "imagine": "may", "dream": "may", "expect": "will", "remember": "was", "forget": "forget", "feel": "have",
        "say": "declare", "tell": "declare", "promise": "declare", "claim": "declare", "see": "true", "hear": "true", "learn": "true",
        "like": "good", "love": "good", "hate": "bad"}
GIVE = set("give send bring show sell lend pay teach offer tell ask hand-over".split())
TAKE = set("take steal buy borrow receive get absorb".split())
IRREGULAR = {past: verb for verb, pasts in {
    "go": "went gone", "find": "found", "fall": "fell fallen", "lie": "lay lain", "make": "made", "give": "gave given", "come": "came",
    "see": "saw seen", "hear": "heard", "know": "knew known", "say": "said", "tell": "told", "think": "thought", "feel": "felt",
    "leave": "left", "take": "took taken", "eat": "ate eaten", "drink": "drank drunk", "run": "ran", "sit": "sat", "stand": "stood",
    "sleep": "slept", "write": "wrote written", "read": "read", "speak": "spoke spoken", "sing": "sang sung", "swim": "swam swum",
    "fly": "flew flown", "break": "broke broken", "buy": "bought", "sell": "sold", "bring": "brought", "catch": "caught", "teach": "taught",
    "fight": "fought", "win": "won", "lose": "lost", "keep": "kept", "hold": "held", "meet": "met", "pay": "paid", "send": "sent",
    "build": "built", "grow": "grew grown", "throw": "threw thrown", "draw": "drew drawn", "forget": "forgot forgotten", "begin": "began begun",
    "die": "died dying", "become": "became", "hide": "hid hidden", "steal": "stole stolen", "wake": "woke woken", "wear": "wore worn",
    "ride": "rode ridden", "drive": "drove driven", "shine": "shone", "blow": "blew blown", "feed": "fed", "sweep": "swept", "weep": "wept", "bend": "bent", "seek": "sought", "slide": "slid",
    "spin": "spun", "stick": "stuck", "strike": "struck", "tear-up": "tore torn", "weave": "wove woven", "ring": "rang rung", "flee": "fled", "creep": "crept",
    "dream": "dreamt", "forgive": "forgave forgiven", "forbid": "forbade forbidden", "shake": "shook shaken", "breed": "bred", "kneel": "knelt", "sink": "sank sunk", "burn": "burnt", "choose": "chose chosen",
    "bite": "bit bitten", "hit": "hit", "cut": "cut", "put": "put", "get": "got gotten", "lead": "led", "bear": "bore", "born": "born",
    "freeze": "froze frozen", "dig": "dug", "shoot": "shot", "hang": "hung", "swear": "swore sworn", "lend": "lent", "spend": "spent",
    "understand": "understood", "rise": "rose risen", "stay": "stayed", "do": "done", "tie": "tied tying", "obey": "obeyed"}.items() for past in pasts.split()}
PLURAL = {"men": "man", "women": "woman", "children": "child", "people": "people", "feet": "foot", "teeth": "tooth", "mice": "mouse", "geese": "goose",
          "wolves": "wolf", "knives": "knife", "wives": "wife", "sheep": "sheep", "fish": "fish", "deer": "deer",
          "news": "news", "clothes": "clothes", "glasses": "glasses", "physics": "physics", "mathematics": "mathematics", "politics": "politics"}
COMPARE = {"better": "good", "best": "good", "worse": "bad", "worst": "bad", "more": "many", "most": "many", "less": "few", "least": "few",
           "farther": "far", "further": "far", "elder": "old"}
COUNTS = {w: n for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
ALWAYS_VERBS = set("change stay go leave find hear know learn forget remember expect imagine want love sleep feel lie flow die live say have give take make "
                   "keep lose like hate see think believe exist begin end hold get absorb emit use come fall rise climb drop sink approach depart "
                   "disappear appear hope trust need seem fear repeat escape remain cure reside dwell rain snow storm thunder "
                   "belong betray blink bounce cancel carve cheat communicate consider contribute convince cooperate dare decorate demand depend destroy dissolve "
                   "distribute disturb drift drip emerge enable encourage endure enjoy erase establish evacuate expand explore export faint fetch flirt forgive "
                   "freeze melt boil burn explode grow repeat become adapt adjust adopt advise announce annoy appeal approve assign avoid behave bleed "
                   "blush boast collapse complicate confess confirm confront consume cope crave criticize debate deserve differ digest discourage dismiss "
                   "distort donate download upload edit elaborate engage enrol erupt escalate estimate exaggerate expire extinguish fulfil hibernate inherit "
                   "migrate multiply persuade predict recommend reproduce seduce suggest translate vanish vomit invade conquer invest advertise vote "
                   "arrest punish sacrifice bless curse meditate recognize realize suppose worry respect doubt regret".split())
KIN = set("child baby mother father parent son daughter sibling brother sister twin grandparent grandfather grandmother grandchild uncle aunt cousin nephew niece "
          "ancestor descendant spouse husband wife bride groom friend lover enemy rival companion leader follower part piece half opposite".split())
WEATHER = {"rain", "snow", "storm", "thunder", "hail"}
FOLK = {"child", "dog", "cat", "person", "someone", "chimp"}
SAME = {"live": "alive", "die": "death", "remain": "stay", "need": "want", "seem": "appearance", "appear": "emerge", "die-out": "extinct", "warm-up": "heat",
        "woods": "forest", "lie-on": "lie-down", "bear-child": "birth", "lay": "lie-down", "heal": "cure"}


class Np:
    """Someone or something in the text."""

    def __init__(self, words=(), kind="", number=None, tail=(), name="", owner=None, sure=False, no=False):
        self.words, self.kind, self.number, self.tail, self.name, self.owner = list(words), kind, number, list(tail), name, owner
        self.sure, self.no, self.every, self.both = sure, no, False, None


class Translator:
    def __init__(self):
        self.latis = Dictionary()
        self.known = {**{n: n for n in [*self.latis.words, *self.latis.made]}, **self.latis.same}
        self.verbs = ALWAYS_VERBS | {n for n in self.known if self.latis.topic.get(self.latis.same.get(n, n)) == "04-doing"}
        self.verbs |= {n for n, main in self.latis.same.items() if main in ("say", "take", "give", "make", "keep", "absorb", "think")}
        self.start()

    def start(self):
        self.people, self.seats, self.unknown, self.loose = {}, {"x": None, "y": None}, [], []
        self.count, self.kinds, self.last, self.story, self.told, self.asking = 0, {}, [], False, {}, False
        self.every, self.extra, self.pair = None, [], None
        self.holder, self.subject, self.busy, self.taken, self.named = None, None, set(), set(), set()

    # ---- Words ----

    def lemma(self, word):
        """The dictionary form of a word, and what its ending said."""
        if word in SAME and SAME[word] in self.known:
            return SAME[word], ""
        for table, mark in ((IRREGULAR, "past"), (PLURAL, "many"), (COMPARE, "more")):
            if word in table and table[word] in self.known | SAME:
                return SAME.get(table[word], table[word]), "" if table is PLURAL and table[word] == word else mark
        if word in self.known:
            return word, ""
        for end, mark, puts in (("'s", "own", [""]), ("ies", "many", ["y"]), ("es", "many", ["", "e"]), ("s", "many", [""]), ("ied", "past", ["y"]),
                                ("ed", "past", ["", "e"]), ("ing", "now", ["", "e"]), ("iest", "more", ["y"]), ("est", "more", ["", "e"]),
                                ("ier", "more", ["y"]), ("er", "more", ["", "e"]), ("ily", "", ["y"]), ("ly", "", ["", "e", "le"]), ("iness", "", ["y"]), ("ness", "", [""])):
            if word.endswith(end) and len(word) > len(end) + 1:
                stem = word[: -len(end)]
                if end == "es" and not stem.endswith(("s", "x", "z", "ch", "sh", "o")):
                    puts = ["e"]  # bees aren't many "be"
                for base in [stem + put for put in puts] + ([stem[:-1]] if len(stem) > 2 and stem[-1] == stem[-2] else []):
                    if base in self.known or base in SAME:
                        return SAME.get(base, base), mark
        for near in (f"{word}-it", f"{word}-down", f"{word}-at"):
            if near in self.known:
                return near, ""
        return None, ""

    def done(self, word):
        """The verb in opened or closed, which are also words for how something is."""
        if word in self.known and word.endswith("ed"):
            for base in (word[:-2], word[:-1]):
                if base in self.verbs or f"{base}-it" in self.known:
                    return base if base in self.verbs else f"{base}-it"
        return None

    def is_verb(self, word):
        if self.done(word):
            return True
        base, mark = self.lemma(word)
        return base is not None and (base in self.verbs or mark in ("past", "now") or base in ("alive", "death", "stay") and word not in ("alive", "death")
                                     or f"{base}-it" in self.known or word in IRREGULAR)

    def is_thing(self, word):
        return self.lemma(word)[0] is not None or word in COUNTS or word.isdigit()

    # ---- Reading English ----

    def tokens(self, sentence):
        text = re.sub(r"\b(can)not\b", r"\1 not", sentence.replace("’", "'"))
        text = re.sub(r"\bcan't\b", "can not", re.sub(r"\bwon't\b", "will not", text, flags=re.I), flags=re.I)
        text = re.sub(r"(\w)n't\b", r"\1 not", text)
        for short, full in (("'re", " are"), ("'ll", " will"), ("'ve", " have"), ("'m", " am"), ("'d", " would")):
            text = text.replace(short, full)
        text = re.sub(r"\b(he|she|it|that|there|who|what|where)'s\b", r"\1 is", text, flags=re.I)
        text = re.sub(r"\bout of\b", "out-of", re.sub(r"\ba lot\b(?! of)", "a-lot", re.sub(r"\ba lot of\b|\blots of\b", "many", text)))
        text = re.sub(r"\bno one\b", "nobody", text, flags=re.I)
        found = re.findall(r"[A-Za-z][A-Za-z'-]*|\d+|,", text)
        out = []
        while found:  # words of the dictionary that English writes as two
            for size in (3, 2):
                joined = "-".join(found[:size]).lower()
                if len(found) >= size and "," not in found[:size] and joined in self.known:
                    out.append(joined)
                    found = found[size:]
                    break
            else:
                out.append(found.pop(0))
        for i, word in enumerate(out):
            low = word.lower()
            is_name = word[0].isupper() and low != "i" and (i > 0 or not (self.lemma(low)[0] or self.closed(low))) or word.removesuffix("'s") in self.people
            out[i] = word if is_name else low
        return out

    @staticmethod
    def closed(w):
        return w in DETS or w in OWNERS or w in PRONOUNS or w in BE or w in MODALS or w in HAVE or w in DO or w in NOT or w in MORE or w in PLACE or w in OTHERS \
            or w in JOINS or w in ("and", "or", "but", "then", "there", "no", "every", "each", "all", "to", ",", "where", "which", "whose", "how", "why", "let", "both", "too", "also", "just", "only", "ago")

    def np(self, t, i, giving=False):
        """Reads who or what a sentence is about, from word i on."""
        if i >= len(t):
            return None, i
        w = t[i]
        if w in PRONOUNS and not (w == "her" and i + 1 < len(t) and self.is_thing(t[i + 1]) and not self.closed(t[i + 1])):
            return self.tail(Np(kind=PRONOUNS[w], name="self" if w in SELF else ""), t, i + 1)
        if w[0].isupper() and not w.endswith("'s"):
            return self.tail(Np(kind="name", name=w), t, i + 1)
        out, start = Np(), i
        if w in OWNERS:
            out.owner, out.sure, i = Np(kind=OWNERS[w]), True, i + 1
        elif w in ("every", "each", "all"):
            out.every, out.number, i = True, None, i + 1 + (i + 1 < len(t) and t[i + 1] == "the")
        elif w == "no":
            out.no, i = True, i + 1
        elif w in DETS:
            out.sure, i = w in ("the", "this", "that", "these", "those"), i + 1
        elif w[0].isupper():
            out.owner, i = Np(kind="name", name=w[:-2]), i + 1
        degree = ""
        while i < len(t) and t[i] != ",":
            w = t[i]
            if w in ("and",) and i + 1 < len(t) and out.words and i > start and self.is_thing(t[i + 1]) and not self.closed(t[i + 1]) and i + 2 < len(t) \
                    and self.is_thing(t[i + 2]) and not self.closed(t[i + 2]) and not self.is_verb(t[i + 2]):
                i += 1
                continue
            if w in MORE:
                degree, i = MORE[w], i + 1
                continue
            if w in COUNTS or w.isdigit():
                out.number, i = COUNTS.get(w) or int(w) if w != "zero" else 0, i + 1
                continue
            if self.closed(w) and w != "like" or w[0].isupper():
                break
            if w.endswith("'s") and out.words == [] or w.endswith("'s") and self.lemma(w[:-2])[0]:
                out = Np(owner=Np(words=[*out.words, self.lemma(w[:-2])[0] or ""], sure=out.sure), sure=True)
                i += 1
                continue
            base, mark = self.lemma(w)
            if out.words and self.is_verb(w) and not (i + 1 < len(t) and self.is_thing(t[i + 1]) and not self.closed(t[i + 1]) and mark == "now"):
                break  # the verb
            if base is None:
                if not re.fullmatch(r"[a-z'-]+", w):
                    break
                self.unknown.append(w)
                i += 1
                continue
            out.words.append(f"{degree}({base})" if degree else base)
            if mark == "many" and out.number is None and not out.every and "many" not in out.words and "few" not in out.words:
                out.number = "many"
            degree, i = "", i + 1
            if giving and self.folk(base):
                break
        if not out.words and out.owner is None and out.number is None:
            return None, start
        return self.tail(out, t, i)

    def tail(self, out, t, i):
        """What comes after: "and the cat", "of the king", "that slept"."""
        if i + 1 < len(t) and t[i] == "and":
            other, j = self.np(t, i + 1)
            if other and (j >= len(t) or not (t[j] in BE or t[j] in MODALS or t[j] in HAVE or t[j] in DO or self.is_verb(t[j])) or i and not self.has_verb(t[:i])):
                out.both, i = other, j
        if i + 1 < len(t) and t[i] == "of":
            other, j = self.np(t, i + 1)
            if other:
                out.owner, i = other, j
        if i + 1 < len(t) and t[i] in ("that", "who", "which") and (out.words or out.name) and (t[i + 1] in BE or t[i + 1] in HAVE or t[i + 1] in MODALS or t[i + 1] in DO or self.is_verb(t[i + 1])):
            end = i + 2
            while end < len(t) and t[end] != "," and not (end > i + 2 and (t[end] in BE or t[end] in MODALS or self.is_verb(t[end]) and t[end - 1] not in MODALS | {"to": 0} and t[end - 1] not in DETS and t[end - 1] not in NOT | HAVE | DO | BE)):
                end += 1
            out.tail, i = t[i + 1:end], end
        elif i + 2 < len(t) and t[i] in ("that", "who", "which", "whom") and (out.words or out.name):  # the house that he built
            who, j = self.np(t, i + 1)
            if who and j < len(t) and self.is_verb(t[j]) and (j + 1 == len(t) or self.closed(t[j + 1]) or self.is_verb(t[j + 1])):
                mark = self.done(t[j]) or self.lemma(t[j])[1] == "past"
                out.tail, i = ["was" if mark else "is", "DONE", t[j], "by", *t[i + 1:j]], j + 1
        return out, i

    def has_verb(self, t):
        return any(w in BE or w in MODALS or w in HAVE or w in DO or self.is_verb(w) for w in t)

    # ---- Who is who ----

    def number_for(self, np):
        """The number of someone: the same one for the same person."""
        if np.kind == "you":
            return 0
        if np.kind == "name":
            if np.name not in self.people:
                self.people[np.name] = self.new()
            return self.people[np.name]
        if np.kind in ("he", "she", "it", "they", "we", "i"):
            if np.kind in ("i", "we"):
                return self.people.setdefault(np.kind, None) or self.people.__setitem__(np.kind, self.new()) or self.people[np.kind]
            wants = {"he": "man", "she": "woman"}.get(np.kind)
            order = [n for n in reversed(self.last)]
            if self.holder is not None and self.kinds.get(self.holder) in (wants, "", "name", "someone", None if np.kind != "it" else "thing"):
                if wants:
                    self.kinds[self.holder] = wants  # "he said that he": most likely the same one
                return self.holder
            for sure in (True, False):
                for n in order:
                    kind = self.kinds.get(n)
                    if n in self.taken or n == 0 or np.kind in ("he", "she") and kind == "thing" or np.kind == "it" and kind in ("man", "woman", "name", "someone"):
                        continue
                    if wants and kind in ("man", "woman") and kind != wants:
                        continue
                    if not sure or kind == wants or np.kind == "it" and kind == "thing":
                        if wants and kind in ("name", "someone", "", None):
                            self.kinds[n] = wants
                        return n
            n = self.new()
            if wants:
                self.kinds[n] = wants
            return n
        if np.kind == "someone" or np.kind in ("thing", "who"):
            return self.new()
        head = self.head(np)
        owner = np.owner and self.number_for(np.owner) if np.owner else None
        key = (head, owner)
        if np.sure:
            for name, n in self.people.items():
                if isinstance(name, tuple) and name[0] == head and not (n in self.taken and set(np.words) - self.told.get(n, set())) and (owner is None or name[1] in (None, owner)):
                    return n
        n = self.people[key] = self.new()
        self.kinds[n] = "man" if head in ("man", "boy", "father", "son", "brother", "king", "husband") else "woman" if head in ("woman", "girl", "mother", "daughter", "sister", "queen", "wife") else \
            "woman" if "female(" in self.latis.made.get(head, "") else "man" if re.search(r"\bmale\(", self.latis.made.get(head, "")) else \
            "someone" if self.latis.topic.get(self.known.get(head)) == "06-people" and self.folk(head) else "" if self.folk(head) else "thing"
        return n

    @staticmethod
    def head(np):
        return re.sub(r"^\w+\((.+)\)$", r"\1", np.words[-1]) if np.words else "thing"

    def new(self):
        self.count += 1
        return self.count

    def seat(self, np, keep=()):
        """Which pointer someone has in this sentence. They keep the one they had, so whoever does something need not be x."""
        n = self.number_for(np)
        self.taken.add(n)
        self.last = [m for m in self.last if m != n] + [n]
        for p, who in self.seats.items():
            if who == n:
                self.busy.add(p)
                return p, []
        free = [p for p in "xy" if p not in self.busy and p not in keep]
        if not free:
            return None, []
        # the one that was spoken of longest ago makes room
        free.sort(key=lambda p: (self.seats[p] is not None, self.last.index(self.seats[p]) if self.seats[p] in self.last else -1))
        p = free[0]
        self.seats[p] = n
        self.busy.add(p)
        return p, ["you" if n == 0 and p == "x" else f"equal({p}, {n})"]

    def describe(self, np, at):
        """Says what someone or something is, wherever that is."""
        if np.both:  # only the one who does it can be two so far
            self.loose.append("and " + (" ".join(np.both.words) or np.both.name or np.both.kind))
        n = self.seats.get(at)
        said = self.told.setdefault(n, set()) if n is not None else set()
        out = [self.put(w, at) for w in np.words if w not in said]
        said.update(np.words)
        if np.kind == "i" and "I" in said:
            return []
        if np.kind == "i":
            said.add("I")
            out.append(self.put("I", at))
        if np.kind == "we":
            out.append(self.put("I", at) + f" many({at})")
        if np.kind == "someone":
            out.append(self.put("someone", at))
        if np.kind == "who":
            out.append(self.put("unknown", at, at))
        if np.kind == "everything":
            out.append(self.put("everything", at))
        if np.kind == "name" and at and np.name not in self.named:
            self.named.add(np.name)
            if self.kinds.setdefault(self.people.get(np.name), "name"):
                pass
        if np.number is not None:
            out.append(self.put("many", at) if np.number == "many" else f"equal(interior {at}, {np.number})" if np.number != 1 else "")
        return [w for w in out if w]

    def put(self, word, x="x", y=None):
        """A word about someone: hear(y, x). Only what differs from x and y is written."""
        if match := re.fullmatch(r"(excess|deficit)\((.+)\)", word):
            return f"{match[1]}({self.put(match[2], x, y)})"
        if y is None:
            y = "_"  # nobody said who
        name = self.latis.find(word)
        row = self.latis.words[name]
        has_x, has_y = "x" in row, "y" in row
        if has_x and has_y:
            return word if (x, y) == ("x", "y") else f"{word}({x}, {y})"
        if has_y:
            return word if y == "y" else f"{word}(x, {f'exterior {x}' if y == '_' else y})"
        return word if x == "x" else f"{word}({x})"

    # ---- Clauses ----

    def clause(self, t, subject=None, mood=""):
        """One claim, as (who the pointers are, what else is said, the claim itself)."""
        outer, self.every, self.mood = self.every, None, mood
        try:
            return self.claim(t, subject, mood)
        finally:
            self.every = outer

    def claim(self, t, subject, mood):
        first, said, i = [], [], 0
        negative, tense, degree = False, "", ""
        lead = []
        while i < len(t) and (t[i] in ("then", "so", ",", "and", "but", "also", "just", "only", "too") or t[i] in MORE and i == 0):
            i += 1
        question = i < len(t) and (t[i] in BE or t[i] in DO or t[i] in MODALS) and subject is None and t[i + 1:i + 2] != ["not"] and self.asking
        if question:  # Is he old? Did she find him?
            helper, i = t[i], i + 1
            who, j = self.np(t, i)
            if who is None:
                return first, said, []
            rest = t[j:]
            t = [*t[i:j], *(["did"] if helper == "did" else [] if helper in DO else [helper]), *rest]
            i = 0
        while i < len(t) and (t[i] in PLACE or t[i] in ("during", "after", "before")) and subject is None:  # In the morning, ...
            np, j = self.np(t, i + 1)
            if np is None:
                break
            lead.append((t[i], np))
            i = j + (j < len(t) and t[j] == ",")
        there = i + 1 < len(t) and t[i] == "there" and t[i + 1] in BE
        order = False
        if there:
            tense = "past" if t[i + 1] in ("was", "were") else ""
            i += 2
            if i < len(t) and t[i] in NOT:
                negative, i = True, i + 1
            who, i = self.np(t, i)
            if who is None:
                return first, said, []
            if who.no:
                negative, who.no = True, False
            place, new = self.seat(who)
            first += new
            claim = self.describe(who, place) + [self.put("exist", place)]
            return self.finish(first, said, claim, t, i, place, None, negative, tense, "", "", lead, question or self.asking)
        if subject is not None:
            sx = subject
            if mood != "tail":
                self.subject = self.seats[sx]
        else:
            if "," in t[i:i + 4] and i < len(t) and (t[i] in DETS or t[i] in COUNTS):  # One night, ...
                np, j = self.np(t, i)
                if np and np.words and j < len(t) and t[j] == "," and self.is_time(np):
                    np.number = None
                    lead.append(("at", np))
                    i = j + 1
            elif t[i:i + 1] == ["one"] and i + 2 < len(t) and self.is_time(Np([self.lemma(t[i + 1])[0] or ""])) and self.new_clause(t[i + 2:]):
                lead.append(("at", Np([self.lemma(t[i + 1])[0]])))
                i += 2
            time = i < len(t) and self.lemma(t[i])[0]
            if time and self.latis.topic.get(self.latis.same.get(time, time)) == "08-time-number" and i + 1 < len(t) and (t[i + 1] == "," or self.closed(t[i + 1])) and t[i + 1] not in BE:
                lead.append(("at", Np([time])))
                i += 1 + (t[i + 1] == ",")
            if i < len(t) and self.is_verb(t[i]) and not (i + 1 < len(t) and (t[i + 1] in BE or t[i + 1] in MODALS or self.is_verb(t[i + 1]))) and self.lemma(t[i])[1] == "" or t[i:i + 2] == ["do", "not"]:
                who, order = Np(kind="you"), True  # Come here!
                if t[i:i + 2] == ["do", "not"]:
                    negative, i = True, i + 2
            else:
                who, i = self.np(t, i)
            if who is None:
                return first, said, []
            sky = [self.lemma(w)[0] for w in t[i:]]
            if who.kind == "it" and (weather := next((w for w in sky if w in WEATHER), None)):  # it rains
                who, i = Np([weather]), len(t)
                p = "x"
                claim = [self.put(weather, "exterior x")]
                return self.finish(first, said, claim, t, i, p, None, "not" in t, "past" if any(self.lemma(w)[1] == "past" or w == "was" for w in t) else "", "successor" if "will" in t else "potential" if "may" in t or "might" in t else "", "", lead, question)
            if who.kind == "nobody":
                who = Np(kind="thing" if t[i - 1] == "nothing" else "someone")
                who.every, negative = True, True
            if who.kind == "everyone":
                who.every, who.kind = True, "someone"
            if who.no:
                negative = True
            self.subject = self.pair = None
            sx, new = self.seat(who)
            if sx is None:
                self.loose.append(" ".join(who.words) or who.name or who.kind)
                return first, said, []
            first += new
            pair, who.both = who.both, None
            if mood != "inner":
                self.subject = self.seats.get(sx)
            if who.owner:
                said += self.owned(who, sx, first)
            else:
                (lead_said := self.describe(who, sx))
                said += lead_said
            if who.every:
                self.every, said = (sx, said or [self.put("exist", sx)], negative), []
                negative = False
            if pair:
                other, new = self.seat(pair)
                if other:
                    first += new
                    said += self.describe(pair, other) + ["connections"]
                    self.pair = other
                else:
                    self.loose.append(" ".join(pair.words) or pair.name)
            if who.tail:
                _, more, claim = self.clause(who.tail, sx, "tail")
                said += more + claim
                self.mood = mood
        modal, be, done = "", False, False
        while i < len(t):
            w = t[i]
            if w in MODALS:
                modal = MODALS[w]
            elif w == "DONE":
                done = True
            elif w in NOT:
                negative = True
            elif w in MORE and not (i + 1 < len(t) and t[i + 1] in DETS) and w != "a-lot":
                degree = MORE[w]
            elif w in BE:
                be, tense = True, "past" if w in ("was", "were") else tense
            elif w in DO and i + 1 < len(t) and (t[i + 1] in NOT or self.is_verb(t[i + 1])):
                tense = "past" if w == "did" else tense
            elif w in HAVE and i + 1 < len(t) and (self.lemma(t[i + 1])[1] == "past" or t[i + 1] in BE or t[i + 1] in NOT):
                tense = "before" if w == "had" else "past"
            elif w in ("going",) and i + 2 < len(t) and t[i + 1] == "to" and self.is_verb(t[i + 2]):
                modal, i, be = "successor", i + 1, False
            elif w == "to" or w in ("also", "just", "only", "still", "too", "then", "now", "already"):
                pass
            else:
                break
            i += 1
        claim, sy, theme = [], None, None
        verb, mark = self.lemma(t[i]) if i < len(t) else (None, "")
        if i < len(t) and not be and self.done(t[i]):
            verb, mark = self.done(t[i]), "past"
        if i < len(t) and t[i] in HAVE:
            verb, mark = "have", "past" if t[i] == "had" else ""
        if be and not done and i < len(t) and t[i] in self.known and t[i] not in self.verbs and mark == "past":
            verb, mark = t[i], ""  # is gone, is broken
            a_verb = False
        else:
            a_verb = verb and (verb == "have" and t[i] in HAVE or self.is_verb(t[i])) and not (be and not done and mark not in ("now", "past"))
        if a_verb and verb in ("become", "turn-into") and i + 1 < len(t):
            i, claim, sy = self.what_it_is(t, i + 1, sx, first, degree)
            claim, a_verb = [f"successor({' '.join(claim)})"] if claim else [self.put("change", sx)], False
        elif be and not a_verb or i < len(t) and be and self.closed(t[i]) and t[i] not in HAVE:
            i, claim, sy = self.what_it_is(t, i, sx, first, degree)
            degree = ""
        elif a_verb:
            i += 1
            if verb == "lie" and i < len(t) and t[i] in PLACE:
                verb = "lie-down"
            if mark == "past" and not be and not tense:
                tense = "past"
            passive = be and mark == "past" or done
            verb = f"{verb}-it" if verb not in self.verbs and verb != "have" and f"{verb}-it" in self.known else verb
            if verb in HOLD and i < len(t) and self.holds(t, i, verb):
                return self.wrapped(verb, t, i, sx, first, said, negative, tense, modal, degree, lead, question)
            while i < len(t) and (t[i] in MORE or t[i] == "a-lot"):
                degree, i = MORE[t[i]], i + 1
            if passive and i < len(t) and t[i] == "by":
                np, i = self.np(t, i + 1)
                if np:
                    sy, new = self.seat(np)
                    first += new
                    if sy:
                        said += self.describe(np, sy)
                    claim = [self.put(verb, sy or "y", sx)]
            elif passive and verb == "make" and i + 1 < len(t) and t[i] in ("of", "from", "out-of"):  # made of
                np, i = self.np(t, i + 1)
                claim = self.describe(np, f"interior {sx}") if np else []
            elif passive:
                claim = [self.put(verb, f"exterior {sx}", sx)]
            else:
                np, j = self.np(t, i, verb in GIVE) if i < len(t) and t[i] not in PLACE | dict.fromkeys(OTHERS) else (None, i)
                adjective = np and not np.sure and np.owner is None and np.number is None and np.kind == "" and i < len(t) and t[i] not in DETS and j - i == 1 and t[j:j + 1] != ["than"] and verb not in ("eat", "drink", "have")
                if np and verb in ("go", "come", "return", "travel", "walk", "run", "drive", "fly", "swim") and np.words and np.kind == "" and self.thing(np) and self.latis.topic.get(self.known.get(self.head(np), "")) not in ("01-base", "10-abstract"):
                    claim, i = [self.put(verb, sx), *self.describe(np, f"successor exterior {sx}")], j
                elif np and t[j:j + 1] == ["than"]:
                    claim = [self.put(verb, sx)]
                elif np and adjective and self.latis.topic.get(self.known.get(np.words[-1], "")) in (None, "01-base", "10-abstract", "05-mind", "12-more", "08-time-number"):
                    claim, i = [self.put(verb, sx), *self.describe(np, sx)], j  # come home, feel happy, run fast
                elif np:
                    second, k = self.np(t, j) if j < len(t) and verb in GIVE else (None, j)
                    to = None
                    if verb in GIVE and second is None and j < len(t) and t[j] == "to":
                        to, k = self.np(t, j + 1)
                    elif verb in TAKE and j < len(t) and t[j] == "from":
                        to, k = self.np(t, j + 1)
                    if second or to:
                        np, theme, i = (np, second, k) if second else (to, np, k)
                    else:
                        i = j
                        if verb in GIVE | TAKE and not np.name and np.kind == "" and self.thing(np):
                            theme, np = np, None
                    if np and np.kind == "nobody":
                        negative, np.kind = not negative, "someone"
                    if np and np.no:
                        negative = True
                    if np and np.name == "self":
                        sy = sx
                    elif np:
                        sy, new = self.seat(np)
                        if sy is None and self.holder is not None:  # he believes that god made the world
                            claim = [self.put(verb, sx), *self.describe(np, f"exterior {sx}")]
                            return self.finish(first, said, claim, t, i, sx, None, negative, tense, modal, degree, lead, question)
                        if sy is None:
                            self.extra.append([*first, *said])
                            first, said = [], []
                            self.busy = {sx}
                            sy, new = self.seat(np)
                        first += new
                        if sy is None:
                            self.loose.append(" ".join(np.words) or np.name)
                        else:
                            said += self.owned(np, sy, first) if np.owner else self.describe(np, sy)
                            if np.tail:
                                _, more, tail = self.clause(np.tail, sy, "tail")
                                said += more + tail
                                self.mood = mood
                    claim = [self.put(verb, sx, sy)]
                    if sy and sy != sx and "y" not in self.latis.words[self.latis.find(verb)]:
                        claim.append(self.put("without" if verb == "forget" else "have", sx, sy))  # she knows him: he is in her mind
                    if theme:  # what is given is what will be in the other
                        holder = (sy or ("y" if sx == "x" else "x")) if verb in GIVE else sx
                        claim += self.describe(theme, f"interior {holder}")
                else:
                    claim = [self.put(verb, sx)]
        elif i < len(t) and not self.closed(t[i]):
            if verb:
                claim, i = [self.put(verb, sx)], i + 1
            else:
                self.unknown.append(t[i])
                i += 1
        if order:
            modal = modal or "successor"
        if not claim and be and i >= len(t):
            claim = [self.put("exist", sx)]
        return self.finish(first, said, claim, t, i, sx, sy, negative, tense, modal, degree, lead, question)

    def folk(self, word):
        """Whether a word is for someone who does things: people and animals."""
        word = self.known.get(word, word)
        made = self.latis.made.get(word, "")
        return word in FOLK or bool(re.search(r"\b(someone|person|man|woman|child|animal|bird|insect|mammal|fish|reptile|hierarchy|father|mother|sibling|spouse)\b|interior interior x \d", made)) \
            and self.latis.topic.get(word) in ("06-people", "03-life") and not re.search(r"\b(food|tool|place|plant|part|tree|fruit|seed|flower|grass|root|leaf|berry|liquid|cloth|solid|gas|sign)\b", made)

    def thing(self, np):
        return not self.folk(self.head(np))

    def is_time(self, np):
        word = self.known.get(self.head(np), "")
        return self.latis.topic.get(word) == "08-time-number" or word in ("day", "yesterday", "season", "spring", "summer", "winter", "autumn")

    def holds(self, t, i, verb):
        """Whether what comes next is a claim, as in "thinks that he left" and "wants to go"."""
        if t[i] in ("that", "to") and i + 1 < len(t):
            return t[i] == "that" or self.is_verb(t[i + 1]) or t[i + 1] in BE or t[i + 1] in HAVE
        if t[i] in DETS or t[i] in OWNERS or t[i] in PRONOUNS or t[i][0].isupper():
            _, j = self.np(t, i)
            return j < len(t) and (t[j] in BE or t[j] in MODALS or t[j] in HAVE or t[j] in DO or t[j] == "to" or self.is_verb(t[j]) and t[j] not in PLACE)
        return False

    def wrapped(self, verb, t, i, sx, first, said, negative, tense, modal, degree, lead, question):
        inner = t[i + 1:] if t[i] in ("that", "to") else t[i:]
        if t[i] == "to":
            new, more, claim = self.clause(inner, sx)
        else:
            if self.has_verb(inner) and "to" in inner and HOLD[verb] == "goal":
                pass
            self.holder = self.seats.get(sx)
            new, more, claim = self.clause(inner, None, "inner")
            self.holder = None
        first += new
        body = " ".join(more + claim) or "exist"
        way = HOLD[verb]
        out = {"have": f"have({sx}, {body})", "true": f"have({sx}, {body}) true(x, {body})" if False else f"have({sx}, {body})", "goal": f"goal({sx}, {body})", "want": f"want({sx}, {body})",
               "fear": f"have({sx}, potential({body})) have({sx}, bad(y, {sx}))" if False else f"have({sx}, potential({body}))", "may": f"have({sx}, potential({body}))", "will": f"have({sx}, successor({body}))",
               "was": f"have({sx}, predecessor({body}))", "forget": f"not(have({sx}, {body}))", "declare": f"declare({sx}, {body})",
               "good": f"goal({sx}, {body})", "bad": f"have({sx}, not({body}))"}[way]
        claim = [out]
        if way == "true":
            said += more + [w for w in self.last_claim]  # what one knows or sees is so
        if verb == "fear":
            claim.append(self.put("fear", sx))
        return self.finish(first, said, claim, t, len(t), sx, None, negative, tense, modal, degree, lead, question)

    def owned(self, np, at, first):
        """Her friend, the king's horse."""
        if np.both:  # only the one who does it can be two so far
            self.loose.append("and " + (" ".join(np.both.words) or np.both.name or np.both.kind))
        mine, subject = self.seats[at], self.subject
        if np.owner.kind in ("he", "she", "it", "they") and subject is not None and subject != mine and self.kinds.get(subject) != {"he": "woman", "she": "man"}.get(np.owner.kind, "-"):
            owner, new = next((p for p, n in self.seats.items() if n == subject), None), []  # its own
        else:
            owner, new = self.seat(np.owner)
        words = [self.put(w, at, owner) if self.related(w) and owner else self.put(w, at) for w in np.words if w not in self.told.setdefault(mine, set())]
        self.told[mine].update(np.words)
        if owner is None or owner == at:  # no pointer left: it's what is around it
            return words + self.describe(np.owner, f"exterior {at}")
        first += new
        out = self.describe(np.owner, owner)
        if not self.related(self.head(np)):
            out.append(self.put("have", owner, at))
        return words + out

    def related(self, word):
        """Whether a word is about two: a friend of someone, a part of something."""
        word = self.known.get(word, word)
        return word in KIN or self.latis.made.get(word, "").startswith("part ")

    def what_it_is(self, t, i, sx, first, degree):
        """After "is": old, a dog, near the sea, older than him."""
        claim, sy = [], None
        while i < len(t):
            w = t[i]
            if w in ("a", "an", "the", "this", "that", "and", ",", "too", "also", "still", "just", "so") and w not in MORE:
                if w in ("and", ",") and i + 1 < len(t) and (self.closed(t[i + 1]) and t[i + 1] not in DETS and t[i + 1] not in MORE or self.has_verb(t[i + 1:]) and not self.has_verb(t[i + 1:i + 2]) and any(x in BE or x in MODALS for x in t[i + 1:])):
                    break
                i += 1
                continue
            if w in MORE:
                degree, i = MORE[w], i + 1
                continue
            if w in OWNERS or w[0].isupper() or w in PRONOUNS:
                np, i = self.np(t, i)
                if np.owner:
                    owner, new = self.seat(np.owner)
                    first += new
                    claim += [self.put(word, sx, owner) if self.related(word) else self.put(word, sx) for word in np.words]
                    self.told.setdefault(self.seats.get(sx), set()).update(np.words)
                    claim += self.describe(np.owner, owner)
                    if not self.related(self.head(np)):
                        claim.append(self.put("have", owner, sx))
                    sy = owner
                elif np.kind == "who":
                    claim.append(self.put("unknown", sx, sx))
                else:
                    sy, new = self.seat(np)
                    first += new
                    claim.append(self.put("same", sx, sy))
                continue
            base, mark = (w, "") if w in self.known and not self.closed(w) else self.lemma(w)
            if self.closed(w) and w not in COUNTS or base is None and w not in COUNTS:
                if not self.closed(w):
                    self.unknown.append(w)
                    i += 1
                    continue
                break
            if mark == "more" and i + 1 < len(t) and t[i + 1] == "than" or w in ("more", "less") and i + 2 < len(t) and t[i + 2] == "than":
                if w in ("more", "less"):
                    i, base = i + 1, self.lemma(t[i + 1])[0] or "many"
                np, i = self.np(t, i + 2)
                if np:
                    sy, new = self.seat(np)
                    first += new
                    if sy:  # "this one is much of it, that one little": many languages compare like that
                        much, little = ("deficit", "excess") if w == "less" else ("excess", "deficit")
                        claim += [f"{much}({self.put(base, sx)})", f"{little}({self.put(base, sy)})", *(self.owned(np, sy, first) if np.owner else self.describe(np, sy))]
                continue
            if t[i + 1:i + 2] == ["of"]:
                np, i = self.np(t, i + 2)
                if np:
                    sy, new = self.seat(np)
                    first += new
                    if sy:
                        claim += [self.put(base, sx, sy), *self.describe(np, sy)]
                continue
            word = self.put(base, sx, self.pair if base in KIN else None)
            claim.append(f"{degree}({word})" if degree else f"excess({word})" if mark == "more" else word)
            degree, i = "", i + 1
        return i, claim, sy

    def finish(self, first, said, claim, t, i, sx, sy, negative, tense, modal, degree, lead, question):
        """Everything after the verb, and then how sure, when and whether."""
        around, comma = [], False
        for way, np in lead:
            around += self.where(way, np, sx, sy, first)
        while i < len(t):
            w = t[i]
            if (w in PLACE or w in OTHERS) and i + 1 < len(t):
                np, j = self.np(t, i + 1)
                if np:
                    around += self.where(w, np, sx, sy, first)
                    i = j
                    continue
            if w == "to" and i + 1 < len(t) and self.is_verb(t[i + 1]):
                new, more, inner = self.clause(t[i + 1:], sx)
                first += new
                around.append(f"goal({sx}, {' '.join(more + inner)})")
                break
            if w in MORE:
                degree, i = MORE[w], i + 1
                continue
            base, mark = self.lemma(w)
            if mark == "more" and t[i + 1:i + 2] == ["than"]:
                np, j = self.np(t, i + 2)
                p, new = self.seat(np) if np else (None, [])
                if p:
                    first += new
                    around += [f"excess({self.put(base, sx)})", f"deficit({self.put(base, p)})", *self.describe(np, p)]
                    i = j
                    continue
            comma = comma or w == ","
            if base and not self.closed(w):
                around.append(self.put(base, sy if comma and sy else sx))
            elif not self.closed(w):
                self.unknown.append(w)
            i += 1
        if claim:
            text = " ".join(claim)
            if self.mood == "tail" and tense == "past":
                tense = "before"
            if degree:
                text = f"{degree}({text})"
            if around and (negative or self.every):  # "not in the forest" is about the forest too
                text, around = " ".join([text, *around]), []
            if modal == "must":
                text, negative = f"goal({sx}, {f'not({text})' if negative else text})", False
            elif modal == "potential":
                text = f"potential({text})"
            if negative:
                text = f"not({text})"
            if modal == "successor":
                text = f"successor({text})"
            elif tense == "before" or tense == "past" and self.story is False:
                text = f"predecessor({text})"
            if self.every and self.every[0] == sx:
                text = f"if({' '.join(self.every[1])}, {f'not({text})' if self.every[2] else text})"
            if question and not any(w.startswith("unknown") for w in said):
                text = f"or({text}, not({text}))"  # a question is all of its answers
            claim = [text]
        self.last_claim = claim
        return first, said, claim + around

    def where(self, way, np, sx, sy, first):
        """Around, into, from: a place is what's around someone, and an atom says when."""
        topic = self.latis.topic.get(self.known.get(self.head(np), "")) if np.words else ""
        if way == "with" and not (np.words and self.thing(np)) or np.words and way in PLACE and way != "of" and self.folk(self.head(np)) or way in ("near", "beside", "behind", "against", "like", "around", "to", "from", "toward", "towards", "of", "for", "at", "over", "above", "under", "below", "by", "on", "after", "before") and (not np.words):
            if np.kind or np.name or np.words:
                p, new = self.seat(np)
                if p and p != sx:
                    first += new
                    word = {"with": "connections", "like": "same", "to": "approach", "toward": "approach", "towards": "approach", "from": "depart", "for": "good", "above": "above", "over": "above",
                            "under": "below", "below": "below", "behind": "back", "into": "enter", "after": "after-that", "before": "before-that"}.get(way, "near")
                    return [self.put(word, sx, p), *self.describe(np, p)]
            self.loose.append(np.name or " ".join(np.words) or np.kind)
            return []
        if self.is_time(np):
            return self.describe(np, sx)
        if way == "without":
            return [f"without({sx}, {w})" for w in self.describe(np, sx)]
        if way == "for":
            return [f"goal({sx}, {' '.join(self.describe(np, 'y' if sx == 'x' else 'x'))})"]
        if way == "about":
            return self.describe(np, f"interior {sy or sx}")
        if way in ("under", "below", "above", "over", "behind"):
            word = {"under": "below", "below": "below", "behind": "back"}.get(way, "above")
            return [self.put(word, sx, f"exterior {sx}"), *self.describe(np, f"exterior {sx}")]
        at = f"{PLACE.get(way, '')}exterior {sx}"
        return self.describe(np, at) + (self.describe(np.owner, f"exterior {at}") if np.owner else [])

    # ---- Sentences ----

    def sentence(self, text):
        """English to a list of sentences, each a list of words."""
        sums = re.fullmatch(r"(\w+) (?:plus|and) (\w+) (?:is|are|equals|makes) (\w+)\.?", text.strip().lower())
        if sums and all(w in COUNTS or w.isdigit() for w in sums.groups()):
            a, b, c = (COUNTS[w] if w in COUNTS else int(w) for w in sums.groups())
            return [[f"equal(union({a}, {b}), {c})"]]
        question = self.asking = text.rstrip().endswith("?")
        t, self.subject = self.tokens(text), None
        if t[1:2] == ["there"] and t[0] in BE:  # is there ...?
            t[0], t[1] = t[1], t[0]
        ask = t.pop(0) if question and t[0] in ("why", "where") else ""
        t = self.who_is_what(t)
        while t and t[0] in ("but", "and", "then", "so", "also"):
            t.pop(0)
        parts, now, out = [], [], []
        i = 0
        while i < len(t):  # where one claim ends and the next begins
            w = t[i]
            rest = t[i + 1:]
            starts = bool(rest) and self.new_clause(rest)
            if w in JOINS and starts and not (w in ("after", "before", "since", "until") and not self.has_verb(rest)):
                parts.append(now)
                parts.append(JOINS[w])
                now = []
            elif w == "so" and starts and rest and rest[0] != "," and (not now or now[-1] == ","):
                parts.append(now)
                parts.append("so")
                now = []
            elif w == "," and now and self.has_verb(now) and (starts or parts and parts[-1] in JOINS.values() and rest and self.is_verb(rest[0])):
                parts.append(now)
                now = []
            elif w in ("and", "but", "then") and now and self.has_verb(now) and (starts or rest and self.is_verb(rest[0]) and not self.is_verb(now[-1]) or rest and (rest[0] in BE or rest[0] in MODALS or rest[0] in HAVE)):
                if now and now[-1] == ",":
                    now.pop()
                parts.append(now)
                now = []
                if not starts:
                    parts.append("same")
            else:
                now.append(w)
            i += 1
        parts.append(now)
        parts = [p for p in parts if p]
        # A because B, because B A
        claims, apart, link, k = [], [], None, 0
        self.busy, self.taken, self.named = set(), set(), getattr(self, "named", set())
        subject = None
        while k < len(parts):
            part = parts[k]
            if isinstance(part, str):
                link = part
                k += 1
                continue
            if link in (None, "same") and claims and not (len(claims) == 1 and claims[0][0] not in (None, "same")):
                self.busy, self.taken = ({subject}, {self.seats[subject]}) if link == "same" and subject else (set(), set())
            self.taken = {self.seats[subject]} if link == "same" and subject else set()
            before, loose = copy.deepcopy(self.state()), len(self.loose)
            first, said, claim = self.clause(part, subject if link == "same" else None)
            if len(self.loose) > loose and link in ("because", "although", "if", "when", "after", "before", "so") and claims:
                self.restore(before)  # no room for everyone in one sentence, so this one becomes its own
                self.busy, self.taken = set(), set()
                first, said, claim = self.clause(part)
                apart.append(len(claims))
            if question and not claim[:1]:
                claim = []
            subject = next((p for p, n in self.seats.items() if n == self.subject and n is not None), subject)
            if self.subject is not None:
                self.last = [m for m in self.last if m != self.subject] + [self.subject]  # who it was about comes to mind first
            claims.append([link, first, said, claim])
            out += self.extra
            self.extra = []
            link = None
            k += 1
        k = 0
        while k < len(claims):
            link, first, said, claim = claims[k]
            if link in ("because", "although", "if", "when", "after", "before", "so") and claims:
                if link == "so" and k == 0 or link != "so" and k == 0 and len(claims) == 1:
                    out.append([*first, *said, *claim])
                    k += 1
                    continue
                if k == 0:  # because B, A
                    cause, effect = claims[0], claims[1]
                    k += 1
                else:
                    effect = [None, *out.pop_parts] if False else claims[k - 1]
                    out.pop()
                    cause = claims[k]
                    if link == "so":
                        cause, effect = effect, cause
                names = [w for w in [*cause[1], *effect[1]]]
                a, b = " ".join(cause[2][:0] + cause[3]), " ".join(effect[2][:0] + effect[3])
                both = [*names, *cause[2], *effect[2]]
                if not a or not b:
                    out.append([*both, *cause[3], *effect[3]])
                elif k in apart:
                    pair = [[*cause[1], *cause[2], *cause[3]], [*effect[1], *effect[2], *effect[3]]]
                    if link in ("because", "although", "so", "if"):
                        self.loose.append(link)
                    out += pair if claims[k] is cause and link not in ("if",) or link == "so" else pair[::-1]
                elif link == "when":
                    out.append([*both, a, b])
                elif link in ("after", "before"):
                    first_, then = (a, b) if link == "after" else (b, a)
                    out += [[*both, first_], [then]]
                else:
                    word = {"so": "because"}.get(link, link)
                    out.append([*both, f"{word}({a}, {b})"])
            else:
                out.append([*first, *said, *claim])
            k += 1
        if ask and out:  # not whether, but why or where
            *names, last = out[-1] or ["exist"]
            if match := re.fullmatch(r"or\((.+), not\(\1\)\)", last):
                last = match[1]
            sx = next((p for p, n in self.seats.items() if n == self.subject and n is not None), "x")
            what = f"unknown(exterior {sx}, exterior {sx})"
            out[-1] = [*names, f"because({what}, {last})"] if ask == "why" else [*names, last, what]
        return [list(dict.fromkeys(w for w in words if w)) for words in out if words]

    def who_is_what(self, t):
        """who is she -> she is who, what did he see -> he did see what."""
        for i, w in enumerate(t):
            if w in ("who", "what", "whom") and i + 1 < len(t) and (i == 0 or self.is_verb(t[i - 1])):
                if t[i + 1] in BE | DO | set(MODALS) and i == 0:
                    np, j = self.np(t, i + 2)
                    if np and not (t[i + 1] in BE and j < len(t) and self.is_verb(t[j]) and self.lemma(t[j])[1] != "now"):
                        return [*t[i + 2:j], t[i + 1], *t[j:], "who"]
                else:
                    np, j = self.np(t, i + 1)
                    if np and j < len(t) and (t[j] in BE | set(MODALS) or self.is_verb(t[j])):
                        return [*t[:i], "that" if i else "", *t[i + 1:], "who"][0 if i else 1:]
        return t

    def state(self):
        return self.people, self.seats, self.unknown, self.loose, self.count, self.kinds, self.last, self.told, self.subject

    def restore(self, state):
        self.people, self.seats, self.unknown, self.loose, self.count, self.kinds, self.last, self.told, self.subject = state

    def new_clause(self, t):
        """Whether a new subject and its verb come next."""
        if t and t[0] == "there" and len(t) > 1 and t[1] in BE:
            return True
        unknown = list(self.unknown)
        np, j = self.np(t, 0)
        self.unknown = unknown
        while np and j < len(t) and (t[j] in MORE or t[j] in ("then", "also", "just", "still")):
            j += 1
        return bool(np) and j < len(t) and (t[j] in BE or t[j] in MODALS or t[j] in HAVE or t[j] in DO or t[j] in NOT or self.is_verb(t[j]))

    def text(self, english):
        """A whole text: (English, words, rows) for each sentence of Latis."""
        self.start()
        self.named = set()
        out, words = [], re.findall(r"[a-z]+", english.lower())
        past = sum(w in ("was", "were", "had", "did") or w not in self.known and self.lemma(w)[1] == "past" or w in IRREGULAR and w not in self.verbs for w in words)
        here = sum(w in ("is", "are", "am", "has", "does", "do", "will", "can", "must") or w.endswith("s") and self.lemma(w)[0] in self.verbs for w in words)
        self.story = past > here  # in a story, the past goes without saying
        for sentence in re.findall(r"[^.!?]+[.!?]*", " ".join(english.split())):
            if re.search(r"\w", sentence):
                made = self.sentence(sentence.strip())
                for k, words in enumerate(made):
                    rows = [self.latis.together(w) for w in words]
                    for row in rows:  # the rules in AGENTS.md
                        drawn = grids.write(self.latis, row)
                        if any(rule for shape in drawn for rule in grids.broken(shape)) or grids.from_grids(self.latis, drawn) != row:
                            raise Problem(f"a glyph of '{sentence.strip()}' breaks the rules")
                    out.append((sentence.strip() if k == 0 else "", words, rows))
                if not made:
                    self.loose.append(sentence.strip())
        return out


def report(it, lines):
    for english, words, rows in lines:
        if english:
            print(english)
        print(f"  {' '.join(words)}\n    {'  '.join(' '.join(row) for row in rows)}")
    if it.unknown:
        print(f"Words it doesn't know, left out: {', '.join(dict.fromkeys(it.unknown))}")
    it.loose = [some for some in it.loose if some]
    if it.loose:
        print(f"Didn't fit in: {', '.join(dict.fromkeys(it.loose))}")
    if places := grids.clash(it.latis, [rows for _, _, rows in lines]):
        print("The text contradicts itself: " + ", ".join(f"{lines[s][1][w]} (sentence {s + 1})" for s, w in places))


def main(args):
    if not args:
        print(__doc__.strip())
        return 1
    it = Translator()
    if args == ["test"]:
        return test(it)
    draw = args[0] == "draw" and len(args) > 1
    text = " ".join(args[draw:])
    path = Path(text)
    lines = it.text(path.read_text() if len(text) < 200 and path.is_file() else text)
    report(it, lines)
    if draw:
        picture(it, lines)
    return 0


def picture(it, lines):
    """The page of grids, and the same sentences with English beside them."""
    out, step, y = [], 12, 48
    put, text = grids.pen(out)
    wide = 48 + grids.WIDTH * 36
    for english, words, rows in lines:
        cells = []
        for row in rows:
            cells += [*grids.write(it.latis, row), None]
        text(wide + 36, y + 14, english, 17, grids.INK)
        text(wide + 36, y + 34, " ".join(words), 12)
        for j, shape in enumerate(cells[:-1]):
            if shape is not None:
                put(48 + j % grids.WIDTH * 36, y + j // grids.WIDTH * 36, step, shape)
        y += (len(cells[:-1]) - 1) // grids.WIDTH * 36 + 72
    grids.page("translation.svg", out, wide + 36 + max(640, max(len(" ".join(w)) for _, w, _ in lines) * 7), y)


def test(it):
    wrong = total = 0
    for line in TESTS.read_text().splitlines():
        if line := line.split("#")[0].strip():
            english, _, want = line.partition(" = ")
            got = " / ".join(" ".join(words) for _, words, _ in it.text(english))
            total += 1
            if got != want or it.unknown:
                wrong += 1
                print(f"WRONG: {english}\n  expected {want}\n  got      {got}{'  unknown: ' + ', '.join(it.unknown) if it.unknown else ''}")
    print(f"{total - wrong} of {total} sentences come out as they should")
    return 1 if wrong else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Problem as problem:
        sys.exit(f"Problem: {problem}")
