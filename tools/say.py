"""Says in Latis what english.py has read: from a tree of who does what to a row of signs.

A sentence is a chain, and every sign holds on to its neighbours. What happens stands
between who does it and what it's done to: "dog bite man". What stands before a thing
narrows it, "old man", and what stands behind it says something of it, "man old". Links
such as in> and to> stand between two things. The whole grammar is in grammar.md.

It's vague unless you ask for more: "exact" also writes was, is and how many, and says
again who it's about.

Until the last step, a comparison has a "than" in it. Then last_form() writes it with "more"
and "less", and says what changes hands with "have".
"""
import re

import doubt
import glyphs
import translate
from english import NUMBERS, Clause, Group, Join, Node, Np

HE = {"i": ["I"], "you": ["you"], "we": ["we"], "he": ["man"], "she": ["woman"], "it": ["this"], "this": ["this"], "someone": ["someone"], "something": ["thing"], "everyone": ["all", "people"], "everything": ["all"], "nobody": ["none"], "nothing": ["none"]}
MODES = ("is-it-so", "was", "is", "will-be", "not", "can", "must", "want", "never")
WAYS = {  # English prepositions, as links
    "in": "in", "at": "in", "on": "in", "inside": "in", "during": "in", "within": "in", "through": "in", "along": "in", "throughout": "in", "for": "to", "to": "to", "into": "to", "onto": "to", "toward": "to", "towards": "to", "until": "to",
    "from": "from", "out-of": "from", "off": "from", "since": "after", "after": "after", "before": "before", "because-of": "because", "with": "with", "without": "without", "about": "about", "of": "about", "around": "about", "by": "using", "using": "using", "as": "in",
    "against": "about", "despite": "without", "except": "without",
}
SIDES = {"near": "near", "beside": "near", "next-to": "near", "by": "near", "above": "above", "over": "above", "on": "above", "below": "below", "under": "below", "beneath": "below", "behind": "behind", "in-front-of": "before", "between": "between", "among": "between", "across": "across", "outside": "around", "past": "near", "up": "above", "down": "below", "around": "around"}
PLACED = set("here there abroad upstairs downstairs outside inside everywhere home today tomorrow yesterday tonight now".split())
SPOTS = {"here": ["this", "place"], "there": ["far", "place"], "outside": ["house", "around", "place"], "inside": ["house"], "everywhere": ["all", "place"], "home": ["house"], "abroad": ["foreign", "land"], "upstairs": ["above", "floor"], "downstairs": ["below", "floor"], "tonight": ["this", "night"], "now": ["now"]}
EASE = {"easy", "hard", "difficult", "dangerous", "safe", "good", "bad", "ready", "possible", "impossible", "nice", "fun", "pleasant", "expensive", "cheap", "free", "simple", "quick", "slow", "heavy", "important", "necessary", "useful", "interesting", "boring", "beautiful"}  # easy to wash, but happy to see you
MUCH = {"excess": ["many"], "more": ["many"], "most": ["most"], "deficit": ["few"], "less": ["few"], "almost": ["almost"], "half": ["half"], "?": ["unknown"]}
MANY = {"many": ["many"], "few": ["few"], "some": ["some"], "most": ["most"]}
JOINS = {"because": "because", "if": "if", "when": "in", "while": "in", "as": "in", "after": "after", "although": "although", "as-if": "if", "since": "after", "unless": "if"}
TURNED = {"above": "below", "below": "above", "behind": "before>"}  # links that need another one to point back
HOURS = {"past", "future", "day", "night", "morning", "evening", "year", "month", "week", "hour", "minute", "time", "yesterday", "tomorrow", "now", "today", "winter", "summer", "spring", "autumn", "always"}
HEAD = "?"  # the thing that a clause is about: the bread that you made
ASIDE, BACK = "(", ")"  # and that clause comes after the sentence that it interrupts
STOP = "/"  # here a sentence is cut in two
TIMES = {"how-long": ["unknown", "time"], "when": ["unknown", "time"], "how-often": ["unknown", "count", "time"], "where": ["unknown", "place"]}
DEEDS = {  # words that mean something else as a deed
    "live": "alive", "dwell": "home stay",     "do-so": "do", "miss": "wish", "get": "take", "die": "dead", "close": "closed", "blow": "air push", "type": "machine write", "row": "boat pull", "wonder": "self ask",
    "spell": "letter say", "sort": "order put", "suit": "pleasant make", "drop": "down", "photograph": "photo make", "quit": "work end", "matter": "importance", "seem": "same look", "hold": "hand have", "order": "tell", "command": "tell",
}
REACH = {  # deeds that say what happens to who does them, and how these link to something else: he laughs about it
    "want": "to>", "leave": "from>", "wait": "to>", "arrive": "to>", "enter": "to>", "hope": "to>", "laugh": "about>", "smile": "to>", "scream": "to>", "refuse": "from>", "play": "using>", "succeed": "in>", "fail": "in>",
    "up": "to>", "phone": "to>", "guide": "to>", "comfort": "to>", "smell": "about>", "run": "in>", "walk": "in>", "drive": "using>", "fly": "using>", "sign": "about>", "must": "to>", "dance": "in>", "dream": "about>", "judge": "about>",
    "skill": "in>", "size": "to>", "work": "using>", "travel": "in>", "pray": "to>", "cough": "about>", "cry": "about>", "sleep": "in>", "weight": "about>", "lie": "to>", "jump": "above", "test": "about>", "stay": "in>", "exit": "from>",
}
THINGS = {"universe": "all thing", "boss": "work leader", "life": "alive", "world": "earth", "person": "someone"}
HOW = {"next": "future", "friendly": "friend same", "anxious": "worry", "nice": "pleasant", "kind-hearted": "kind", "skilled": "good", "skillful": "good", "well": "good", "stay": "still"}
FELT = {"rain", "snow", "storm", "thunder", "hail"}
HANDS = {"give", "sell", "lend", "pay", "offer", "buy", "take", "borrow", "steal", "accept"}  # they stand between two people
SOMEONE = {"People", "Animals and bodies"}  # parts of glyphs.txt
LOOSE = {"than", "is-it-so", "then", "now", "when", "unknown"}
STANDINS = {"this", "self", "who", "someone", "I", "you", "we", "people"}


class Say:
    def __init__(self, it=None):
        self.it = it or translate.Reader()
        self.signs = glyphs.signs()
        self.exact = False
        self.start()

    def start(self):
        self.names, self.sounding, self.missing, self.voice, self.doer, self.things, self.doubts, self.sums = {}, [], [], None, None, False, [], []
        self.last, self.crowd = None, False  # who the sentence before was about, and whether anyone else was in it

    # ---- Words ----

    def word(self, name):
        """A word as signs: its own glyph, or a few words that say it."""
        words = self.it.words
        for one in (name, self.it.english.word(name) or name):
            for some in (one, words.same.get(one, one)):
                for last in (some, some.removesuffix("-it"), words.same.get(some.removesuffix("-it"), "")):
                    if row := self.signs.row(last):
                        return list(row)
        if family := self.it.english.derived.get(name):  # washable: can wash
            return [sign for word in family[1].split() for sign in ([word] if word in self.signs.shape else self.word(word))]
        self.missing.append(name)
        return []

    def words(self, names):
        return [sign for name in names.split() for sign in self.word(name)]

    def noun(self, name):
        return self.words(THINGS.get(name) or translate.NOUNS.get(name, name))

    def quality(self, name):
        return self.words(HOW.get(name) or translate.QUALITIES.get(name, name))

    def deed(self, name, to_something=False):
        """What somebody does. To water something is to give it water, and not to be water."""
        if to_something and name not in ("feel", "mix") and name not in DEEDS and name not in translate.DEEDS and f"{name}-it" in self.signs.phrase:
            return self.front(self.word(f"{name}-it"))
        return self.front(self.words(DEEDS.get(name) or translate.DEEDS.get(name, name)))

    def front(self, row):
        """An infinite sea is an "end without big sea", but the sea is "big without> end": what it's about stands next to it."""
        at = [k for k, sign in enumerate(row) if sign + ">" in self.signs.shape]
        if len(at) != 1 or not 0 < at[0] < len(row) - 1 or any(sign.endswith(">") for sign in row) or self.signs.is_between(row[-1]):
            return row
        return [*row[at[0] + 1:], row[at[0]] + ">", *row[:at[0]]]

    @staticmethod
    def row(parts):
        """Parts side by side."""
        return [sign for part in parts if part for sign in part]

    def number(self, n):
        return glyphs.number(abs(int(n))) if str(n).lstrip("-").isdigit() else self.word(str(n))

    def amount(self, n):
        """Sixty, or at least sixty."""
        if not isinstance(n, Np):
            return self.number(n)
        return [*({"over": ["more"], "least": ["more"]}.get(n.bound, ["less"]) if n.bound else []), *self.number(n.number)]

    # ---- Things ----

    def name(self, name):
        """Someone called Wolf is "wolf called". A name that is no word gets a glyph without a word, which sounds like it."""
        if name not in self.names:
            words = [w for w in self.it.idea(name).split() if w not in MODES]
            known = next((k for k in self.names if k.split()[0] == name.split()[0]), None)
            if not known and not words:
                self.sounding.append(name)
                known, plain, rank = None, re.sub(r"[^A-Za-z]", "", name.split()[0]).capitalize() or "Name", 1
                taken = [self.signs.shape[some[0]] for some in self.names.values() if glyphs.is_name(some[0])]
                while self.signs.shape[plain + (str(rank) if rank > 1 else "")] in taken:  # somebody else sounds like that
                    rank += 1
                self.names[name] = [plain + (str(rank) if rank > 1 else ""), "called"]
            else:
                self.names[name] = self.names[known] if known else [*[s for w in words for s in self.word(w)], "called"]
        return self.names[name]

    def meet(self, tree, text):
        """Gives everyone with a name a number, in the order of the text."""
        found = []

        def look(some):
            if isinstance(some, Np):
                found.extend(name for name in (some.name, some.title) if name)
            for one in vars(some).values() if isinstance(some, Node) else some if isinstance(some, (list, tuple)) else ():
                look(one)
        look(tree or [])
        for name in sorted(dict.fromkeys(found), key=lambda name: text.find(name.split()[0])):
            self.name(name)

    def pronoun(self, np):
        pron = np.pron
        if pron == "who":
            return ["unknown"] if np.thing else ["who"]
        if self.voice and pron in self.voice:
            return self.voice[pron]
        if pron == "they" and not self.things or pron == "those":
            return ["people"] if pron == "they" else ["this"]
        if pron == "they":  # the apples are red, they are sweet
            return ["this"]
        return HE.get(pron) or self.word(pron)

    def thing(self, np, after=False):
        """Someone or something: whose, which, how many, what kind, and then what it is.

        Where it is, and what it does, stands before it if more follows. After what is
        done to it, all that can stand behind it: "I eat bread by you make"."""
        if np is None or np.gap:
            return []
        if np.items:
            some = [self.thing(one) for one in np.items]
            return [sign for k, one in enumerate(some) for sign in ([] if k == 0 else [np.conj or "and"]) + one]
        if np.deed is not None:
            return self.clause(np.deed)
        parts, head, tail = [], [], []
        if np.name:
            head = self.name(np.name)
        elif np.words:
            head = self.noun(np.words[-1][0])
        elif np.pron and not (np.pron == "those" and (np.number or np.owner or np.rels or np.pps)):
            head = self.pronoun(np)
        if np.owner is not None and not np.gap:
            own = ["self"] if self.mine(np) else self.thing(np.owner, after)
            if after and not self.signs.is_between((own or [""])[0]):  # the key that belongs to her
                tail += ["belong", *own]
            else:
                parts.append([*own, "have"])
        for way, where in np.pps or []:
            if after and way != "of" and where is not None and not where.gap:
                tail += [self.forward(self.way(way)), *self.thing(where, True)]
            else:
                parts.append(self.near(way, where))
        for rel in np.rels or []:
            before, behind = self.relative(rel, after)
            parts.append(before)
            tail += behind
        if np.here:
            parts.append(["this"])
        if np.asks and np.number != "?":
            parts.append(["unknown"])
        if np.none or np.det == "no" or np.neg:
            parts.append(["none"])
        elif np.det == "every" or np.whole:
            parts.append(["all"])
        if np.bound in ("over", "least"):
            parts.append(["more"])
        elif np.bound:
            parts.append(["less"])
        if np.number == "?":
            parts.append(["unknown", "count"])
        elif np.number in MANY:
            if np.number != "many" or np.told or self.exact or np.very:
                parts.append((["most"] if np.very == "excess" else []) + MANY[np.number])
        elif np.number not in (None, 1) or np.number == 1 and (np.pron == "those" or np.only or np.of):
            parts.append(self.number(np.number) if type(np.number) is not float else self.word(str(np.number)))
        elif self.exact and np.one and np.det == "a":
            parts.append(["one"])
        if np.more and np.number != "few":
            parts.append(["again"])
        for word, degree in np.words[:-1] if np.words else []:
            parts.append([*MUCH.get(degree, []), *self.quality(word)])
        if np.words and np.words[-1][1] in MUCH:  # the oldest of the three
            parts.append(MUCH[np.words[-1][1]])
        if np.rank:  # the fifth floor
            parts.append(["order", *self.number(np.rank)])
        if np.title and not np.name:  # a man called Wolf: from now on he's only "wolf called"
            parts.append(self.name(np.title))
        parts.append(head)
        whole = self.row(parts) or ["thing"]
        return whole + [sign for one in tail for sign in ((head or whole)[-2:] if one == HEAD else [one])]

    def mine(self, np):
        """Whether it belongs to the one who does it: she lost her key, "woman lose self key"."""
        own, doer = np.owner, self.doer
        if own.items or own.words or own.name or np.notmine or own.notmine or doer is None or doer is np:
            return False
        return own.pron == doer.pron or own.pron in ("he", "she", "it") and not doer.pron and not doer.many and not doer.items or own.pron == "they" and not doer.pron and bool(doer.many or doer.items)

    def way(self, way):
        """An English preposition as a link between two things."""
        return SIDES.get(way) or WAYS.get(way) or (way if way in self.signs.shape else "about")

    def forward(self, link):
        """The link that points at what comes after it."""
        return link + ">" if link + ">" in self.signs.shape else link

    def near(self, way, where):
        """A link that points back: "the house by the sea" is "sea near house"."""
        if where is None or where.gap:
            return []
        if way == "of":
            return [*self.thing(where), "have"]
        link = self.way(way)
        return [*self.thing(where), TURNED.get(link, link)]

    def relative(self, rel, after):
        """What goes before the thing, and what goes behind it."""
        if isinstance(rel, (Group, Join)):
            some = [self.relative(one, after) for one in (rel.items if isinstance(rel, Group) else [rel.main])]
            return [sign for one, _ in some for sign in one], [sign for _, one in some for sign in one]
        if rel.subj is not None and rel.subj.owner is not None and rel.subj.owner.gap:  # the girl whose brother is a pilot
            what = rel.subj.but(owner=None)
            mods, core, links = self.about(rel, what)
            row, what = [*mods, *core, *(sign for link in links for sign in self.linked(link))], self.thing(what)
            if rel.passive and not any(way == "by" for way, _ in rel.pps or []):  # the boy whose bike was stolen
                row = [*mods, *core, *what, "belong"]
                return ([], [ASIDE, *row, HEAD, BACK]) if after else (row, [])
            if after:
                return [], ["have", *what, *row]
            if not links and not any(self.signs.is_between(sign) for sign in row):
                return [*row, *what, "belong"], []
            if not mods and not links and self.named_by(core):
                return [*core, "by>", *what, "belong"], []
            return [], ["have", *what, *row, STOP]
        lost = rel.subj is not None and rel.subj.gap
        mods, core, links = self.about(rel, None if lost else rel.subj, whole=lost)
        rest = [sign for link in links for sign in self.linked(link)]
        if lost:
            if rel.passive or not (mods or rest or rel.obj is not None or rel.inner):  # the broken cup, the sleeping dog
                if not rel.passive and core and self.signs.is_between(core[-1]):  # the woman who was reading
                    return ([], [*mods, *core]) if after else ([*mods, *core, "by>"], [])
                return [*mods, *core, *rest], []
            if after:
                return [], [*mods, *core, *rest]
            if not mods and not rest and len(core) > 1 and STOP not in core and ASIDE not in core:
                if core[0] == "have" and not any(self.signs.is_between(sign) for sign in core[1:]):  # the man who has a dog: dog belong man
                    return [*core[1:], "belong"], []
                if self.named_by(core):  # the dog that bit the man: bite man by> dog
                    return [*core, "by>"], []
            return [], [*mods, *core, *rest, STOP]
        who = self.thing(rel.subj)
        way = next((self.way(way) for way, np in rel.pps or [] if np is not None and np.gap), "in" if rel.where is not None and rel.where.gap else None)
        if way:  # the people I work with, the house where I was born
            row = [*who, *mods, *core, *rest, self.forward(way)]
            return ([], [ASIDE, *row, HEAD, BACK]) if after else (row, [])
        if after:  # the bread that you made
            return [], [ASIDE, *who, *mods, *core, HEAD, *rest, BACK]
        return [*who, *mods, *core, *([links[-1][0]] if links and not links[-1][1] else [])], []

    def named_by(self, core):
        """Whether "by>" can stand behind it: a deed, and what it's done to."""
        return len(core) > 1 and core[0] not in ("have", "belong", "become") and self.signs.is_between(core[0]) and self.signs.kind[core[0]] not in ("Links", "Comparing") and not self.signs.is_between(core[-1])

    def linked(self, link):
        way, np = link[:2]
        return [self.forward(way), *np]

    @staticmethod
    def when(np):
        """Whether a thing is a time."""
        return bool(HOURS & set(np[-1:]))

    # ---- What happens ----

    def link(self, way, where, verb=None):
        """A link that points forward: "man dead in> morning"."""
        if where is None or where.gap:
            return None
        np = ["self"] if where.pron == "each-other" else self.thing(where, True)
        time = self.it.english.is_time(where) if where.words or where.number else False
        if way == "by" and time:
            return ("in", np) if where.number else ("before", np)
        if way == "on" and verb in ("hit", "kiss", "touch", "bite", "wound", "strike", "slap", "kick"):  # a stone hit him on the head
            return "in", np
        if way == "at" and verb in ("throw", "shoot", "shout", "bark", "aim", "scream", "spit"):
            return "to", np
        if way == "of" and verb in ("make", "build"):  # made of gold
            return "from", np
        if way == "for" and verb in ("apologize", "thank", "punish", "blame", "praise", "forgive", "reward", "hate", "famous", "arrest"):
            return "because", np
        if way == "for" and time and where.owner is None and where.det != "the" and where.rank is None and not (where.words and where.words[0][0] == "first"):  # for two hours: all of them
            return "in", np
        if way in SIDES and not time and not (way == "by" and (verb is None or verb in translate.MOTION or where.words and where.words[-1][0] in translate.RIDES)) and not (way == "around" and verb in translate.MOTION):
            if way == "on" and (verb is None or not where.words or where.words[-1][0] not in translate.PAINTED | {"table", "chair", "bed", "floor", "roof", "ground", "head", "sofa", "shelf", "desk"}):
                return "in", np
            return SIDES[way], np
        if way == "like" or way == "same-as":
            return "like", np
        return WAYS.get(way, "about"), np

    def said(self, c):
        """A clause without who does it: can, not and the like, what happens and what it is done to, and its links."""
        mods, links, how, before, late = [], [], [], [], []
        if c.verb == "teach" and c.to is None and (to := next((one for one in c.pps or [] if one[0] == "to"), None)):
            c = c.but(to=to[1], pps=[one for one in c.pps if one is not to])
        if c.verb == "need" and c.obj is not None and c.obj.det == "no" and not c.inner:  # we needed no lamp
            c = c.but(neg=True, obj=c.obj.but(det="a"))
        verb, obj, comp = c.verb, c.obj, c.comp or []
        if self.deed(verb) == ["say", "with>", "someone"] and any(way in ("to", "with") for way, _ in c.pps or []):  # she talked to him
            verb, c = "say", c.but(pps=[("with" if way == "to" else way, np) for way, np in c.pps])
        if verb == "live" and (c.asks == "where" or c.where is not None or any(set(one[:2]) & {"alone", "together"} for one in [*(c.advs or []), *(c.comp or [])] if isinstance(one, tuple))):
            verb = "dwell"
        if c.asks == "whether" and c.degree != "?":
            mods.append("is-it-so")
        if self.exact and c.modal not in ("will", "would") and verb != "exist":
            mods += ["was"] if c.tense else ["is"] if c.doing else []
        if c.modal in ("will", "would") and c.asks != "if":
            mods.append("will-be")
        never = ["always", "not"] if c.never else ["not"] if c.neg or c.ended else []
        if c.ended:  # he no longer works here
            links.append(("in", ["now"]))
        for modal in (c.modal, c.modal2):
            if modal in ("can", "must"):
                mods += [modal, *never] if modal == "must" and not c.free else [*never, modal]
                never = []
        mods += never
        if c.order:
            mods = ["must", *[m for m in mods if m != "must"]]
        advs = c.advs or []
        if [one[0] for one in advs if one[0] in ("near", "here")] == ["near", "here"]:
            advs = [one for one in advs if one[0] not in ("near", "here")]
            links.append(("in", ["this", "near", "place"]))
        for word, degree, *than in advs:
            if word in SPOTS and not than:
                links.append(("in", SPOTS[word]) if word not in ("home",) or verb not in translate.MOTION else ("to", SPOTS[word]))
            elif word in PLACED:
                links.append(("in", self.word(word)))
            else:
                if than and isinstance(than[0], Np) and degree in ("as", "more"):
                    late = [*self.quality(word), "same" if degree == "as" else "than", *self.thing(than[0], True)]
                else:
                    said = self.quality(word)
                    how.append([*MUCH.get(degree, []), *(said[:said.index("to>")] if "to>" in said[1:] else said)])  # tightly: strong, and not "strong to> tie"
        for np in c.times or []:
            links.append(("in", [*self.thing(np), "past"] if np.ago and np.words else ["far", "time"] if np.ago else self.thing(np)))
        way = {"where": "in", "when": "in", "how-long": "in", "how-often": "in", "why": "because", "how": "using"}.get(c.asks)
        if way and c.end == "from":  # where do you come from?
            way = "from"
        if way:
            links.append((way, TIMES.get(c.asks, ["unknown"])))
        if c.fill is not None and obj is not None and obj.gap:
            obj = c.fill
        elif c.fill is not None and verb == "be" and not any(where is not None and where.gap for _, where in c.pps or []):  # who you are
            comp = [c.fill]
        elif c.fill is not None and not any(one == "like" for one, _ in c.pps or []):
            way = next((way for way, where in c.pps or [] if where is not None and where.gap), "in")  # what is it made of?
            links.append(("from" if way == "of" and verb in ("make", "build") else self.way(way), self.thing(c.fill)))
        if c.degree:
            how.append(MUCH.get(c.degree, ["many"]))
        for one, where in c.pps or []:
            if one == "by" and c.passive and not (where is not None and self.it.english.is_time(where)):
                continue
            if one == "like" and c.fill is not None and where is not None and where.gap:  # what is he like?
                how.append(["unknown", "like"])
                continue
            if one == "of" and comp and where is not None and not where.gap:  # afraid of death
                late = self.thing(where, True)
            elif found := self.link(one, where, verb):
                links.append(found)
        if c.to is not None and not c.to.gap and verb == "teach" and obj is not None:  # she teaches children songs
            late, obj = ["learn", *self.thing(obj)], c.to
        elif c.to is not None and not c.to.gap:
            links.append(("to", ["self"] if c.to.pron == "each-other" else self.thing(c.to, True)))
        for one in comp:
            if not isinstance(one, Np) and one[0] == "at" and (found := self.link(one[1], one[4], verb)):
                links.insert(0, found)
        for one, deed in c.deeds or []:
            links.append((WAYS.get(one, "about"), self.clause(deed)))
        if c.aim is not None:
            links.append(("to", self.clause(c.aim)))
        if c.also is not None:
            links.append(("in", self.clause(c.also)))
        if c.than is not None:  # she prefers tea to coffee
            late = [*(["less"] if c.fewer else []), "than", *self.thing(c.than)]
            if obj is not None and obj.more:
                obj = obj.but(more=None)
                if obj.pron == "those":  # she earns less than him
                    obj = None
        elif c.fewer and obj is not None and obj.more:
            obj = obj.but(more=None)
            how.append(["few"])
        elif c.better:
            how.append(["many"])
        if c.best:
            how.append(["most"])
        if c.alike is not None:
            late = ["same", *self.thing(c.alike)]
        if verb in ("need", "must") and obj is not None and not obj.gap and not c.inner:  # we need a car: we must have one
            mods, verb = [*mods, "must"], "have"
        inner = None
        if c.inner:
            kind, tree = c.inner
            if kind == "to" and verb in ("need", "must", "want") and isinstance(tree, (Group, Join)) and not never and not how:  # I want to stay and watch a film
                return [*mods, "must" if verb != "want" else verb], self.clause(tree), links
            if kind == "to" and verb in ("need", "must") and isinstance(tree, Clause) and not how:
                more, core, others = self.said(tree)
                return [*mods, "must", *more], core, [*others, *links]
            if kind == "to" and verb == "want" and not never and not how:
                more, core, others = self.said(tree)
                return [*mods, "want", *more], core, [*others, *links]
            inner = kind, tree
            if kind == "to" and isinstance(tree, Clause) and (obj is None or obj.gap) and verb != "be":
                more, some, others = self.said(tree)
                if not more and not others and not tree.inner and tree.subj is None:  # he stopped crying: "cry end"
                    inner, before = None, some
        what = self.states(c, comp)
        if verb == "be" or verb is None:
            core = self.row([*how, *what, late]) if what or how else []
            if not core:
                core = [] if links else ["exist"]
        elif verb == "exist" and c.there:
            core = ["exist"]
        else:
            if verb == "heat" and (obj is None or obj.gap):  # the oven heats up
                verb = "warm"
            name = before if before else ["self"] if self.is_self(c, obj) else [] if obj is None else self.thing(obj, True)
            if verb in FELT and c.subj is not None and c.subj.pron == "it":
                core = self.row([*how, self.deed(verb)])
            else:
                deed = self.deed("become" if what and verb in ("get", "fall", "turn", "go", "grow") else verb, obj is not None and not what and not (verb == "weigh" and obj.number is not None))
                if name[-len(deed):] == deed or verb == "make" and not what and obj is not None and obj.words and self.it.words.topic.get(obj.words[-1][0]) == "One idea":  # to sing a song is one thing, and so is to make a choice
                    deed = []
                core = self.row([*how, *([name, deed] if before and deed[-1:] in (["end"], ["refuse"]) else [deed, name] if before else self.act(deed, name)), late])
                late = []
            if what and (obj is None or c.passive):  # he became a doctor
                core = self.row([*how, deed, *what])
            elif what:  # it made him happy
                core = self.row([*how, *self.act(deed, name), *what])
        if inner:
            kind, tree = inner
            if kind in ("too", "so", "enough") or verb == "be":
                links.append(("to" if kind in ("too", "so", "enough") or kind == "to" and any(isinstance(one, tuple) and one[1] in EASE for one in comp) else "because" if kind == "to" else "about", self.clause(tree)))
            else:
                ask = ["is-it-so"] if kind == "whether" and getattr(tree, "degree", None) != "?" else []
                tree_said = self.clause(tree, ask=kind if kind in ("where", "when", "why", "how") else None, mods=ask)
                same = tree.subj if isinstance(tree, Node) and not isinstance(tree, (Group, Join)) else None
                if kind == "does" and obj is not None and not obj.gap and same is not None and self.thing(same) == self.thing(obj):
                    deed = self.deed(verb)
                    if deed[:1] == ["make"] and deed[1:]:  # she taught me to swim: she makes me learn to swim
                        core = self.row([*how, *self.act(deed, name)])
                        tree_said = self.clause(tree.but(subj=Np(gap=True)))
                    else:
                        core = self.row([*how, deed])
                core = [*core, *tree_said]
        return mods, core, links

    def act(self, deed, name):
        """What is done, and to what. If a deed stands between two things, that's all. If not, it's what the other one does then: he makes the stone move."""
        if name and len(deed) > 1 and deed[0] == "make":  # to block is to make hard: "tree make road hard"
            if any(self.signs.is_between(sign) for sign in deed[1:]) and self.signs.kind.get(name[-1]) not in SOMEONE and name[-1] not in STANDINS:  # she teaches songs: "make learn song"
                return [deed, name]
            return [["make"], name, deed[1:]]
        if name and (whole := self.inside(deed, name)):
            return [whole]
        if name and deed and not self.signs.is_between(deed[0]) and next((self.signs.kind.get(sign) for sign in deed if self.signs.is_between(sign)), "") == "Links":  # to stir is "turn using> spoon": she makes the milk turn
            return [["make"], name, deed]
        if not name or not deed or any(self.signs.is_between(sign) for sign in deed):
            return [deed, name]
        if deed[-1] in REACH and name[-1] in ("north", "south", "east", "west", "up", "down"):  # the birds flew south
            return [deed, ["to>"], name]
        if deed[-1] in REACH:
            return [deed, [REACH[deed[-1]]], name]
        return [["make"], name, deed]

    def inside(self, deed, name):
        """What a deed of a few signs is done to stands next to it: to bury is "put in> ground", so "put dog in> ground". To behead is "cut head", so "cut king have head"."""
        if len(deed) > 1 and deed[-1].endswith(">"):  # to sign is "put name in>"
            return [*deed, *name]
        at = next((k for k, sign in enumerate(deed) if self.signs.is_between(sign)), None)
        if at is None or at + 1 == len(deed) or deed[at] in ("make", "have", "belong") or self.signs.kind.get(deed[at]) == "Links":
            return None
        rest = deed[at + 1:]
        if self.signs.is_between(rest[0]):
            return [*deed[:at + 1], *name, *rest] if self.signs.kind.get(rest[0]) == "Links" else None
        if any(self.signs.is_between(sign) and sign != "of" for sign in rest):
            return None
        return [*deed[:at + 1], *name, *([] if rest[-1] in (*name, "someone", "thing", "people", "all") else ["have", *rest])]

    @staticmethod
    def is_self(c, obj):
        return obj is not None and (obj.pron == "each-other" or obj.own and c.subj is not None and obj.pron == c.subj.pron)

    def states(self, c, comp):
        """What something is: old, a doctor, older than me."""
        out = []
        for one in comp:
            if not isinstance(one, Np) and one[0] == "at":  # that is a link
                continue
            if isinstance(one, Np):
                out.append(self.thing(one, True))
                continue
            kind, word, degree, _, than = one
            if kind == "years-more":
                out.append([*self.amount(word), "year", "old", "than", *self.thing(than)])
                continue
            than = self.thing(than) if isinstance(than, Np) else []
            if kind == "who":
                out.append(self.thing(one[4], True) if isinstance(one[4], Np) else than)
            elif kind == "more":
                out.append([*self.quality(word), "than", *than])
            elif kind == "less":
                out.append(["less", *self.quality(word), "than", *than])
            elif kind == "as":
                out.append([*self.quality(word), "same", *than])
            elif kind == "aged":
                out.append([*self.amount(word), *self.noun(degree or "year"), "old"])
            elif kind == "count":
                out.append(self.amount(word))
            else:
                out.append([*MUCH.get("?" if kind == "how-old" else degree, []), *self.front(self.quality(word))])
        if c.conj == "or":  # dead or alive
            out = [["or", *one] if k else one for k, one in enumerate(out)]
        return out

    def about(self, c, doer, whole=False):
        """What a clause says, while it is known who does it."""
        before, self.doer = self.doer, Np(pron="it") if whole else doer if doer is not None and not doer.gap else self.doer
        try:
            return self.said(c)
        finally:
            self.doer = before

    def clause(self, tree, ask=None, mods=(), top=False):
        """A clause as a row of signs."""
        if isinstance(tree, Group):
            some = [self.clause(one, ask, mods) for one in tree.items]
            return [sign for k, one in enumerate(some) for sign in ([tree.conj or "and"] if k else []) + one]
        if isinstance(tree, Join):
            return self.join(tree)
        if ask:
            tree = tree.but(asks=ask)
        who = tree.subj
        if tree.verb == "be" and tree.inner and tree.inner[0] == "who" and isinstance(tree.inner[1], Clause) and tree.inner[1].obj is not None and tree.inner[1].obj.gap and tree.inner[1].verb != "mean" and who is not None and not tree.neg and not ask:  # the mind is what the brain does: the brain does it
            return self.clause(tree.inner[1].but(obj=who, fill=None), ask, mods)
        if tree.notall and isinstance(who, Np):  # not all birds can fly: some can't
            tree, who = tree.but(notall=None, neg=not tree.neg), who.but(det=None, whole=None, number="some")
        if isinstance(who, Np) and who.items and who.neg:  # neither the king nor the queen
            tree, who = tree.but(neg=True), who.but(neg=None, conj="and")
        elif isinstance(tree.obj, Np) and tree.obj.items and tree.obj.neg:
            tree = tree.but(neg=True, obj=tree.obj.but(neg=None, conj="and"))
        extra, core, links = self.about(tree, who)
        extra = [*mods, *extra]
        if tree.verb in ("name", "call") and tree.obj is not None and tree.obj.name and tree.passive:  # her dog is named Star
            tree, core = tree.but(passive=None), self.name(tree.obj.name)
        if tree.passive:
            theme = [] if who is None or who.gap else self.thing(who)
            if tree.obj is not None and not tree.comp:  # he was given a book
                links, theme = [("to", theme), *links] if theme else links, []
            doer = next((np for way, np in tree.pps or [] if way == "by"), None)
            place = doer is not None and not self.it.english.is_time(doer)
            who = self.thing(doer) if place else []
            if theme:
                at = next((k for k, sign in enumerate(core) if self.signs.is_between(sign)), None)
                core = self.inside(core, theme) or [*core[:at + 1], *theme, *core[at + 1:]] if at is not None else ["make", *theme, *core]
            if top:
                self.last = None
            said = [*who, *extra, *core]
        elif tree.verb in FELT and who is not None and who.pron == "it":
            said = [*extra, *core]
        else:
            again = top and not self.crowd and self.again(tree, who)
            if top:
                self.last = who
                self.crowd = self.others(tree, who)
            who = [] if who is None or who.gap or again else self.thing(who)
            said = [*who, *extra, *core]
        early = [np for link, np in links if link == "in" and self.when(np) and not self.exact and "unknown" not in np] if top else []
        for link, np in links:
            if np not in early:
                said += self.linked((link, np))
        return [*[sign for np in early for sign in (*np, "in")], *said]

    def others(self, tree, who):
        """Whether anyone else is in a sentence: then the next one has to say who it's about."""
        def look(some):
            if isinstance(some, Np):
                if some is not who and not some.gap and (some.name or some.pron in ("i", "you", "he", "she", "we", "they", "someone") and not (who is not None and who.pron == some.pron) or some.words and self.it.english.folk(some)):
                    return True
                if some is who:
                    return any(look(one) for one in (some.items or [], some.rels or []))
            return any(look(one) for one in (vars(some).values() if isinstance(some, Node) else some if isinstance(some, (list, tuple)) else ()))
        return look(tree)

    def again(self, tree, who):
        """Whether it's still about the same one: then nobody has to say so."""
        last = self.last
        if self.exact or who is None:
            return False
        if tree.order and who.pron == "you":
            return True
        if last is not None and (who is last or not who.pron and not who.det == "a" and self.thing(who) == self.thing(last)):
            return not tree.asks
        if last is None or who.items or tree.asks:
            return False
        if who.pron and not who.words and who.pron == last.pron:
            return who.pron in HE and who.pron not in ("this", "someone", "nobody", "everyone", "everything", "nothing", "something")
        if last.pron:
            return False
        names = {last.name} | {w for w, _ in last.words or []}
        people = bool(last.name) or self.it.english.folk(last)
        if who.pron == "he":
            return people and not last.many and not last.items and not names & translate.WOMEN and not names & {"woman", "girl", "mother", "sister", "wife", "aunt", "daughter", "queen", "grandmother"}
        if who.pron == "she":
            return people and not last.many and not last.items and not names & translate.MEN and not names & {"man", "boy", "father", "brother", "husband", "uncle", "son", "king", "grandfather"}
        if who.pron == "they":
            return bool(last.many or last.items)
        return who.pron == "it" and not people and not last.many

    def join(self, tree):
        """Two clauses: "I happy because> you come"."""
        main, sub, kind = tree.main, tree.sub, tree.kind
        if kind == "before":  # he ate before he left: he left after he ate
            return [*self.clause(main, top=True), "before>", *self.clause(sub)]
        if kind == "if" and isinstance(main, Node) and getattr(main, "modal", None) == "would":
            main = main.but(modal=None)
        if kind == "unless":
            sub = sub.but(neg=not sub.neg)
        return [*self.clause(main, top=True), JOINS.get(kind, "in") + ">", *self.clause(sub)]

    # ---- Texts ----

    def sentences(self, trees):
        out = []
        for link, tree in trees:
            out += self.each(tree)
            if many := self.many(tree):  # who "they" are in the next one
                self.things = not self.it.english.folk(many[0])
        return [one for one in out if one]

    def many(self, tree):
        """The things in a sentence that there is more than one of: who it's about comes first."""
        if isinstance(tree, (list, tuple)):
            return [np for one in tree for np in self.many(one)]
        if isinstance(tree, Np):
            return [tree] if tree.many and tree.words else []
        if not isinstance(tree, Node):
            return []
        first = getattr(tree, "subj", None)
        return self.many(first) + [np for key, one in vars(tree).items() if key != "subj" for np in self.many(one)]

    def each(self, tree):
        if isinstance(tree, Group) and tree.conj == "and":
            return [line for one in tree.items for line in self.each(one)]
        if isinstance(tree, Clause):
            late = tree.so or tree.inner and tree.inner[0] == "so" and tree.inner[1]
            if late:  # he speaks so fast that I can't follow
                return [self.clause(tree.but(so=None, inner=None if tree.inner and tree.inner[0] == "so" else tree.inner)), [*self.clause(late), "because>", "this"]]
        return [self.clause(tree, top=True)]

    def text(self, english, exact=False):
        """A whole text: (English, [rows of signs]) for each English sentence."""
        self.start()
        self.exact, out, it = exact, [], self.it
        for shown, quotes, sentence in it.prepare(english):
            made = []
            try:
                if (said := sentence.strip(" .!?,").lower()) in ("yes", "no") and not quotes:
                    made = [["this", "true" if said == "yes" else "false"]]
                elif quotes:
                    made = self.speech(sentence, quotes[0])
                elif proved := self.sum(sentence):
                    self.sums.append((shown, *proved))
                    out.append((shown, []))
                    continue
                else:
                    trees, _, _ = it.read(sentence)
                    self.meet(trees, sentence)
                    made = self.sentences(trees or [])
            except (KeyError, TypeError, AttributeError, ValueError, IndexError):
                pass
            out.append((shown, [self.last_form(row) for row in self.cut(made)]))
            if why := list(doubt.reasons(shown, out[-1][1], it.prons, it)):
                self.doubts.append((shown, why))
            it.prons = []
        return out

    def problems(self):
        """What a reader should know: names, words that are missing, sums, and where it isn't sure."""
        import sounds
        for name in self.sounding:
            yield f"{name} has a glyph without a word, which sounds like “{''.join(*sounds.Sounds().say(self.names[name][:1]))}”"
        if some := list(dict.fromkeys([*self.missing, *self.it.unknown])):
            yield f"Words it doesn't know: {', '.join(some)}"
        for shown, above, below, note in self.sums:
            yield f"{shown} {' '.join(above)} -> {' '.join(below)}. {note}"
        for shown, why in self.doubts:
            yield f"Not sure about: {shown} {'; '.join(why)}."

    # ---- The last form of a row ----

    def last_form(self, row):
        """More and less than something: "dog old more cat". And what changes hands is said with "have"."""
        out = []
        for sign in self.hands([{"before": "after>", "after": "before>"}.get(sign, sign) for sign in row]):
            if sign != "than":
                out.append(sign)
                continue
            how = "more"
            for k in range(len(out) - 1, max(-1, len(out) - 5), -1):  # less old than, many good than
                if out[k] in ("few", "many", "less", "more"):
                    how = {"few": "less", "less": "less"}.get(out.pop(k), "more")
                    break
            if out[-1:] and (warm := {"hot": "hotter", "warm": "hotter", "cold": "colder", "cool": "colder", "fast": "faster", "slow": "slower"}.get(out[-1])):
                out[-1] = warm if how == "more" else {"hotter": "colder", "colder": "hotter", "faster": "slower", "slower": "faster"}[warm]
            else:
                out.append(how)
        as_ = {"hot": "as-hot", "fast": "as-fast"}  # as hot as
        return [as_[sign] if sign in as_ and out[k + 1:k + 2] == ["same"] else sign for k, sign in enumerate(out) if not (sign == "same" and k and out[k - 1] in as_)]

    def hands(self, row):
        """Next to "give" stands who gets it, and then what they have: "king give woman have book".

        But the sea takes from the house itself, so "sea take house" stays."""
        kind, out, at = self.signs.kind, [], 0
        named = lambda sign: sign in STANDINS or not self.signs.is_small(sign) and not self.signs.is_between(sign)
        words = []  # a word may be a whole phrase with a deed in it, such as a waiter: serve restaurant by> someone
        while at < len(row):
            size = next((n for n in range(glyphs.LONGEST, 1, -1) if tuple(row[at:at + n]) in self.signs.meant), 1)
            words.append(row[at:at + size])
            at += size
        links = lambda word: len(word) == 1 and (kind.get(word[0]) == "Links" or word[0] in LOOSE)
        noun = lambda word: named(word[-1]) and word[0] not in ("belong", "have") and kind.get(word[0]) != "Links"
        flat = lambda some: [sign for word in some for sign in word]
        at = 0
        while at < len(words):
            word = words[at]
            out.append(word)
            at += 1
            if len(word) > 1 or word[0] not in HANDS:  # "pay work" is a salary
                continue
            sign, end = word[0], at
            while end < len(words) and not links(words[end]):
                end += 1
            if 0 < len(flat(words[at:end])) < 6 and words[end:end + 1] in ([["to>"]], [["from>"]]):
                last = end + 1
                while last < len(words) and not links(words[last]):
                    last += 1
                who = flat(words[end + 1:last])
                head = who[who.index("belong") - 1] if "belong" in who[1:] else who[-1] if who else ""
                if who and not any(len(one) == 1 and self.signs.is_between(one[0]) and one[0] not in ("belong", "have") for one in words[end + 1:last]) and (kind.get(head) in SOMEONE | {"Places"} or head in STANDINS):
                    out += [who, ["have"], *words[at:end]]
                    at = last
                    continue
            end = at
            while end < len(words) and noun(words[end]):
                end += 1
            thing, who = flat(words[at:end]), next((one[-1] for one in reversed(out[:-1]) if noun(one)), "someone")
            if thing and not (sign in ("give", "take") and words[end:end + 1] == [["have"]]) and (kind.get(who) in SOMEONE or who in STANDINS) and not (kind.get(thing[-1]) in SOMEONE and sign in ("give", "pay", "offer", "lend") or thing[-1] in ("I", "you", "we", "people")):
                out += [["have"], thing]
                at = end
        out = flat(out)
        return out

    @staticmethod
    def cut(rows):
        """What stands behind a STOP is a sentence of its own, about the same one."""
        out = []
        for row in rows:
            some, later, deep = [[]], [], [None]
            for sign in row:
                if sign == ASIDE:
                    later.append([])
                    deep.append(later[-1])
                elif sign == BACK:
                    deep.pop()
                elif sign == STOP:
                    some.append([])
                else:
                    (some[-1] if deep[-1] is None else deep[-1]).append(sign)
            out += [one for one in some + later if one]
        return out

    def sum(self, sentence):
        """Two plus two is four is a law: "two two" above "4", and it's proved from the axioms. Gives (what stands above, below, a note), or None."""
        import axioms
        text = sentence.lower().strip(" .?!")
        for word, value in sorted(NUMBERS.items(), key=lambda one: -len(one[0])):
            if isinstance(value, int):
                text = re.sub(rf"\b{word}\b", str(value), text)
        text = re.sub(r"\b(?:what is|how much is)\b(.*)", r"\1 = ?", text)
        for said, sign in (("plus", "+"), ("and", "+"), ("times|multiplied by", "*"), ("is equal to|equals|is|are|makes?", "=")):
            text = re.sub(rf"\b(?:{said})\b", sign, text)
        if not re.fullmatch(r"\s*\d+(?:\s*[+*]\s*\d+)+\s*=\s*(?:\d+|\?)\s*", text):
            return None
        try:
            rows, right, true = axioms.prove(text.replace("?", "0"))
        except glyphs.Problem:
            return None
        asked = "?" in text
        note = f"Proved from the axioms in {len(rows) - 1} steps." if true or asked else f"That’s a contradiction: it’s {right}."
        return rows[0].split(), rows[-1].split(), note

    def speech(self, frame, said):
        """"I am cold," said the king: "king say I cold"."""
        trees = self.it.read(frame)[0] if frame else None
        before = self.sentences(trees[:-1]) if trees else []
        first = trees[-1][1] if trees else None
        out = []
        for quote in said:
            for part in re.findall(r"[^.!?]+[.!?]*", quote):
                if not re.search(r"\w", part):
                    continue
                if part.strip(" .!?,").lower() in ("yes", "no"):
                    inner = [["this", "true" if part.strip()[0] in "Yy" else "false"]]
                else:
                    inner = self.sentences(self.it.read(part.strip())[0] or [])
                for one in inner:
                    out.append([*(self.clause(first) if first is not None and not out else []), *one])
        return [*before, *out]

