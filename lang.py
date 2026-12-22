#!/usr/bin/env python3
"""Words as pairs of prime products: what a thing is, over what it isn't.

Night is time that isn't light, so it is 37/47.

  lang.py                    check every word for problems
  lang.py show WORD|NUMBER   take a word or number apart (30, 37/23 or 330~1207)
  lang.py is WORD WORD       is the first a kind of the second? yes, usually, never, or not always
  lang.py kinds              list every 'is a kind of' the numbers claim, to judge by eye
  lang.py share WORD WORD    what do two words have in common?
  lang.py mix WORD WORD...   put words together
  lang.py write "big mountain"  turn words into an array
  lang.py read "[...]"       turn an array back into words
  lang.py compile FILE       check a text for mistakes and contradictions
  lang.py draw "big mountain" [FILE.svg]   write words, or a whole text file, in the script
  lang.py lines              give new particles a line, and draw them all (lines.svg)
  lang.py renumber           give the most used particles the smallest primes
"""
import re
import sys
from collections import Counter, defaultdict
from math import prod
from pathlib import Path
from typing import NamedTuple

import script

HERE = Path(__file__).resolve().parent
PARTICLES = HERE / "particles.txt"
WORDS = HERE / "words.txt"
NAMES = HERE / "names.txt"
SENTENCES = HERE / "sentences.txt"
GLYPHS = 8192  # accelerando-8192 can show 0 to 8191 with a single glyph


class Problem(Exception):
    pass


class Meaning(NamedTuple):
    """The particles a thing must have, the ones it can't have, and the ones it usually has.

    What is usual is part of the word, but anything certain overrules it: a bad
    dog is still a dog.
    """

    has: Counter
    lacks: frozenset = frozenset()
    usual: frozenset = frozenset()

    def __or__(self, other):
        return Meaning(self.has | other.has, self.lacks | other.lacks, self.usual | other.usual)

    def __and__(self, other):
        return Meaning(self.has & other.has, self.lacks & other.lacks, self.usual & other.usual)

    def __sub__(self, other):
        return Meaning(self.has - other.has, self.lacks - other.lacks, self.usual - other.usual)

    def __bool__(self):
        return bool(self.has or self.lacks or self.usual)

    def size(self):
        return self.has.total() + len(self.lacks) + len(self.usual)

    def key(self):
        return frozenset(self.has.items()), self.lacks, self.usual

    def __hash__(self):
        return hash(self.key())


MARKS = ("-", "~")  # not, and usually


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n**0.5) + 1))


def lines(path):
    for number, line in enumerate(path.read_text().splitlines(), 1):
        line = line.split("#")[0].strip()
        if line:
            yield f"{path.name} line {number}", line


def load_particles():
    primes, meanings, clashes = {}, {}, []
    for where, line in lines(PARTICLES):
        if line.startswith("clash "):
            pair = line.split()[1:]
            if len(pair) != 2 or any(p not in primes for p in pair):
                raise Problem(f"{where}: a clash needs two particles listed above it")
            clashes.append(tuple(pair))
            continue
        match = re.fullmatch(r"(\d+)\s+(\S+)\s*:\s*(.+)", line)
        if not match:
            raise Problem(f"{where}: expected 'prime name : meaning'")
        prime, name, meaning = int(match[1]), match[2], match[3]
        if not is_prime(prime):
            raise Problem(f"{where}: {prime} is not a prime")
        if prime in primes.values() or name in primes:
            raise Problem(f"{where}: {prime} or '{name}' is already taken")
        primes[name], meanings[name] = prime, meaning
    return primes, meanings, clashes


def combine(parts, primes, look_up):
    """Particles add up, so repeating one makes it stronger. Words merge."""
    marked = {mark: frozenset(p[1:] for p in parts if p[0] == mark) for mark in MARKS}
    total = Meaning(Counter(p for p in parts if p in primes), marked["-"], marked["~"])
    for part in parts:
        if part not in primes and part[0] not in MARKS:
            total |= look_up(part)
    return total


def load_words(primes):
    """Turn each definition into a meaning, following references to other words."""
    raw, done = {}, {}
    for where, line in lines(WORDS):
        word, equals, parts = line.partition("=")
        word, parts = word.strip(), parts.split()
        if not equals or not word or not parts:
            raise Problem(f"{where}: expected 'word = particles'")
        if word in raw:
            raise Problem(f"{where}: '{word}' is defined twice")
        if word in primes and parts != [word]:
            raise Problem(f"{where}: '{word}' is a particle, so it can't mean anything else")
        for part in parts:
            if part[0] in MARKS and part[1:] not in primes:
                raise Problem(f"{where}: only a particle can follow '{part[0]}', not '{part[1:]}'")
        raw[word] = (where, parts)

    def resolve(word, path=()):
        if word in primes:
            return Meaning(Counter([word]))
        if word in done:
            return done[word]
        if word in path:
            raise Problem(f"'{word}' is defined in terms of itself: {' > '.join([*path, word])}")
        if word not in raw:
            raise Problem(f"{raw[path[-1]][0]}: '{word}' is neither a particle nor a word")
        parts = raw[word][1]
        done[word] = combine(parts, primes, lambda part: resolve(part, (*path, word)))
        return done[word]

    return {word: resolve(word) for word in raw}


class Language:
    def __init__(self):
        self.primes, self.meanings, self.clashes = load_particles()
        self.words = load_words(self.primes)

    def lacks(self, meaning):
        """Everything a thing can't have, including what a clash rules out: small things aren't big."""
        ruled_out = {b if a == p else a for a, b in self.clashes for p in (a, b) if meaning.has[p]}
        return meaning.lacks | ruled_out

    def clash(self, meaning):
        """The particles that a thing would both have and not have."""
        return sorted(self.lacks(meaning) & set(meaning.has), key=self.primes.get)

    def number(self, meaning):
        if self.clash(meaning):
            return "0"
        has = prod(self.primes[p] ** n for p, n in meaning.has.items())
        lacks = prod(self.primes[p] for p in meaning.lacks)
        usual = prod(self.primes[p] for p in meaning.usual)
        return str(has) + (f"/{lacks}" if lacks > 1 else "") + (f"~{usual}" if usual > 1 else "")

    def disagree(self, a, b):
        """What two descriptions disagree about, if they describe the same thing.

        Hot and cold are alike except for energy. Old and small only happen to
        hold opposites: old is about time.
        """
        ruled_a, ruled_b = self.lacks(a), self.lacks(b)
        against = (ruled_a & set(b.has)) | (ruled_b & set(a.has))
        if not against:
            return []
        rest_a, rest_b = ({(p, side) for side, part in (("has", m.has), ("lacks", m.lacks)) for p in part if p not in against} for m in (a, b))
        same = rest_a == rest_b or (rest_a and rest_a <= rest_b) or (rest_b and rest_b <= rest_a)
        return sorted(against, key=self.primes.get) if same else []

    def factor(self, number):
        parts = Counter()
        for name, prime in self.primes.items():
            while number > 1 and number % prime == 0:
                number //= prime
                parts[name] += 1
        if number != 1:
            raise Problem(f"{number} is left over, and no particle divides it")
        return parts

    def read(self, text):
        """Accept a word, a particle or a number."""
        if match := re.fullmatch(r"(\d+)(?:/(\d+))?(?:~(\d+))?", text):
            has, lacks, usual = int(match[1]), int(match[2] or 1), int(match[3] or 1)
            if not has or not lacks or not usual:
                raise Problem("0 is the impossible: it has every particle and lacks it too")
            return Meaning(self.factor(has), frozenset(self.factor(lacks)), frozenset(self.factor(usual)))
        if text in self.words:
            return self.words[text]
        if text in self.primes:
            return Meaning(Counter([text]))
        raise Problem(f"I don't know '{text}'")

    def names(self, meaning):
        return [w for w, m in self.words.items() if m == meaning]

    def spell(self, meaning):
        has = [p + (f"^{meaning.has[p]}" if meaning.has[p] > 1 else "") for p in sorted(meaning.has, key=self.primes.get)]
        lacks = [f"not {p}" for p in sorted(meaning.lacks, key=self.primes.get)]
        usual = [f"usually {p}" for p in sorted(meaning.usual, key=self.primes.get)]
        return " × ".join(has + lacks + usual) or "something"

    def describe(self, meaning):
        if clash := self.clash(meaning):
            return f"0 = impossible ({', '.join(f'both {p} and not {p}' for p in clash)})"
        names = self.names(meaning)
        return f"{self.number(meaning)} = {self.spell(meaning)}" + (f"  ({', '.join(names)})" if names else "")

    def missing(self, a, b):
        """What a would still need to be a kind of b. What b usually is, a has to be too, at least usually."""
        return Meaning(b.has - a.has, b.lacks - self.lacks(a), b.usual - a.usual - set(a.has))

    def surprises(self, meaning):
        """What a thing usually has, but this one can't have."""
        return sorted(meaning.usual & self.lacks(meaning), key=self.primes.get)


# ---- Grammar ----
#
# There is one rule. 0 joins the next two things, and the first describes the
# second:  0 big mountain  is a big mountain,  0 mountain big  is big like a
# mountain. No word is a verb or a noun, only what is said last or before it.

NUMBERED = ("the", "count")  # the next integer after these is a plain number, and part of the word
ROLES = ("doer", "receiver")  # particles that say how a thing takes part in what it describes
TIMES = ("past", "future", "then", "still", "no-longer")
NOT_NOW = ("past", "future", "maybe", "usually")  # what these describe isn't claimed to be so right now
LINKS = ("if", "or", "than", "before", "after")  # each takes one thing before it, in brackets: (tired me) if
AMOUNTS = ("more", "less")
UNIQUE = ("me", "you")  # there is only one of each, so what is said of them adds up


class Word(NamedTuple):
    meaning: Meaning
    number: int | None = None


class Joined(NamedTuple):
    describer: object
    head: object


class Mark:
    def __init__(self, name):
        self.name = name


NOT, JOIN = Mark("not"), Mark("join")


def unroll(node):
    """Everything that describes a node, outermost first, and the word they all describe."""
    describers = []
    while isinstance(node, Joined):
        describers.append(node.describer)
        node = node.head
    return describers, node


def load_names(lang):
    """Names to numbers, and what is known about each number."""
    numbers, facts = {}, {}
    for where, line in lines(NAMES) if NAMES.exists() else ():
        match = re.fullmatch(r"(\d+)\s+([^\s:().*]+)\s*(?::\s*(.*))?", line)
        if not match or not match[2][0].isupper():
            raise Problem(f"{where}: expected 'number Name : words', with a capital letter")
        number, name = int(match[1]), match[2]
        if name in numbers:
            raise Problem(f"{where}: '{name}' is listed twice")
        numbers[name] = number
        try:
            known = combine((match[3] or "").split(), lang.primes, lang.read)
        except Problem as problem:
            raise Problem(f"{where}: {problem}") from None
        facts[number] = facts.get(number, Meaning(Counter())) | known
        if clash := lang.clash(facts[number]):
            raise Problem(f"{where}: {name} can't be all of that, because of {', '.join(clash)}")
    return numbers, facts


class Grammar:
    def __init__(self, lang):
        self.lang = lang
        self.names, self.facts = load_names(lang)
        self.called = {n: name for name, n in reversed(self.names.items())}  # the first name listed is the one shown
        self.special = {lang.read(w).key(): w for w in ("cause", *NUMBERED, *NOT_NOW, *TIMES, *LINKS, *AMOUNTS, *UNIQUE, "all")}

    def kind(self, node):
        """The name of a word the grammar treats specially."""
        return self.special.get(node.meaning.key()) if isinstance(node, Word) else None

    # -- words and brackets --

    def word(self, text):
        if text == "not":
            return NOT
        parts = text.split("*")
        if parts[0][:1].isupper():
            if parts[0] not in self.names:
                raise Problem(f"I don't know who '{parts[0]}' is: give them a number in names.txt")
            rest = self.word("*".join(parts[1:])) if len(parts) > 1 else Word(Meaning(Counter()))
            return Joined(Word(self.lang.read("the"), self.names[parts[0]]), rest)
        for part in parts:
            if part[:1] in MARKS and part[1:] not in self.lang.primes:
                raise Problem(f"only a particle can follow '{part[0]}', not '{part[1:]}'")
            if part.isdecimal():
                raise Problem(f"the number {part} has to follow {' or '.join(NUMBERED)}")
        meaning = Meaning(Counter()) if text == "something" else combine(parts, self.lang.primes, self.lang.read)
        if clash := self.lang.clash(meaning):
            raise Problem(f"'{text}' is impossible: it both has and lacks {', '.join(clash)}")
        return Word(meaning)

    def from_words(self, text):
        rest = re.findall(r"[().]|[^\s().]+", text)

        def group(closing):
            items = []
            while rest and rest[0] not in (")", "."):
                token = rest.pop(0)
                item = group(True) if token == "(" else self.word(token)
                if self.kind(item) in NUMBERED:
                    if not rest or not rest[0].isdecimal():
                        raise Problem(f"'{token}' needs a number after it")
                    item = Word(item.meaning, int(rest.pop(0)))
                items.append(item)
            if closing and (not rest or rest.pop(0) != ")"):
                raise Problem("a bracket is never closed")
            if not items:
                raise Problem("there is nothing " + ("in the brackets" if closing else "to say"))
            node = items.pop()
            while items:
                node = Joined(items.pop(), node)
            return node

        statements = []
        while rest:
            statements.append(self.checked(group(False)))
            if rest and rest.pop(0) == ")":
                raise Problem("a bracket is closed but never opened")
        return statements

    def to_words(self, node):
        describers, last = unroll(node)
        last = self.name(last)
        if person := self.person(node):
            describers, last = describers[:-1], person
        alone = lambda d: len(unroll(d)[0]) == 1 and self.person(d)  # a name with nothing else said needs no brackets
        out = [alone(d) or f"({self.to_words(d)})" if isinstance(d, Joined) else self.name(d) for d in describers]
        return " ".join([*out, last])

    def person(self, node):
        """The name a node ends in, with its role: Marie, or Marie*doer."""
        describers, head = unroll(node)
        if not describers or self.kind(describers[-1]) != "the" or describers[-1].number not in self.called:
            return None
        if not isinstance(head, Word) or head.number is not None or set(head.meaning.has) - set(ROLES) or head.meaning.lacks or head.meaning.usual:
            return None
        return self.called[describers[-1].number] + "".join(f"*{r}" for r in ROLES if head.meaning.has[r])

    # -- arrays --

    def to_array(self, statements):
        def flat(node):
            if node is NOT:
                return [-1]
            if isinstance(node, Joined):
                return [0, *flat(node.describer), *flat(node.head)]
            has, lacks, usual = re.fullmatch(r"(\d+)(?:/(\d+))?(?:~(\d+))?", self.lang.number(node.meaning)).groups()
            out = [int(has)] + ([-int(lacks or 1)] if lacks or usual else []) + ([-int(usual)] if usual else [])
            return out + ([] if node.number is None else [node.number])

        return [n for statement in statements for n in flat(statement)]

    def from_array(self, numbers):
        rest = list(numbers)

        def take():
            if not rest:
                raise Problem("the array ends too early: every 0 joins two things")
            before = list(rest)
            n = rest.pop(0)
            if n == 0:
                return Joined(take(), take())
            if n == -1:
                return NOT
            if n < 0:
                raise Problem(f"{n} says what a word isn't, but there's no word before it")
            lacks = -rest.pop(0) if rest and rest[0] < 0 else 1
            usual = -rest.pop(0) if rest and rest[0] < 0 else 1
            if lacks == usual == 1 and len(rest) < len(before) - 1:
                raise Problem(f"the -1 after {n} says nothing: 'not' goes right after a 0")
            word = Word(Meaning(self.lang.factor(n), frozenset(self.lang.factor(lacks)), frozenset(self.lang.factor(usual))))
            if clash := self.lang.clash(word.meaning):
                raise Problem(f"{n}/{lacks} is impossible: it both has and lacks {', '.join(clash)}")
            if self.kind(word) in NUMBERED:
                if not rest or rest[0] < 0:
                    raise Problem(f"'{self.kind(word)}' needs a number after it")
                word = Word(word.meaning, rest.pop(0))
            return word

        statements = []
        while rest:
            statements.append(self.checked(take()))
        return statements

    def checked(self, statement):
        """Mistakes in how things are joined. There are few: most joins mean something."""
        def visit(node, outermost):
            describers, head = unroll(node)
            if head is NOT:
                raise Problem("'not' has to describe something")
            if self.kind(head) in NUMBERED:
                raise Problem(f"'{self.name(head)}' has to describe something")
            roles = [r for r in ROLES if head.meaning.has[r]]
            if len(roles) > 1:
                raise Problem(f"'{self.name(head)}' can't be doer and receiver at once")
            if roles and outermost and set(head.meaning.has) != set(roles):
                raise Problem(f"'{self.name(head)}' is a {roles[0]}, but of what?")
            if (link := self.kind(head)) in LINKS and (outermost or len(describers) != 1):
                raise Problem(f"'{link}' has to describe something" if outermost else f"'{link}' needs one thing before it, in brackets if it's more than a word")
            if {"past", "future"} <= {self.kind(d) for d in describers}:
                raise Problem("something can't be past and future at once")
            for i, d in enumerate(describers):
                if self.kind(unroll(d)[1]) == "than" and (self.kind(describers[i + 1]) if i + 1 < len(describers) else None) not in AMOUNTS:
                    raise Problem("'than' goes right before 'more' or 'less'")
                if self.kind(unroll(d)[1]) == "than" and i + 2 < len(describers):
                    raise Problem("a comparison goes in brackets: ((me than) more big) you")
                if isinstance(d, Joined) or (isinstance(d, Word) and d.number is None):
                    visit(d, False)

        visit(statement, True)
        return statement

    # -- showing --

    def name(self, node):
        """A short way to write a word: the closest words, times whatever they leave out."""
        if node is NOT:
            return "not"
        meaning, number = node
        if number is not None:
            return f"{self.kind(node)} {number}"
        if not meaning:
            return "something"
        inside = [(w, m) for w, m in self.lang.words.items() if m.has <= meaning.has and m.lacks <= meaning.lacks and m.usual <= meaning.usual]
        extra, parts = meaning, []
        while inside:
            word, best = max(inside, key=lambda pair: ((pair[1] & extra).size(), -pair[1].size()))
            if parts and (best & extra).size() < 2 or not best & extra:
                break
            parts.append(word)
            extra = extra - best
        order = self.lang.primes.get
        spare = lambda m: [*sorted(m.has.elements(), key=order), *(f"-{p}" for p in sorted(m.lacks, key=order)), *(f"~{p}" for p in sorted(m.usual, key=order))]
        parts += spare(extra)
        if combine(parts, self.lang.primes, self.lang.read) != meaning:
            parts = spare(meaning)
        return "*".join(parts)

    def tree(self, node, depth=0):
        """The word it's about, with what describes it underneath."""
        describers, head = unroll(node)
        person = self.person(node)
        describers = describers[:-1] if person else describers
        out = [f"{'  ' * depth}{person or self.name(head)}"]
        for d in describers:
            out += self.tree(d, depth + 1)
        return out

    # -- what a text claims --

    def link(self, node):
        """'if', 'before' and so on, and the thing in brackets before it."""
        describers, head = unroll(node)
        return (self.kind(head), describers[0]) if self.kind(head) in LINKS and describers else (None, None)

    def rebuilt(self, describers, head):
        for d in reversed(describers):
            head = Joined(d, head)
        return head

    def same_order(self, statement):
        """Who acts and who is acted on can come in any order, so they are sorted to compare statements."""
        describers, head = unroll(statement)
        out, run = [], []
        for d in [*describers, None]:
            word = unroll(d)[1] if d is not None else None
            if isinstance(word, Word) and any(word.meaning.has[r] for r in ROLES):
                run.append(d)
                continue
            out += sorted(run, key=lambda n: self.to_array([n]))
            run = []
            if d is not None:
                out.append(d)
        return self.rebuilt(out, head)

    def timed(self, statement):
        """(past, now or future), the other words about time, and what is left of a statement without them."""
        describers, head = unroll(statement)
        words = [self.kind(d) for d in describers if self.kind(d) in TIMES]
        tense = next((w for w in words if w in ("past", "future")), "now")
        return tense, set(words) - {tense}, self.same_order(self.rebuilt([d for d in describers if self.kind(d) not in TIMES], head))

    def split(self, statement):
        """Take the outermost link apart: ("if", [condition, result]), ("or", choices) or ("before", [other, main])."""
        describers, head = unroll(statement)
        for i, d in enumerate(describers):
            if d is NOT or self.kind(d) in NOT_NOW:
                return None  # what follows isn't claimed as it stands
            kind, before = self.link(d)
            rest = describers[:i] + describers[i + 1 :]
            if kind == "if":
                return "if", [before, self.rebuilt(rest, head)]
            if kind in ("or", "before", "after"):
                return kind, [before, self.rebuilt(rest, head)]
            inner, word = unroll(d)
            if inner and self.link(inner[0])[0] == "or":  # ((big or) small) the 1 dog
                choices = self.link(inner[0])[1], self.rebuilt(inner[1:], word)
                return "or", [self.rebuilt([*describers[:i], c, *describers[i + 1 :]], head) for c in choices]
        return None

    def about(self, statement):
        """Who a statement is about, or None if it isn't about anyone certain. Then what it says of them and what it denies."""
        describers, head = unroll(statement)
        if any(self.kind(d) in NOT_NOW or self.link(d)[0] in ("if", "or", "before", "after") for d in describers) or not isinstance(head, Word):
            return None
        marks = [d for d in describers if self.kind(d) in ("the", "all")]
        if len(marks) != 1 and not (self.kind(head) in UNIQUE and not marks):
            return None
        name, start = " ".join([*map(self.name, marks), self.name(head)]), head.meaning
        if marks and self.kind(marks[0]) == "the" and not head.meaning:  # a name, or a number without one
            name, start = self.called.get(marks[0].number, name), self.facts.get(marks[0].number, start)
        return name, start, bool(marks) and self.kind(marks[0]) == "all", NOT in describers, describers

    def someone(self, node):
        """(name, start, (kind, number)) if a node is one certain thing and nothing more, like me or the 1 dog."""
        describers, head = unroll(node) if node is not NOT else ([], None)
        if head is None or len(describers) > 1 or not (about := self.about(node)) or about[2] or about[3]:
            return None
        return about[0], about[1], (self.name(head), describers[0].number if describers else None)

    def comparison(self, d):
        """((me than) more big) as (who, what quality, which way, denied)."""
        inner, quality = unroll(d)
        denied, inner = NOT in inner, [i for i in inner if i is not NOT]
        if len(inner) != 2 or self.link(inner[0])[0] != "than" or not isinstance(quality, Word):
            return None
        way = 1 if self.kind(inner[1]) == "more" else -1
        for one, other in self.lang.clashes:  # more small is less big
            if quality.meaning == Meaning(Counter([other])):
                quality, way = Word(Meaning(Counter([one]))), -way
        who = self.about(self.link(inner[0])[1])
        return (who[0], quality.meaning, way, denied) if who else None

    def judge(self, statements):
        """What can't be true in a text, and what is only surprising."""
        story = Story(self, statements)
        return story.wrong, story.odd


class Story:
    """A text as a row of moments.

    What is said in one moment has to fit together. "then" goes on to the next
    one, so things can change. Past, now and future each have their own moments.
    """

    TENSES = ("past", "now", "future")

    def __init__(self, grammar, statements):
        self.grammar = grammar
        self.moments, self.always, self.links, self.notes, self.orders = {}, [], [], [], []
        self.at = dict.fromkeys(self.TENSES, 0)
        self.wrong, self.odd, self.asides = [], [], 0
        for statement in statements:
            self.place(statement)
        self.follow()
        self.look_back()
        self.check_order()
        self.wrong, self.odd = list(dict.fromkeys(self.wrong)), list(dict.fromkeys(self.odd))

    def place(self, statement):
        tense, words, core = self.grammar.timed(statement)
        if "then" in words:
            self.at[tense] += 1
        moment = tense, self.at[tense]
        if "no-longer" in words:
            describers, head = unroll(core)  # a reason isn't part of what stopped
            reasons = [d for d in describers if self.grammar.kind(unroll(d)[1]) == "cause"]
            core = self.grammar.rebuilt([d for d in describers if d not in reasons], head)
            self.notes.append(("no-longer", moment, core))
            core = self.grammar.rebuilt([*reasons, NOT], core)
        elif "still" in words:
            self.notes.append(("still", moment, core))
        self.put(moment, core)

    def put(self, moment, core):
        parts = self.grammar.split(core)
        if not parts:
            core = self.grammar.same_order(core)
            self.moments.setdefault(moment, []).append(core)
            about = self.grammar.about(core)
            if moment[0] == "now" and about and (about[2] or any(self.grammar.someone(d) for d in unroll(core)[0])):
                self.always.append(core)  # what is true of a whole kind, and who is who, don't change
            return
        kind, pieces = parts
        if kind in ("before", "after"):  # both happen, each at a moment of its own
            tense, _, other = self.grammar.timed(pieces[0])
            for when, piece in ((tense, other), (moment[0], pieces[1])):
                self.asides += 1
                self.put((when, f"aside {self.asides}"), piece)
            self.orders.append((other, pieces[1]) if kind == "after" else (pieces[1], other))
            return
        placed = []
        for i, piece in enumerate(pieces):
            tense, _, piece_core = self.grammar.timed(piece)
            own = i == 0 and (kind == "if" or tense != "now")
            placed.append(((tense, None) if own else moment, piece_core))
        self.links.append((kind, placed))

    def worlds(self):
        found = {moment: World(self.grammar, [*dict.fromkeys(self.always + said)]) for moment, said in self.moments.items()}
        found.setdefault(("now", 0), World(self.grammar, self.always))
        return found

    def holds(self, worlds, moment, core):
        """A condition without a moment of its own only has to hold once in its tense."""
        if moment[1] is not None:
            return worlds[moment].holds(core) if moment in worlds else None
        answers = [world.holds(core) for (tense, _), world in worlds.items() if tense == moment[0]]
        return True if True in answers else False if answers and set(answers) == {False} else None

    def follow(self):
        """Claim what follows from every 'if' and 'or' until nothing new does."""
        while True:
            worlds = self.worlds()
            for link in self.links:
                kind, pieces = link
                answers = [self.holds(worlds, *p) for p in pieces]
                if kind == "if":
                    if not answers[0]:
                        continue
                    new = pieces[1]
                else:
                    left = [p for p, a in zip(pieces, answers) if a is not False]
                    if True in answers or len(left) > 1:
                        continue
                    if not left:
                        self.wrong.append(f"neither can be: {', or '.join(self.grammar.to_words(c) for _, c in pieces)}")
                    new = left[0] if left else None
                self.links.remove(link)
                if new:
                    tense, number = new[0]
                    self.put((tense, self.at[tense] if number is None else number), new[1])
                break
            else:
                break
        self.seen = worlds
        for (tense, number), world in worlds.items():
            when = "" if tense == "now" and not self.at["now"] else f" ({tense}, moment {number + 1})" if isinstance(number, int) and self.at[tense] else f" ({tense})" if tense != "now" else ""
            whole = {p for p in worlds.get(("now", 0)).wrong} if tense != "now" else set()
            self.wrong += [p + when for p in world.wrong if p not in whole]
            self.odd += [p + when for p in world.odd]

    def numbered(self):
        """The moments a text goes through, in order, without the asides."""
        return sorted((m for m in self.seen if isinstance(m[1], int)), key=lambda m: (self.TENSES.index(m[0]), m[1]))

    def look_back(self):
        for word, moment, core in self.notes:
            before = [m for m in self.numbered() if (self.TENSES.index(m[0]), m[1]) < (self.TENSES.index(moment[0]), moment[1]) and self.moments.get(m)]
            answers = [a for m in before if (a := self.seen[m].holds(core)) is not None]
            if word == "still" and answers and not answers[-1]:
                self.wrong.append(f"still {self.grammar.to_words(core)}, but the last we heard, it wasn't so")
            if word == "no-longer" and answers and True not in answers:
                self.wrong.append(f"no-longer {self.grammar.to_words(core)}, but it never was so")

    def check_order(self):
        """Nothing can come before itself, going by 'then', 'before', 'after' and the tenses."""
        places = {}
        for moment in self.moments:
            for core in self.moments[moment]:
                places.setdefault(core, set()).add(moment)
        rank = {}
        for core, found in places.items():
            numbered = {m for m in found if isinstance(m[1], int)}
            if len(numbered) == 1:
                tense, number = numbered.pop()
                rank[core] = self.TENSES.index(tense), number
        earlier = set(self.orders)
        cores = {c for pair in self.orders for c in pair}
        if not cores:
            return
        earlier |= {(a, b) for a in rank for b in rank if rank[a] < rank[b]}
        while new := {(a, d) for a, b in earlier for c, d in earlier if b == c} - earlier:
            earlier |= new
        loop = [c for c in cores if (c, c) in earlier]
        if loop:
            self.wrong.append(f"the order can't be right: {' and '.join(sorted(map(self.grammar.to_words, loop)))} would each come before themselves")


class World:
    """Everything a list of plain statements claims. What holds for all of a kind holds for each of them."""

    def __init__(self, grammar, statements):
        self.grammar, self.lang = grammar, grammar.lang
        self.facts, self.wrong, self.odd = list(statements), [], []
        self.known, self.general, self.denied, self.not_all, self.above, self.not_above = {}, {}, {}, [], set(), []
        self.same, self.apart, self.phrases = {}, [], {}
        self.identify(statements)
        for statement in statements:
            self.hear(statement)
            if Joined(NOT, statement) in self.facts:
                self.wrong.append(f"the text says both that {grammar.to_words(statement)}, and that it isn't so")
        self.pass_down()
        self.compare()
        self.conclude()

    def identify(self, statements):
        """"Marie me" says that Marie and me are one person, so what is said of either holds for both."""
        labels, starts = {}, {}
        for statement in statements:
            describers, head = unroll(statement)
            for i, d in enumerate(describers):
                whole = self.grammar.someone(self.grammar.rebuilt([x for x in describers if self.grammar.kind(x) == "the"], head))
                other = self.grammar.someone(d)
                if not whole or not other or not self.grammar.about(statement):
                    continue
                for name, start, label in (whole, other):
                    labels.setdefault(name, label)
                    starts.setdefault(name, start)
                if NOT in describers:
                    self.apart.append((other[0], whole[0]))
                elif self.root(other[0]) != self.root(whole[0]):
                    self.same[self.root(whole[0])] = self.root(other[0])
        numbers = {}
        for name, (kind, number) in labels.items():
            first = numbers.setdefault((self.root(name), kind), (name, number))
            if first[1] != number:
                self.wrong.append(f"{first[0]} and {name} have different numbers, so they can't be the same")
        for name, start in starts.items():  # what is known of one is known of the other
            self.meet(name, start)

    def meet(self, name, start):
        """Someone comes up in the text: start from what is already known about them."""
        root = self.root(name)
        known = self.known.setdefault(root, Known(self.lang))
        if clash := known.clash(start, True):
            problem = f"{name} and {root} can't be the same, because of {', '.join(clash)}"
            if problem not in self.wrong:
                self.wrong.append(problem)
        else:
            known.add(start, True)
        self.denied.setdefault(root, [])

    def root(self, name):
        while name in self.same:
            name = self.same[name]
        return name

    def claims(self, statement):
        """(name, start, every, says, denies, not all, comparisons) of a statement about someone certain."""
        about = self.grammar.about(statement)
        if not about:
            return None
        name, start, every, whole, describers = about
        name = self.root(name)
        says, denies, not_all, compared, phrases = [], [], [], [], []
        describers = [d for d in describers if self.grammar.kind(unroll(d)[1]) != "cause"]  # why, not what
        said = [d for d in describers if d is not NOT and self.grammar.kind(d) not in ("the", "all")]
        for d in describers if len(said) < 2 or not whole else []:  # "not both" doesn't say which
            inner, word = unroll(d)
            if found := self.grammar.comparison(d):
                other, quality, way, denied = found
                other = self.root(other)
                compared.append((*((name, other) if way > 0 else (other, name)), quality, denied != whole))
            if d is NOT or word is NOT or word.number is not None or self.grammar.kind(d) in AMOUNTS:
                continue
            if not inner:  # "not big all bird" only says that some bird isn't, "(not big) all bird" that none is
                (says if not whole else not_all if every else denies).append(word)
            elif inner == [NOT]:
                (says if whole and not every else [] if whole else denies).append(word)
            elif inner[0] is NOT and (other := self.grammar.someone(d.head)) and not whole:
                self.apart.append((other[0], about[0]))
            elif not self.grammar.someone(d) and not found and not every:  # such as (the 1 house) inside
                negated = inner[0] is NOT
                phrases.append((d.head if negated else d, negated != whole))
        return name, start, every, says, denies, not_all, compared, phrases

    def hear(self, statement):
        if not (found := self.claims(statement)):
            return
        name, start, every, says, denies, not_all, compared, phrases = found
        self.meet(self.grammar.about(statement)[0], start)
        if every:
            self.general[name] = start
        for word in says:
            if clash := self.known[name].clash(word.meaning):
                self.wrong.append(f"{name} can't be {self.grammar.name(word)}, because of {', '.join(clash)}")
            else:
                self.known[name].add(word.meaning)
        self.denied[name] += [(word, None) for word in denies]
        self.not_all += [(name, word) for word in not_all]
        for phrase, denied in phrases:
            if self.phrases.setdefault((name, phrase), denied) != denied:
                self.wrong.append(f"{name} is said to be {self.grammar.to_words(phrase)}, and not to be")
        for more, fewer, quality, denied in compared:
            if denied:
                self.not_above.append((more, fewer, quality))
            else:
                self.above.add((more, fewer, quality.key(), self.grammar.name(Word(quality))))

    def pass_down(self):
        settled = False
        while not settled:
            settled = True
            for name in self.known:
                for kind, start in self.general.items():
                    if kind == name or self.lang.missing(self.known[name].plain(), start):
                        continue
                    new = [(word, kind) for word, _ in self.denied[kind] if all(word != w for w, _ in self.denied[name])]
                    self.denied[name] += new
                    if new:
                        settled = False
                    known, all_of_them = self.known[name], self.known[kind]
                    for meaning, is_a in [(all_of_them.is_a, True), *((trait, False) for trait in all_of_them.traits)]:
                        if (is_a and not self.lang.missing(known.is_a, meaning)) or (not is_a and meaning in known.traits):
                            continue
                        if clash := known.clash(meaning, is_a):
                            problem = f"{name} can't be what the text says of {kind}, because of {', '.join(clash)}"
                            if problem not in self.wrong:
                                self.wrong.append(problem)
                            continue
                        known.add(meaning, is_a)
                        settled = False

    def compare(self):
        """Bigger than something bigger than me is bigger than me."""
        while new := {(a, d, q, n) for a, b, q, n in self.above for c, d, p, _ in self.above if b == c and q == p} - self.above:
            self.above |= new

    def is_above(self, more, fewer, quality):
        return any((a, b, q) == (more, fewer, quality.key()) for a, b, q, _ in self.above)

    def conclude(self):
        for one, other in dict.fromkeys(self.apart):
            if self.root(one) == self.root(other):
                self.wrong.append(f"the text says that {other} is {one}, and that it isn't")
        for name, words in self.denied.items():
            for word, kind in words:
                if self.known[name].says(word.meaning):
                    self.wrong.append(f"{name} is {self.grammar.name(word)}, but the text says " + (f"no {kind.removeprefix('all ')} is" if kind else "it isn't"))
        for name, word in self.not_all:
            if self.known[name].says(word.meaning):
                self.wrong.append(f"the text says {name} are {self.grammar.name(word)}, and that not all of them are")
        for quality in sorted({n for a, b, _, n in self.above if a == b}):
            loop = sorted({a for a, b, _, n in self.above if a == b and n == quality})
            self.wrong.append(f"{', '.join(loop)}: each would have to be more {quality} than itself")
        for more, fewer, quality in self.not_above:
            if self.is_above(more, fewer, quality):
                self.wrong.append(f"{more} is more {self.grammar.name(Word(quality))} than {fewer}, but the text says it isn't")
        for name, known in self.known.items():
            meaning = known.plain()
            single = {p for word, _ in self.denied[name] if word.meaning.size() == 1 for p in word.meaning.has}
            if unusual := self.lang.surprises(meaning | Meaning(Counter(), frozenset(single - set(meaning.has)))):
                self.odd.append(f"{name} is usually {', '.join(unusual)}, but not here")

    def identity(self, statement):
        """Whether "Marie me" is settled. None if it isn't, or if a statement is about something else."""
        whole, other = self.grammar.someone(statement.head), self.grammar.someone(statement.describer)
        if not whole or not other:
            return None
        if self.root(whole[0]) == self.root(other[0]):
            return True
        pairs = {frozenset(map(self.root, pair)) for pair in self.apart}
        return False if frozenset((self.root(whole[0]), self.root(other[0]))) in pairs else None

    def holds(self, statement):
        """True or False if the text settles it, None if it doesn't."""
        parts = self.grammar.split(statement)
        if parts and parts[0] == "or":
            answers = [self.holds(p) for p in parts[1]]
            return True if True in answers else False if answers == [False, False] else None
        statement = self.grammar.same_order(statement)
        if statement in self.facts:
            return True
        opposite = statement.head if isinstance(statement, Joined) and statement.describer is NOT else Joined(NOT, statement)
        if opposite in self.facts:
            return False
        if parts or not (found := self.claims(statement)):
            return None
        name, start, every, says, denies, not_all, compared, phrases = found
        if (other := self.identity(statement)) is not None:
            return other
        known, denied = self.known[name].copy() if name in self.known else Known(self.lang, start), [w for w, _ in self.denied.get(name, [])]
        for kind, first in self.general.items():  # someone not mentioned yet is still one of their kind
            if name not in self.known and not self.lang.missing(start, first):
                known.add(self.known[kind].is_a, True)
                known.traits += self.known[kind].traits
                denied = denied + [w for w, _ in self.denied[kind]]
        yes = lambda word: known.says(word.meaning)

        def no(word):
            supposed = Known(self.lang)
            supposed.add(word.meaning)
            return bool(known.clash(word.meaning)) or any(supposed.says(w.meaning) for w in denied)

        answers = [True if yes(w) else False if no(w) else None for w in says]
        answers += [False if yes(w) else True if no(w) else None for w in denies]
        answers += [False if yes(w) else None for w in not_all]
        answers += [None if (name, p) not in self.phrases else self.phrases[name, p] == denial for p, denial in phrases]
        for more, fewer, quality, denial in compared:
            answer = True if self.is_above(more, fewer, quality) else False if self.is_above(fewer, more, quality) or (more, fewer, quality) in self.not_above else None
            answers.append(answer if not denial or answer is None else not answer)
        return False if False in answers else True if answers and all(answers) else None


def compile_text(grammar, path):
    """Read a text of 'English = words' lines, or just words. Returns the statements and the mistakes."""
    statements, mistakes, count = [], [], 0
    for where, line in lines(path):
        count += 1
        english, equals, text = line.partition("=")
        try:
            parsed = grammar.from_words(text if equals else english)
            if grammar.from_array(grammar.to_array(parsed)) != parsed:
                raise Problem("the array doesn't read back the same")
            statements += parsed
        except Problem as problem:
            mistakes.append(f"{where}: {problem}")
    return statements, mistakes, count


class Known:
    """What is known of one thing.

    What it is, such as a dog or a person, is one meaning: something can be
    several things at once, and they have to fit together. How it is described,
    such as old or hot, is kept apart: an old dog isn't a big one, though old is
    made of time and big.
    """

    def __init__(self, lang, is_a=None):
        self.lang, self.is_a, self.traits = lang, is_a or Meaning(Counter()), []

    def copy(self):
        new = Known(self.lang, self.is_a)
        new.traits = list(self.traits)
        return new

    def plain(self):
        """What it is, with the traits of a single particle, which leave no doubt what they describe."""
        out = self.is_a
        for trait in self.traits:
            if trait.size() == 1:
                out |= trait
        return out

    def clash(self, meaning, is_a=False):
        """What keeps it from also being this."""
        if is_a or meaning.has["matter"]:
            singles = [t for t in self.traits if t.size() == 1 or t.has["matter"]]
            found = [self.lang.clash(self.is_a | meaning), *(self.lang.clash(t | meaning) for t in singles)]
            others = [t for t in self.traits if t not in singles]
        else:
            found = [self.lang.clash(self.is_a | meaning)] if meaning.size() == 1 else [self.lang.disagree(self.is_a, meaning)]
            others = self.traits
        found += [self.lang.disagree(t, meaning) for t in others]
        return next(filter(None, found), [])

    def add(self, meaning, is_a=False):
        if is_a or meaning.has["matter"]:
            self.is_a |= meaning
        elif meaning not in self.traits:
            self.traits.append(meaning)

    def says(self, meaning):
        """Whether it follows that it's this."""
        if meaning in self.traits:
            return True
        if meaning.size() == 1 or meaning.has["matter"] or not self.is_a.has["matter"]:
            return not self.lang.missing(self.plain(), meaning)
        return any(t.size() > 1 and not self.lang.missing(t, meaning) for t in self.traits)


def likeness(a, b):
    """Shared particles out of all particles used: 0 is unrelated, 1 is identical."""
    return (a & b).size() / max(1, (a | b).size())


def count_uses(lang):
    return Counter(p for m in lang.words.values() for p in [*m.has, *m.lacks, *m.usual])


def check(lang):
    uses = count_uses(lang)
    print(f"{len(lang.words)} words from {len(lang.primes)} particles\n")

    same = defaultdict(list)
    for word, meaning in lang.words.items():
        same[meaning.key()].append(word)
    collisions = [words for words in same.values() if len(words) > 1]
    impossible = [w for w, m in lang.words.items() if lang.clash(m)]
    unused = [p for p in lang.primes if not uses[p] and p not in ROLES]
    rare = [p for p in lang.primes if 0 < uses[p] < 3]
    size = {w: max(int(n) for n in re.split("[/~]", lang.number(m))) for w, m in lang.words.items()}
    long = [w for w in size if size[w] >= GLYPHS]

    def report(title, items, fine):
        print(f"{title}: {len(items) or fine}")
        for item in items:
            print(f"  {item}")

    report("Collisions, different words with the same number", [" = ".join(w) + f"  ({lang.describe(lang.words[w[0]]).split('  (')[0]})" for w in collisions], "none")
    report("Impossible words, that contradict themselves", [f"{w}: {lang.describe(lang.words[w])}" for w in impossible], "none")
    report("Particles nothing uses", unused, "none")
    report("Particles used only once or twice", [f"{p} ({', '.join(w for w, m in lang.words.items() if p in m.has or p in m.lacks or p in m.usual)})" for p in rare], "none")

    grammar = Grammar(lang)
    statements, mistakes, count = compile_text(grammar, SENTENCES)
    report(f"Mistakes in the {count} test sentences", mistakes, "none")
    wrong, odd = grammar.judge(statements)
    report("Contradictions between them", wrong, "none")
    report("Surprises in them", odd, "none")

    print("\nMost used: " + ", ".join(f"{p} {n}" for p, n in uses.most_common(8)))
    print(f"Words that say what they aren't: {sum(bool(m.lacks) for m in lang.words.values())}")
    print(f"Words that say what they usually are: {sum(bool(m.usual) for m in lang.words.values())}")
    print(f"Every part fits in one glyph: {len(lang.words) - len(long)} of {len(lang.words)}")
    biggest = max(size, key=size.get)
    print(f"Biggest: {biggest}, {lang.number(lang.words[biggest])}")
    return 1 if collisions or impossible or unused or mistakes else 0


def show(lang, text):
    meaning = lang.read(text)
    print(lang.describe(meaning))
    for mark, side in (("", meaning.has), ("not", meaning.lacks), ("usually", meaning.usual)):
        for p in sorted(side, key=lang.primes.get):
            print(f"  {mark:7} {lang.primes[p]:>3} {p}: {lang.meanings[p]}")
    others = {w: m for w, m in lang.words.items() if m != meaning}
    kinds = [w for w, m in others.items() if not lang.missing(meaning, m)]
    below = [w for w, m in others.items() if meaning and not lang.missing(m, meaning)]
    near = sorted(others, key=lambda w: -likeness(meaning, others[w]))[:5]
    print("is a kind of: " + (", ".join(kinds) or "nothing else here"))
    print("kinds of it:  " + (", ".join(below) or "nothing else here"))
    print("most alike:   " + ", ".join(f"{w} {likeness(meaning, others[w]):.0%}" for w in near))


def is_kind(lang, a, b):
    x, y = lang.read(a), lang.read(b)
    known = Known(lang)
    known.add(x)
    if clash := known.clash(y):
        print(f"never: they disagree about {', '.join(clash)}")
        return 1
    if missing := lang.missing(x, y):
        if set(missing.has) <= x.usual and not missing.lacks and not missing.usual:
            print(f"usually: {a} is usually {', '.join(sorted(missing.has, key=lang.primes.get))}, but doesn't have to be")
        else:
            print(f"not always: {a} doesn't say {lang.spell(missing)}")
        return 1
    print(f"yes: {a} has everything {b} needs")
    return 0


def kinds(lang):
    claims = 0
    for word, meaning in lang.words.items():
        found = [w for w, m in lang.words.items() if w != word and w not in lang.primes and not lang.missing(meaning, m)]
        claims += len(found)
        if found:
            print(f"{word}: {', '.join(found)}")
    print(f"\n{claims} claims")


def share(lang, a, b):
    x, y = lang.read(a), lang.read(b)
    print(f"shared:    {lang.describe(x & y)}")
    print(f"only {a}: {lang.spell(x - y) if x - y else '-'}")
    print(f"only {b}: {lang.spell(y - x) if y - x else '-'}")


def mix(lang, *texts):
    total = Meaning(Counter())
    for text in texts:
        total |= lang.read(text)
    print(lang.describe(total))


def print_judgement(grammar, statements):
    wrong, odd = grammar.judge(statements)
    for problem in wrong:
        print(f"Contradiction: {problem}")
    for problem in odd:
        print(f"Surprising: {problem}")
    return wrong, odd


def write(lang, *words):
    grammar = Grammar(lang)
    statements = grammar.from_words(" ".join(words))
    print(grammar.to_array(statements))
    print_judgement(grammar, statements)


def read(lang, *numbers):
    text = " ".join(numbers)
    if not re.fullmatch(r"[\[\](),\s\d-]+", text):
        raise Problem("an array holds only whole numbers, like [0, 2, 3, -5]")
    grammar = Grammar(lang)
    statements = grammar.from_array([int(n) for n in re.findall(r"-?\d+", text)])
    for statement in statements:
        print(grammar.to_words(statement))
        print("\n".join(grammar.tree(statement, 1)))
    print_judgement(grammar, statements)


def load_pen_lines(lang):
    try:
        found = script.load_lines()
    except (OSError, ValueError) as problem:
        raise Problem(str(problem)) from None
    if missing := [p for p in lang.primes if p not in found]:
        raise Problem(f"no line yet for {', '.join(missing)}: run lang.py lines")
    return found


def laid_out(grammar, statement):
    """A statement as cells to draw in a row, and the groups that hold them together."""
    cells, groups = [], []

    def cell(word):
        return ("not",) if word is NOT else ("word", word.meaning.has, word.meaning.lacks, word.meaning.usual, word.number)

    def visit(node, grouped):
        first, inside = len(cells), 0
        describers, head = unroll(node)
        named = len(describers) > 0 and grammar.kind(describers[-1]) == "the" and isinstance(head, Word) and head.number is None and not set(head.meaning.has) - set(ROLES) and not head.meaning.lacks and not head.meaning.usual
        for d in describers[:-1] if named else describers:
            if isinstance(d, Joined):
                inside = max(inside, visit(d, True))
            else:
                cells.append(cell(d))
        if named:  # a name: only its number, and its role if it has one
            cells.append(("name", describers[-1].number))
        if not named or head.meaning:
            cells.append(cell(head))
        if not grouped or len(cells) - first < 2:
            return inside
        groups.append((first, len(cells) - 1, inside))
        return inside + 1

    visit(statement, False)
    return cells, groups


def draw(lang, words, path=None):
    grammar, found = Grammar(lang), load_pen_lines(lang)
    if words.endswith(".txt"):
        passages, title = [], ""
        source = Path(words)
        if not source.exists():
            raise Problem(f"can't read {words}")
        first = source.read_text().splitlines()[:1]
        title = first[0].lstrip("# ") if first and first[0].startswith("#") else ""
        for where, line in lines(source):
            english, equals, text = line.partition("=")
            try:
                passages.append((english.strip() if equals else "", [laid_out(grammar, s) for s in grammar.from_words(text if equals else english)]))
            except Problem as problem:
                raise Problem(f"{where}: {problem}") from None
        path = path or str(source.with_suffix(".svg"))
    else:
        title, path = "", path or "words.svg"
        passages = [("", [laid_out(grammar, s) for s in grammar.from_words(words)])]
    Path(path).write_text(script.page(found, title, passages))
    print(f"wrote {path}")


def draw_lines(lang):
    try:
        found = script.load_lines()
    except (OSError, ValueError) as problem:
        raise Problem(str(problem)) from None
    for particle in lang.primes:
        if particle not in found:
            if not (line := script.free_line(list(found.values()))):
                raise Problem(f"there is no line left for {particle}")
            found[particle] = line
            with script.TABLE.open("a") as table:
                table.write(f"{particle} {line[0][0]}{line[0][1]} {line[1][0]}{line[1][1]}\n")
            print(f"gave {particle} a line")
    (HERE / "lines.svg").write_text(script.chart(found, sorted(lang.primes.items(), key=lambda p: p[1])))
    print("wrote lines.svg")


def compile_file(lang, path):
    grammar = Grammar(lang)
    try:
        statements, mistakes, count = compile_text(grammar, Path(path))
    except OSError as problem:
        raise Problem(f"can't read {path}: {problem.strerror}") from None
    for mistake in mistakes:
        print(f"Mistake: {mistake}")
    wrong, odd = print_judgement(grammar, statements)
    print(f"{count} sentences, {len(mistakes)} mistakes, {len(wrong)} contradictions, {len(odd)} surprises")
    return 1 if mistakes or wrong else 0


def renumber(lang):
    uses = count_uses(lang)
    pool = sorted(lang.primes.values())
    order = sorted(lang.primes, key=lambda p: -uses[p])
    new = dict(zip(order, pool))
    text = PARTICLES.read_text().splitlines()
    slots = [i for i, line in enumerate(text) if re.match(r"\s*\d+\s+\S+\s*:", line)]
    entries = {re.match(r"\s*\d+\s+(\S+)", text[i])[1]: re.sub(r"^\s*\d+", "", text[i]) for i in slots}
    for i, name in zip(slots, order):
        text[i] = f"{new[name]}{entries[name]}"
    PARTICLES.write_text("\n".join(text) + "\n")
    print(f"changed {sum(new[p] != lang.primes[p] for p in order)} of {len(order)} numbers")


COMMANDS = {"show": (show, 1, 1), "is": (is_kind, 2, 2), "kinds": (kinds, 0, 0), "share": (share, 2, 2), "mix": (mix, 2, None), "write": (write, 1, None), "read": (read, 1, None), "compile": (compile_file, 1, 1), "draw": (draw, 1, 2), "lines": (draw_lines, 0, 0), "renumber": (renumber, 0, 0)}


def main(args):
    if not args:
        return check(Language())
    command, least, most = COMMANDS.get(args[0], (None, 0, 0))
    count = len(args) - 1
    if not command or count < least or (most is not None and count > most):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    return command(Language(), *args[1:]) or 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Problem as problem:
        print(f"Problem: {problem}", file=sys.stderr)
        sys.exit(2)
