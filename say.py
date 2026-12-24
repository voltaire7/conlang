"""Says in Latis what english.py has read: from a tree of who does what to a row of signs.

  who  claim  what  links

"Who" and "what" are things and deeds, and each word narrows the next one down. The
claim is ":" or can, not, must, want, is-it-so, was, is, will-be. It's left out when
nothing can be misread. Links, such as "in" and "to", say more about all of it. The
whole grammar is in grammar.md.

It's vague unless you ask for more: "exact" also writes was, is and how many.
"""
import re

import compute
import glyphs
import grids
import translate
from english import NUMBERS, Clause, Group, Join, Node, Np

HE = {"i": ["I"], "you": ["you"], "we": ["we"], "he": ["man"], "she": ["woman"], "it": ["this"], "this": ["this"], "someone": ["someone"], "something": ["thing"], "everyone": ["all", "people"], "everything": ["all"], "nobody": ["none"], "nothing": ["none"]}
ALONE = {"I", "you", "we", "this", "someone", "who", "none", "all"}  # after one of these, all the rest is what is said of it
CLAIMS = ("is-it-so", "was", "is", "will-be", "not", "can", "must", "want", "never")
WAYS = {  # English prepositions, as links
    "in": "in", "at": "in", "on": "in", "inside": "in", "during": "in", "within": "in", "through": "in", "along": "in", "throughout": "in", "for": "to", "to": "to", "into": "to", "onto": "to", "toward": "to", "towards": "to", "until": "to",
    "from": "from", "out-of": "from", "off": "from", "since": "after", "after": "after", "before": "before", "because-of": "because", "with": "with", "without": "without", "about": "about", "of": "about", "around": "about", "by": "using", "using": "using", "as": "in",
    "against": "about", "despite": "without", "except": "without",
}
SIDES = {"near": "near", "beside": "near", "next-to": "near", "by": "near", "above": "above", "over": "above", "on": "above", "below": "below", "under": "below", "beneath": "below", "behind": "behind", "in-front-of": "before", "between": "between", "among": "between", "across": "across", "outside": "around", "past": "near", "up": "above", "down": "below", "around": "around"}
PLACED = set("here there abroad upstairs downstairs outside inside everywhere home today tomorrow yesterday tonight now".split())
SPOTS = {"here": ["this", "place"], "there": ["far", "place"], "outside": ["house", "around", "place"], "inside": ["house"], "everywhere": ["all", "place"], "home": ["house"], "abroad": ["foreign", "land"], "upstairs": ["above", "floor"], "downstairs": ["below", "floor"], "tonight": ["this", "night"], "now": ["now"]}
MUCH = {"excess": ["more"], "more": ["more"], "most": ["most"], "deficit": ["less"], "less": ["less"], "almost": ["almost"], "?": ["unknown"]}
MANY = {"many": ["many"], "few": ["few"], "some": ["some"], "most": ["most"]}
JOINS = {"because": "because", "if": "if", "when": "in", "while": "in", "as": "in", "after": "after", "although": "although", "as-if": "if", "since": "after", "unless": "if"}
LINKS = {name for name, kind in glyphs.signs().kind.items() if kind == "Links"} | {"do-to"}
SUMS = {"union": "and", "disjoint": "without", "and": "count", "or": "cut"}  # 2 + 2, 7 - 2, 5 * 3, and 6 / 2 as "two cut six"
TIMES = {"how-long": ["unknown", "time"], "when": ["unknown", "time"], "how-often": ["unknown", "count", "time"], "where": ["unknown", "place"]}
DEEDS = {  # words that mean something else as a deed
    "do-so": "do", "miss": "wish", "get": "take", "die": "dead", "close": "closed make", "blow": "air push", "type": "machine write", "row": "boat pull", "wonder": "self ask",
    "spell": "letter say", "sort": "order put", "suit": "pleasant make", "drop": "down let", "photograph": "photo make", "quit": "work end", "seem": "same look", "hold": "hand have",
}
THINGS = {"boss": "work leader", "life": "alive", "world": "earth", "person": "someone"}
HOW = {"next": "after one", "friendly": "friend same", "anxious": "worry", "nice": "pleasant", "kind-hearted": "kind", "skilled": "good", "skillful": "good", "well": "good", "stay": "still"}
FELT = {"rain", "snow", "storm", "thunder", "hail"}
NAMES = "one two three four five six seven eight nine".split()


class Told(list):
    """One word and what it tells: "know [ man must dead ]"."""


class Say:
    def __init__(self, it=None):
        self.it = it or translate.Translator()
        self.signs = glyphs.signs()
        self.exact = False
        self.start()

    def start(self):
        self.names, self.missing, self.voice, self.doer, self.things = {}, [], None, None, False

    # ---- Words ----

    def word(self, name):
        """A word as signs: its own glyph, or a few words that say it."""
        latis = self.it.latis
        for one in (name, self.it.english.word(name) or name):
            for some in (one, latis.same.get(one, one)):
                for last in (some, some.removesuffix("-it"), latis.same.get(some.removesuffix("-it"), "")):
                    if row := self.signs.row(last):
                        return list(row)
        family = self.it.english.derived.get(name)
        if family and (made := [w for w in re.findall(r"[a-z][a-z-]+", family[1]) if self.signs.row(w) or w in latis.same]):  # washable: can wash
            return [sign for w in made for sign in self.word(w)]
        self.missing.append(name)
        return [name]

    def words(self, names):
        return [sign for name in names.split() for sign in self.word(name)]

    def noun(self, name):
        return self.words(THINGS.get(name) or translate.NOUNS.get(name, name))

    def quality(self, name):
        return self.words(HOW.get(name) or translate.QUALITIES.get(name, name))

    def deed(self, name):
        return self.words(DEEDS.get(name) or translate.DEEDS.get(name, name))

    @staticmethod
    def pack(some):
        return some if len(some) < 2 else ["[", *some, "]"]

    def row(self, parts):
        """Parts side by side. The first one can stand as it is, since each word narrows all that comes after it."""
        parts = [part if len(part) < 2 or not set(CLAIMS) & set(part) or part[0] == "[" else self.pack(part) for part in parts if part]
        return [sign for k, part in enumerate(parts) for sign in (part if k == 0 or all(s in glyphs.DIGITS for s in part) else self.pack(part))]

    def number(self, n):
        return [glyphs.DIGITS[int(d)] for d in str(abs(int(n)))] if str(n).lstrip("-").isdigit() else self.word(str(n))

    def amount(self, n):
        """Sixty, or at least sixty."""
        if not isinstance(n, Np):
            return self.number(n)
        return [*({"over": ["more"], "least": ["more"]}.get(n.bound, ["less"]) if n.bound else []), *self.number(n.number)]

    # ---- Things ----

    def name(self, name):
        """Someone called Wolf is "wolf called". A name that is no word is a number: "one called"."""
        if name not in self.names:
            words = [w for w in self.it.idea(name).split() if w not in CLAIMS]
            known = next((k for k in self.names if k.split()[0] == name.split()[0]), None)
            self.names[name] = self.names[known] if known else [*[s for w in words for s in self.word(w)], "called"] if words else [*self.number(1 + sum(v[0] in glyphs.DIGITS for v in self.names.values())), "called"]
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

    def thing(self, np):
        """Someone or something: whose, where, which, how many, what kind, and then what it is."""
        if np is None or np.gap:
            return []
        if np.items:
            some = [self.thing(one) for one in np.items]
            return [sign for k, one in enumerate(some) for sign in ([] if k == 0 else [np.conj or "and"]) + one]
        if np.deed is not None:
            return self.clause(np.deed)
        parts, head = [], []
        if np.name:
            head = self.name(np.name)
        elif np.words:
            head = self.noun(np.words[-1][0])
        elif np.pron and not (np.pron == "those" and (np.number or np.owner or np.rels or np.pps)):
            head = self.pronoun(np)
        if np.owner is not None and not np.gap:
            parts.append(["self"] if self.mine(np) else self.thing(np.owner))
        parts += [self.near(way, where) for way, where in np.pps or []]
        parts += [self.relative(rel) for rel in np.rels or []]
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
            if np.number != "many" or self.exact or np.very:
                parts.append((["more"] if np.very == "excess" else []) + MANY[np.number])
        elif np.number not in (None, 1) or np.number == 1 and (np.pron == "those" or np.only or np.of):
            parts.append(self.number(np.number) if type(np.number) is not float else self.word(str(np.number)))
        elif self.exact and np.one and np.det == "a":
            parts.append(["one"])
        if np.more:
            parts.append(["more"])
        for word, degree in np.words[:-1] if np.words else []:
            parts.append([*MUCH.get(degree, []), *self.quality(word)])
        if np.words and np.words[-1][1] in MUCH:  # the oldest of the three
            parts.append(MUCH[np.words[-1][1]])
        if np.rank:  # the fifth floor
            parts.append(["order", *self.number(np.rank)])
        if np.title and not np.name:  # a man called Wolf: from now on he's only "wolf called"
            parts.append(self.name(np.title))
        parts.append(head)
        return parts[0] if len(parts) == 1 else self.row(parts) or ["thing"]

    def mine(self, np):
        """Whether it belongs to the one who does it: she lost her key, "woman : self key lose"."""
        own, doer = np.owner, self.doer
        if own.items or own.words or own.name or np.notmine or own.notmine or doer is None or doer is np:
            return False
        return own.pron == doer.pron or own.pron in ("he", "she", "it") and not doer.pron and not doer.many and not doer.items or own.pron == "they" and not doer.pron and bool(doer.many or doer.items)

    def near(self, way, where):
        """A link before a thing: "the house by the sea" is "sea near house"."""
        if where is None or where.gap:
            return []
        if way == "of":
            return self.thing(where)
        link = SIDES.get(way) if way != "around" else "around"
        link = link or WAYS.get(way) or (way if way in self.signs.shape else "about")
        return [*self.thing(where), "with" if way == "with" else link]

    def relative(self, rel):
        """The dog that sleeps, and the dog that she fears: "sleep dog", "[woman fear] do-to dog"."""
        if isinstance(rel, (Group, Join)):
            some = rel.items if isinstance(rel, Group) else [rel.main]
            return self.row([self.relative(one) for one in some])
        lost = rel.subj is not None and rel.subj.gap
        mods, core, links = self.about(rel, None if lost else rel.subj, whole=lost)
        front = [sign for link in links for sign in self.pack([*link[1], link[0]])] if len(links) > 1 else [*links[0][1], links[0][0]] if links else []
        if lost:
            return self.row([front, [*mods, *core]] if not mods else [[*front, *mods, *core]])
        who = self.thing(rel.subj)
        said = [*self.joined(who, mods, core), *(["do-to"] if rel.obj is not None and rel.obj.gap else [])]
        return self.row([said, front]) if front else said

    # ---- Claims ----

    def link(self, way, where, verb=None):
        """A link after the claim: "man dead in> morning". It takes what comes after it."""
        if where is None or where.gap:
            return None
        np = ["self"] if where.pron == "each-other" else self.thing(where)
        time = self.it.english.is_time(where) if where.words or where.number else False
        if way == "by" and time:
            return ("in", np) if where.number else ("before", np)
        if way == "for" and time and where.owner is None and where.det != "the" and where.rank is None and not (where.words and where.words[0][0] == "first"):  # for two hours: all of them
            return "in", ["all", *np] if np[0] != "all" else np
        if way in SIDES and not time and not (way == "by" and (verb is None or verb in translate.MOTION or where.words and where.words[-1][0] in translate.RIDES)) and not (way == "around" and verb in translate.MOTION):
            if way == "on" and (verb is None or not where.words or where.words[-1][0] not in translate.PAINTED | {"table", "chair", "bed", "floor", "roof", "ground", "head", "sofa", "shelf", "desk"}):
                return "in", np
            return "in", [*np, SIDES[way], "place"]
        if way == "like" or way == "same-as":
            return "like", np
        return WAYS.get(way, "about"), np

    def said(self, c):
        """A clause without who does it: what stands in the place of the claim, what is said, and its links."""
        mods, links, how, before = [], [], [], []
        verb, obj, comp = c.verb, c.obj, c.comp or []
        if c.asks == "whether" and c.degree != "?":
            mods.append("is-it-so")
        if self.exact and c.modal not in ("will", "would") and verb != "exist":
            mods += ["was"] if c.tense else ["is"] if c.doing else []
        if c.modal in ("will", "would") and c.asks != "if":
            mods.append("will-be")
        never = ["never"] if c.never else ["not"] if c.neg else []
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
                more = [*(self.thing(than[0]) if than and isinstance(than[0], Np) else []), *(["same"] if degree == "as" else ["than"] if than and degree == "more" else MUCH.get(degree, []))]
                how.append([*more, *self.quality(word)])
        for np in c.times or []:
            links.append(("in", self.thing(np)))
        way = {"where": "in", "when": "in", "how-long": "in", "how-often": "in", "why": "because", "how": "using"}.get(c.asks)
        if way:
            links.append((way, TIMES.get(c.asks, ["unknown"])))
        if c.fill is not None and obj is not None and obj.gap:
            obj = c.fill
        elif c.fill is not None and not any(one == "like" for one, _ in c.pps or []):
            links.append(("in", self.thing(c.fill)))
        if c.degree:
            how.append(MUCH.get(c.degree, ["more"]))
        for one, where in c.pps or []:
            if one == "by" and c.passive and not (where is not None and self.it.english.is_time(where)):
                continue
            if one == "like" and c.fill is not None and where is not None and where.gap:  # what is he like?
                how.append(["unknown", "like"])
                continue
            if one == "of" and comp and where is not None and not where.gap:  # afraid of death
                links.append(("about", self.thing(where)))
            elif found := self.link(one, where, verb):
                links.append(found)
        if c.to is not None and not c.to.gap:
            links.append(("to", ["self"] if c.to.pron == "each-other" else self.thing(c.to)))
        for one in comp:
            if not isinstance(one, Np) and one[0] == "at" and (found := self.link(one[1], one[4], verb)):
                links.insert(0, found)
        for one, deed in c.deeds or []:
            links.append((WAYS.get(one, "about"), self.packed(deed)))
        if c.aim is not None:
            links.append(("to", self.packed(c.aim)))
        if c.also is not None:
            links.append(("in", self.packed(c.also)))
        if c.than is not None:  # she prefers tea to coffee
            how.append([*self.thing(c.than), "than", *(["less"] if c.fewer else [])])
            if obj is not None and obj.more:
                obj = obj.but(more=None)
                if obj.pron == "those":  # she earns less than him
                    obj = None
        elif c.fewer and obj is not None and obj.more:
            obj = obj.but(more=None)
            how.append(["less"])
        elif c.better:
            how.append(["more"])
        if c.best:
            how.append(["most"])
        if c.alike is not None:
            how.append([*self.thing(c.alike), "same"])
        if verb in ("need", "must") and obj is not None and not obj.gap and not c.inner:  # we need a car: we must have one
            mods, verb = [*mods, "must"], "have"
        inner = None
        if c.inner:
            kind, tree = c.inner
            if kind == "to" and verb in ("need", "must") and isinstance(tree, Clause) and not how:
                more, core, others = self.said(tree)
                return [*mods, "must", *more], core, [*others, *links]
            if kind == "to" and verb == "want" and not never and not how:
                more, core, others = self.said(tree)
                return [*mods, "want", *more], core, [*others, *links]
            inner = kind, tree
            if kind == "to" and isinstance(tree, Clause) and (obj is None or obj.gap) and verb != "be":
                more, some, others = self.said(tree)
                if not more and not others and not tree.inner and "[" not in some and tree.subj is None:  # he stopped crying: "cry end"
                    inner, before = None, some
        what = self.states(c, comp)
        if verb == "be" or verb is None:
            core = self.row([*how, *what]) if what or how else []
            if not core:
                core = [] if links else ["exist"]
        elif verb == "exist" and c.there:
            core = ["exist"]
        else:
            name = before if before else ["self"] if self.is_self(c, obj) else [] if obj is None else self.thing(obj)
            if verb in FELT and c.subj is not None and c.subj.pron == "it":
                core = self.row([*how, self.deed(verb)])
            else:
                deed = self.deed("become" if what and verb in ("get", "fall", "turn", "go", "grow") else verb)
                core = self.row([name, *how, deed])
            if what and (obj is None or c.passive):  # he became a doctor
                core = self.row([*how, *what, deed])
            elif what:  # it made him happy
                core = self.row([*how, deed]) + ["[", *self.joined(name, [], self.row(what)), "]"]
        if inner:
            kind, tree = inner
            if kind in ("too", "so", "enough") or verb == "be":
                links.append(("to" if kind in ("too", "so", "enough") else "because" if kind == "to" else "about", self.packed(tree)))
            else:
                ask = ["is-it-so"] if kind == "whether" and getattr(tree, "degree", None) != "?" else []
                tree_said = self.clause(tree, ask=kind if kind in ("where", "when", "why", "how") else None, mods=ask)
                same = tree.subj if isinstance(tree, Node) and not isinstance(tree, (Group, Join)) else None
                if kind == "does" and obj is not None and not obj.gap and same is not None and self.thing(same) == self.thing(obj):
                    core = [*how_row(self, how, self.deed(verb))]
                core = (Told if len(core) == 1 else list)([*core, "[", *tree_said, "]"])
        return mods, core, links

    @staticmethod
    def is_self(c, obj):
        return obj is not None and (obj.pron == "each-other" or obj.own and c.subj is not None and obj.pron == c.subj.pron)

    def packed(self, tree):
        return ["[", *self.clause(tree), "]"]

    def states(self, c, comp):
        """What something is: old, a doctor, older than me."""
        out = []
        for one in comp:
            if not isinstance(one, Np) and one[0] == "at":  # that is a link
                continue
            if isinstance(one, Np):
                out.append(self.thing(one))
                continue
            kind, word, degree, _, than = one
            if kind == "years-more":
                out.append([*self.thing(than), "than", *self.amount(word), "year", "old"])
                continue
            than = self.thing(than) if isinstance(than, Np) else []
            if kind == "who":
                out.append(than)
            elif kind == "more":
                out.append([*than, "than", *self.quality(word)])
            elif kind == "less":
                out.append([*than, "than", "less", *self.quality(word)])
            elif kind == "as":
                out.append([*than, "same", *self.quality(word)])
            elif kind == "aged":
                out.append([*self.amount(word), *self.noun(degree or "year"), "old"])
            elif kind == "count":
                out.append(self.amount(word))
            else:
                out.append([*MUCH.get("?" if kind == "how-old" else degree, []), *self.quality(word)])
        return out

    def joined(self, who, mods, core):
        """Who, the claim and what is said. ":" goes where something else could be read."""
        if mods:
            return [*who, *mods, *core]
        if not who:
            return core
        if not core:
            return who
        one = len(core) == 1 or type(core) is Told
        if len(who) == 1 and who[0] in ALONE or one and not any(sign in LINKS or sign == "[" for sign in who + ["["] * ("called" in who)):
            return [*who, *core]
        return [*who, ":", *core]

    def about(self, c, doer, whole=False):
        """What a clause says, while it is known who does it."""
        before, self.doer = self.doer, Np(pron="it") if whole else doer if doer is not None and not doer.gap else self.doer
        try:
            return self.said(c)
        finally:
            self.doer = before

    def clause(self, tree, ask=None, mods=(), top=False):
        """A claim as a row of signs."""
        if isinstance(tree, Group):
            some = [self.clause(one, ask, mods) for one in tree.items]
            return [sign for k, one in enumerate(some) for sign in ([tree.conj or "and"] if k else []) + self.pack(one)]
        if isinstance(tree, Join):
            return self.join(tree)
        if ask:
            tree = tree.but(asks=ask)
        who = tree.subj
        if tree.notall and isinstance(who, Np):  # not all birds can fly: some can't
            tree, who = tree.but(notall=None, neg=not tree.neg), who.but(det=None, whole=None, number="some")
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
            core = self.row([theme, core]) if theme else core
            said = self.joined(who, extra, core) if who else [*(extra or [":"]), *core]
        elif tree.verb in FELT and who is not None and who.pron == "it":
            said = [*(extra or [":"]), *core]
        else:
            who = [] if who is None or who.gap else self.thing(who)
            if not core:  # the knife is on the table
                core = ["exist"] if links else []
            said = self.joined(who, extra, core)
        for link, np in links:
            said += [link + ">", *np]
        return said

    def join(self, tree):
        """Two claims: "I happy because> [ you come"."""
        main, sub, kind = tree.main, tree.sub, tree.kind
        if kind == "before":  # he ate before he left: he left after he ate
            return [*self.clause(main), "before>", *self.packed(sub)]
        if kind == "if" and isinstance(main, Node) and getattr(main, "modal", None) == "would":
            main = main.but(modal=None)
        if kind == "unless":
            sub = sub.but(neg=not sub.neg)
        return [*self.clause(main), JOINS.get(kind, "in") + ">", *self.packed(sub)]

    # ---- Texts ----

    def sentences(self, trees):
        out = []
        for link, tree in trees:
            out += self.each(tree)
            if many := self.many(tree):  # who "they" are in the next one
                self.things = not self.it.english.folk(many[0])
        return [self.closed(one) for one in out if one]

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
        return [self.clause(tree)]

    @staticmethod
    def closed(row):
        """At the end of a sentence, nothing has to be closed."""
        while row and row[-1] == "]":
            row = row[:-1]
        return row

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
                else:
                    made = self.sum(sentence)
                    if not made:
                        trees, _, _ = it.read(sentence)
                        self.meet(trees, sentence)
                        made = self.sentences(trees or [])
            except (KeyError, TypeError, AttributeError, ValueError, IndexError):
                if DEBUG:
                    raise
            out.append((shown, made))
        return out

    def sum(self, sentence):
        """Two plus two is four: "two and two : four"."""
        words, _ = compute.read(sentence, NUMBERS) or ([], None)

        def row(text):
            name, _, inside = text.partition("(")
            some = [row(one) for one in grids.split(inside[:-1], ",")] if inside else []
            if not some:
                return self.number(name) if re.fullmatch(r"-?\d+", name) else ["this"]
            if name not in SUMS:
                raise ValueError(name)
            if name == "or":
                some = some[::-1]
            return [sign for k, one in enumerate(some) for sign in ([SUMS[name]] if k else []) + (one if all(s in glyphs.DIGITS or s == "this" for s in one) else self.pack(one))]

        out = []
        if len(words) == 4 and words[2:] == ["excess(x)", "deficit(y)"]:  # five is more than two
            more, less = (grids.split(word.partition("(")[2][:-1], ",")[1] for word in words[:2])
            return [[*row(more), ":", *row(less), "than", "more"]]
        for word in words:
            name, _, inside = word.partition("(")
            both = grids.split(inside[:-1], ",")
            if name in ("equal", "distinct"):
                both.sort(key=lambda one: "(" not in one)
                out.append([*row(both[0]), ":" if name == "equal" else "not", *row(both[1])])
            elif name == "unknown" and out and out[-1][-2:] == [":", "this"]:
                out[-1][-1] = "unknown"
            elif name == "unknown":
                out.append(["this", "unknown"])
        return out

    def speech(self, frame, said):
        """"I am cold," said the king: "king say [ I cold"."""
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
                    out.append([*(self.clause(first) if first is not None and not out else []), *(["["] if first is not None and not out else []), *one])
        return [*before, *out]


def how_row(self, how, deed):
    return self.row([*how, deed])


DEBUG = False
