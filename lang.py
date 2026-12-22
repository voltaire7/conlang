#!/usr/bin/env python3
"""Words as pairs of prime products: what a thing is, over what it isn't.

Night is time that isn't light, so it is 37/47.

  lang.py                    check every word for problems
  lang.py show WORD|NUMBER   take a word or number apart (30 or 37/47)
  lang.py is WORD WORD       is the first a kind of the second? yes, never, or not always
  lang.py kinds              list every 'is a kind of' the numbers claim, to judge by eye
  lang.py share WORD WORD    what do two words have in common?
  lang.py mix WORD WORD...   put words together
  lang.py write "eat me fish"   turn words into an array
  lang.py read "[...]"       turn an array back into words
  lang.py compile FILE       check a text for mistakes and contradictions
  lang.py renumber           give the most used particles the smallest primes
"""
import re
import sys
from collections import Counter, defaultdict
from math import prod
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
PARTICLES = HERE / "particles.txt"
WORDS = HERE / "words.txt"
RELATIONS = HERE / "relations.txt"
SENTENCES = HERE / "sentences.txt"
GLYPHS = 8192  # accelerando-8192 can show 0 to 8191 with a single glyph


class Problem(Exception):
    pass


class Meaning(NamedTuple):
    """The particles a thing has, and the particles it can't have."""

    has: Counter
    lacks: frozenset = frozenset()

    def __or__(self, other):
        return Meaning(self.has | other.has, self.lacks | other.lacks)

    def __and__(self, other):
        return Meaning(self.has & other.has, self.lacks & other.lacks)

    def __sub__(self, other):
        return Meaning(self.has - other.has, self.lacks - other.lacks)

    def __bool__(self):
        return bool(self.has or self.lacks)

    def size(self):
        return self.has.total() + len(self.lacks)

    def key(self):
        return frozenset(self.has.items()), self.lacks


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
    total = Meaning(Counter(p for p in parts if p in primes), frozenset(p[1:] for p in parts if p[0] == "-"))
    for part in parts:
        if part not in primes and part[0] != "-":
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
            if part.startswith("-") and part[1:] not in primes:
                raise Problem(f"{where}: only a particle can be negated, not '{part[1:]}'")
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
        return f"{has}/{lacks}" if lacks > 1 else str(has)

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
        if match := re.fullmatch(r"(\d+)(?:/(\d+))?", text):
            has, lacks = int(match[1]), int(match[2] or 1)
            if not has or not lacks:
                raise Problem("0 is the impossible: it has every particle and lacks it too")
            return Meaning(self.factor(has), frozenset(self.factor(lacks)))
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
        return " × ".join(has + lacks) or "something"

    def describe(self, meaning):
        if clash := self.clash(meaning):
            return f"0 = impossible ({', '.join(f'both {p} and not {p}' for p in clash)})"
        names = self.names(meaning)
        return f"{self.number(meaning)} = {self.spell(meaning)}" + (f"  ({', '.join(names)})" if names else "")

    def missing(self, a, b):
        """What a would still need to be a kind of b."""
        return Meaning(b.has - a.has, b.lacks - self.lacks(a))


# ---- Grammar ----


class Relation(NamedTuple):
    name: str
    roles: list  # (name, "thing" or "statement" or "either" or "number")
    makes: str = "statement"


class Phrase(NamedTuple):
    relation: Relation
    args: list


NOT = Relation("not", [("statement", "statement")])


def load_relations(lang):
    """Relations by the meaning of their word, so an array can be read without names."""
    found = {}
    for where, line in lines(RELATIONS):
        match = re.fullmatch(r"(\S+)\s*(?:>\s*(thing))?\s*:\s*(.+)", line)
        if not match:
            raise Problem(f"{where}: expected 'name : role, role'")
        name, makes = match[1], match[2] or "statement"
        roles = [r.strip() for r in match[3].split(",")]
        kinds = {"!": "statement", "?": "either", "*": "number"}
        if any(r.endswith("*") for r in roles[1:]):
            raise Problem(f"{where}: a plain number has to be the first role")
        try:
            key = lang.read(name).key()
        except Problem as problem:
            raise Problem(f"{where}: {problem}") from None
        if key in found:
            raise Problem(f"{where}: '{name}' is listed twice")
        found[key] = Relation(name, [(r.rstrip("!?*"), kinds.get(r[-1], "thing")) for r in roles], makes)
    return found


class Grammar:
    """Sentences as flat arrays. Tokens are NOT, the Meaning of one word, or a plain number."""

    def __init__(self, lang):
        self.lang = lang
        self.relations = load_relations(lang)

    def wants_number(self, tokens):
        """After a word like 'count', the next integer is just a number."""
        relation = self.relations.get(tokens[-1].key()) if tokens and isinstance(tokens[-1], Meaning) else None
        return bool(relation) and relation.roles[0][1] == "number"

    def tokens_from_words(self, text):
        tokens = []
        for word in text.split():
            if word == "not":
                tokens.append(NOT)
                continue
            if word.isdecimal():
                tokens.append(int(word))
                continue
            parts = word.split("*")
            for part in parts:
                if part.startswith("-") and part[1:] not in self.lang.primes:
                    raise Problem(f"only a particle can be negated, not '{part[1:]}'")
            meaning = Meaning(Counter()) if word == "something" else combine(parts, self.lang.primes, self.lang.read)
            if clash := self.lang.clash(meaning):
                raise Problem(f"'{word}' is impossible: it both has and lacks {', '.join(clash)}")
            tokens.append(meaning)
        return tokens

    def tokens_from_array(self, numbers):
        tokens, open_word = [], False  # open_word: the last token can still take a negative
        for n in numbers:
            if n >= 0 and self.wants_number(tokens):
                tokens.append(n)
                open_word = False
                continue
            if n == 0:
                raise Problem("0 is the impossible, so it can only be said as a plain number")
            if n == -1:
                tokens.append(NOT)
                open_word = False
            elif n > 0:
                tokens.append(Meaning(self.lang.factor(n)))
                open_word = True
            elif not open_word:
                raise Problem(f"{n} says what a word isn't, but there's no word before it")
            else:
                tokens[-1] = Meaning(tokens[-1].has, frozenset(self.lang.factor(-n)))
                open_word = False
                if clash := self.lang.clash(tokens[-1]):
                    raise Problem(f"{n} contradicts the word before it about {', '.join(clash)}")
        return tokens

    def array(self, tokens):
        numbers = []
        for token in tokens:
            if token is NOT:
                numbers.append(-1)
                continue
            if isinstance(token, int):
                numbers.append(token)
                continue
            has, _, lacks = self.lang.number(token).partition("/")
            numbers += [int(has)] + ([-int(lacks)] if lacks else [])
        return numbers

    def parse(self, tokens):
        """Split a flat run of tokens into statements. There is only ever one way to do it."""
        rest, statements = list(tokens), []

        def take(wanted, asker):
            if not rest:
                raise Problem(f"{asker}, but the sentence ends there")
            token = rest.pop(0)
            relation = token if token is NOT else self.relations.get(token.key()) if isinstance(token, Meaning) else None
            kind = "number" if isinstance(token, int) else relation.makes if relation else "thing"
            if wanted != kind and not (wanted == "either" and kind != "number"):
                raise Problem(f"{asker}, but '{relation.name if relation else self.name(token)}' is a {kind}")
            if not relation:
                return token
            return Phrase(relation, [take(k, f"'{relation.name}' needs a {k if k != 'either' else 'thing or statement'} for '{role}'") for role, k in relation.roles])

        while rest:
            statements.append(take("statement", "a sentence starts with a statement"))
        return statements

    def name(self, meaning):
        """A short way to write a thing: the closest words, times whatever they leave out."""
        if isinstance(meaning, int):
            return str(meaning)
        if not meaning:
            return "something"
        inside = [(w, m) for w, m in self.lang.words.items() if m.has <= meaning.has and m.lacks <= meaning.lacks]
        extra, parts = meaning, []
        while inside:
            word, best = max(inside, key=lambda pair: ((pair[1] & extra).size(), -pair[1].size()))
            if parts and (best & extra).size() < 2 or not best & extra:
                break
            parts.append(word)
            extra = extra - best
        order = self.lang.primes.get
        parts += sorted(extra.has.elements(), key=order) + [f"-{p}" for p in sorted(extra.lacks, key=order)]
        if combine(parts, self.lang.primes, self.lang.read) != meaning:
            parts = sorted(meaning.has.elements(), key=order) + [f"-{p}" for p in sorted(meaning.lacks, key=order)]
        return "*".join(parts)

    def line(self, node):
        if isinstance(node, Phrase):
            return f"{node.relation.name}({', '.join(map(self.line, node.args))})"
        return self.name(node)

    def tree(self, node, role="", depth=0):
        label = f"{role}: " if role else ""
        if not isinstance(node, Phrase):
            return [f"{'  ' * depth}{label}{self.name(node)}"]
        out = [f"{'  ' * depth}{label}{node.relation.name}"]
        for (name, _), arg in zip(node.relation.roles, node.args):
            out += self.tree(arg, name, depth + 1)
        return out

    def thing(self, node):
        """Who or what a node is about, and the meaning it starts with. Statements are about nothing."""
        if isinstance(node, Meaning):
            return self.name(node), node
        if isinstance(node, Phrase) and node.relation.makes == "thing":
            _, meaning = self.thing(next(a for a, (_, kind) in zip(node.args, node.relation.roles) if kind == "thing"))
            return self.line(node), meaning
        return None

    def contradictions(self, statements):
        """What a text claims about things, as far as 'is' goes. What holds for a kind holds for each of its things."""
        claims, denials, general, found = [], [], {}, []

        def visit(node):
            if node.relation.name == "and":
                for arg in node.args:
                    visit(arg)
            elif node.relation.name == "is":
                claims.append(node)
            elif node.relation is NOT and node.args[0].relation.name == "is":
                denials.append(node)

        for statement in statements:
            visit(statement)

        known = {}  # name: everything the text says about it so far

        def learn(node):
            subject, kind = map(self.thing, node.args)
            if not subject or not kind:
                return None
            name, start = subject
            before = known.setdefault(name, start)
            if clash := self.lang.clash(before | kind[1]):
                return f"{self.line(node)}: that can't be, because of {', '.join(clash)}"
            known[name] = before | kind[1]
            if isinstance(node.args[0], Meaning):
                general[name] = start
            return None

        found += filter(None, map(learn, claims))
        for node in denials:
            subject = self.thing(node.args[0].args[0])
            if subject:
                known.setdefault(*subject)
        settled = False
        while not settled:  # pass general claims down until nothing new is learned
            settled = True
            for name, meaning in list(known.items()):
                for kind, start in general.items():
                    if kind == name or self.lang.missing(meaning, start) or not self.lang.missing(meaning, known[kind]):
                        continue
                    if clash := self.lang.clash(meaning | known[kind]):
                        problem = f"{name} can't be what the text says of every {kind}, because of {', '.join(clash)}"
                        if problem not in found:
                            found.append(problem)
                        continue
                    meaning = known[name] = meaning | known[kind]
                    settled = False
        for node in denials:
            subject, kind = map(self.thing, node.args[0].args)
            if subject and kind and not self.lang.missing(known[subject[0]], kind[1]):
                found.append(f"{self.line(node)}: but it is")
        return found


def compile_text(grammar, path):
    """Read a text of 'English = words' lines, or just words. Returns the statements and the mistakes."""
    statements, mistakes, count = [], [], 0
    for where, line in lines(path):
        count += 1
        english, equals, text = line.partition("=")
        try:
            tokens = grammar.tokens_from_words(text if equals else english)
            parsed = grammar.parse(tokens)
            if grammar.parse(grammar.tokens_from_array(grammar.array(tokens))) != parsed:
                raise Problem("the array doesn't read back the same")
            statements += parsed
        except Problem as problem:
            mistakes.append(f"{where}: {problem}")
    return statements, mistakes, count


def likeness(a, b):
    """Shared particles out of all particles used: 0 is unrelated, 1 is identical."""
    return (a & b).size() / max(1, (a | b).size())


def count_uses(lang):
    return Counter(p for m in lang.words.values() for p in [*m.has, *m.lacks])


def check(lang):
    uses = count_uses(lang)
    print(f"{len(lang.words)} words from {len(lang.primes)} particles\n")

    same = defaultdict(list)
    for word, meaning in lang.words.items():
        same[meaning.key()].append(word)
    collisions = [words for words in same.values() if len(words) > 1]
    impossible = [w for w, m in lang.words.items() if lang.clash(m)]
    unused = [p for p in lang.primes if not uses[p]]
    rare = [p for p in lang.primes if 0 < uses[p] < 3]
    size = {w: max(int(n) for n in lang.number(m).split("/")) for w, m in lang.words.items()}
    long = [w for w in size if size[w] >= GLYPHS]

    def report(title, items, fine):
        print(f"{title}: {len(items) or fine}")
        for item in items:
            print(f"  {item}")

    report("Collisions, different words with the same number", [" = ".join(w) + f"  ({lang.describe(lang.words[w[0]]).split('  (')[0]})" for w in collisions], "none")
    report("Impossible words, that contradict themselves", [f"{w}: {lang.describe(lang.words[w])}" for w in impossible], "none")
    report("Particles nothing uses", unused, "none")
    report("Particles used only once or twice", [f"{p} ({', '.join(w for w, m in lang.words.items() if p in m.has or p in m.lacks)})" for p in rare], "none")

    grammar = Grammar(lang)
    statements, mistakes, count = compile_text(grammar, SENTENCES)
    report(f"Mistakes in the {count} test sentences", mistakes, "none")
    report("Contradictions between them", grammar.contradictions(statements), "none")

    print("\nMost used: " + ", ".join(f"{p} {n}" for p, n in uses.most_common(8)))
    print(f"Words that say what they aren't: {sum(bool(m.lacks) for m in lang.words.values())}")
    print(f"Both halves fit in one glyph: {len(lang.words) - len(long)} of {len(lang.words)}")
    biggest = max(size, key=size.get)
    print(f"Biggest: {biggest}, {lang.number(lang.words[biggest])}")
    return 1 if collisions or impossible or unused or mistakes else 0


def show(lang, text):
    meaning = lang.read(text)
    print(lang.describe(meaning))
    for mark, side in (("  ", meaning.has), ("not", meaning.lacks)):
        for p in sorted(side, key=lang.primes.get):
            print(f"  {mark:3} {lang.primes[p]:>3} {p}: {lang.meanings[p]}")
    others = {w: m for w, m in lang.words.items() if m != meaning}
    kinds = [w for w, m in others.items() if not lang.missing(meaning, m)]
    below = [w for w, m in others.items() if meaning and not lang.missing(m, meaning)]
    near = sorted(others, key=lambda w: -likeness(meaning, others[w]))[:5]
    print("is a kind of: " + (", ".join(kinds) or "nothing else here"))
    print("kinds of it:  " + (", ".join(below) or "nothing else here"))
    print("most alike:   " + ", ".join(f"{w} {likeness(meaning, others[w]):.0%}" for w in near))


def is_kind(lang, a, b):
    x, y = lang.read(a), lang.read(b)
    if clash := lang.clash(x | y):
        print(f"never: they disagree about {', '.join(clash)}")
        return 1
    if missing := lang.missing(x, y):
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


def write(lang, *words):
    grammar = Grammar(lang)
    tokens = grammar.tokens_from_words(" ".join(words))
    statements = grammar.parse(tokens)
    print(grammar.array(tokens))
    for statement in statements:
        print(grammar.line(statement))
    for problem in grammar.contradictions(statements):
        print(f"Warning: {problem}")


def read(lang, *numbers):
    text = " ".join(numbers)
    if not re.fullmatch(r"[\[\](),\s\d-]+", text):
        raise Problem("an array holds only whole numbers, like [2, 3, -5]")
    grammar = Grammar(lang)
    statements = grammar.parse(grammar.tokens_from_array([int(n) for n in re.findall(r"-?\d+", text)]))
    for statement in statements:
        print("\n".join(grammar.tree(statement)))
    for problem in grammar.contradictions(statements):
        print(f"Warning: {problem}")


def compile_file(lang, path):
    grammar = Grammar(lang)
    try:
        statements, mistakes, count = compile_text(grammar, Path(path))
    except OSError as problem:
        raise Problem(f"can't read {path}: {problem.strerror}") from None
    warnings = grammar.contradictions(statements)
    for mistake in mistakes:
        print(f"Mistake: {mistake}")
    for warning in warnings:
        print(f"Contradiction: {warning}")
    print(f"{count} sentences, {len(mistakes)} mistakes, {len(warnings)} contradictions")
    return 1 if mistakes or warnings else 0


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


COMMANDS = {"show": (show, 1, 1), "is": (is_kind, 2, 2), "kinds": (kinds, 0, 0), "share": (share, 2, 2), "mix": (mix, 2, None), "write": (write, 1, None), "read": (read, 1, None), "compile": (compile_file, 1, 1), "renumber": (renumber, 0, 0)}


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
