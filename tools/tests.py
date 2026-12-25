#!/usr/bin/env python3
"""Checks that the language still works after a change.

  tests.py           run everything, in a few seconds

The first half is about Latis, and the second about its first version, in first-version/.
"""
import random
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.dom.minidom import parseString

import axioms
import contradictions
import glyphs
import lines
import say
import sounds
import translate

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "first-version"))
import atoms  # noqa: E402
import lang  # noqa: E402
import script  # noqa: E402


# ---- Latis ----

BROKEN = [  # shapes that break one rule each
    ("doesn't have 3 to 8 lines", "1-5 5-9"), ("doesn't fill the grid", "1-2 2-3 3-6"), ("has more than 3 lines at a point", "2-5 5-8 4-5 5-6"), ("isn't joined up", "1-2 2-3 7-8"), ("has lines that cross", "1-5 2-4 5-9 4-7"),
]
SAID = [  # what the lines of a sentence say
    ("dog eat meat", "Something goes into the dog, goes on and is in the meat."),
    ("wolf", "Something goes into it and goes on."),
    ("mother", "Something comes out of it and goes on."),
    ("child", "It comes out of something that goes on."),
    ("prey", "It goes into something that goes on."),
    ("fire burn wood", "Something goes into the wood and is in the fire."),
]
TURNS = [("wolf", "mother", "child", "prey"), ("big", "small", None, None), ("alive", "dead", None, None), ("father", None, None, "son"), ("give", None, None, "take"), ("make", None, None, "break"), ("sell", None, None, "buy"), ("find", None, None, "lose")]  # mirrored, upside down, both
WRONG = [  # steps that no proof may take
    ("one one", "one"), ("one one", "4"), ("two", "one"), ("one", "one one"), ("across along", "along across"), ("less less", "more"), ("dog", "wolf"), ("heat", "colder"), ("near", "heat"),
]
CLASHES = [  # part of what is said about it, or None
    ("The house is big. The house is small.", "big and small"),
    ("The dead man is alive.", "dead and alive"),
    ("She loves him. She doesn't love him.", "isn’t"),
    ("The dog is bigger than the cat. The cat is bigger than the horse. The horse is bigger than the dog.", "circle"),
    ("The soup is hot. The soup is cold.", "hot and cold"),
    ("The man was hungry. He ate. He was full.", None),
    ("The dog is old. The cat is young.", None),
    ("The rich man is old.", None),
    ("The dog is bigger than the cat. The dog is older than the cat.", None),
    ("The ice heats the fire. The fire is hotter than the ice.", "heat"),
    ("The tea is as hot as the milk. The milk is hotter than the tea.", "at once"),
    ("The fire heats the water. The water is colder than the fire.", None),
    ("The milk is colder than the tea. The tea is hotter than the milk.", None),
    ("The car is faster than light.", "light"),
    ("Light is slower than the car.", "light"),
    ("Light is faster than the car.", None),
    ("The car is slower than light.", None),
    ("The dog is faster than the cat. The cat is faster than the dog.", "at once"),
]
WRITTEN = [  # what each rule of the grammar gives
    ("The old man sleeps.", "old man sleep"),
    ("My mother is old.", "I have mother old"),
    ("She lost her key.", "woman lose key belong self"),
    ("The man moves the stone.", "man make stone movement"),
    ("He opened the door.", "man make door open"),
    ("The man was bitten by the dog.", "dog bite man"),
    ("I eat the bread that you made.", "I eat bread / you make bread"),
    ("The dog is older than the cat.", "dog old more cat"),
    ("The dog is less old than the cat.", "dog old less cat"),
    ("Three dogs sleep.", "two one dog sleep"),
    ("The king said: \"I am cold.\"", "king say I cold"),
    ("Yesterday I slept.", "yesterday in I sleep"),
    ("The dog that bit the man ran away.", "bite man by> dog escape"),
    ("The man who has a dog slept.", "dog belong man sleep"),
    ("He gave the waiter a book.", "man give serve restaurant by> someone have book"),
    ("Lena is older than Tom.", "Lena called old more Tom called"),
    ("A man called Wolf lived here.", "wolf called man home stay in> this place"),
    ("The king gave the woman a book.", "king give woman have book"),
]
GRAMMAR = [  # what the translator says is wrong with the English, and what it should be
    ("I am red. You am blue.", [("You am", "You are")]),
    ("I am red. You are blue.", []),
    ("He have a dog. They is happy.", [("He have", "He has"), ("They is", "They are")]),
    ("She don't like it.", [("She don't", "She doesn't")]),
    ("The dogs runs. The dog run.", [("runs", "run"), ("run", "runs")]),
    ("The dogs in the garden is loud.", [("is", "are")]),
    ("The man who live here is old.", [("live", "lives")]),
    ("My brother and I am tired.", [("am", "are")]),
    ("Is you happy? What do he want?", [("Is you", "Are you"), ("do he", "does he")]),
    ("If I were you, I would go.", []),
    ("Ten years is a long time. The police are here.", []),
    ("He can run. He had a dog. Did she see him?", []),
    ("Neither of them is here. Let him have it.", []),
]


class Failures(list):
    def expect(self, ok, message):
        if not ok:
            self.append(message)


# Who does it, what they do, and whom they do it to: the same glyph, turned by a quarter each time.
TRIPLES = [row.split() for row in ("teacher teach student", "doctor heal sick", "king rule-over slave", "fire burn wood", "soldier fight enemy", "mouth tell ear", "pen write paper")]


def test_glyphs(failures):
    """The shapes, and turning them."""
    for problem, code in BROKEN:
        failures.expect(any(wrong.startswith(problem) for wrong in glyphs.broken(glyphs.shape_of(code))), f"glyphs: {code} should be refused because it {problem}")
    allowed = set(glyphs.shapes())
    failures.expect(len(allowed) == 12098, f"glyphs: the rules allow {len(allowed)} shapes, and not 12,098")
    for shape in allowed:
        failures.expect(glyphs.mirror(shape) in allowed and glyphs.over(shape) in allowed, f"glyphs: {glyphs.code_of(shape)} breaks a rule when it's turned")
    return len(allowed)


def test_meanings(failures):
    """No two shapes claim the same: what each says, with every thing known by its place."""
    seen, signs = {}, glyphs.signs()
    for shape in glyphs.shapes():
        claims = frozenset(map(lines.claim, shape))
        failures.expect(seen.setdefault(claims, shape) == shape, f"lines: {glyphs.code_of(shape)} says the same as another shape")
        failures.expect(lines.tell([shape]) != [], f"lines: {glyphs.code_of(shape)} says nothing")
    for text, said in SAID:
        got = " ".join(glyphs.told(text.split()))
        failures.expect(said in got, f"lines: '{text}' should say '{said}', and not '{got}'")
    for name, *images in TURNS:
        got = signs.images(name)
        for how, image in zip(("mirrored", "upside down", "both"), images):
            failures.expect(image is None or got.get(how) == image, f"lines: {name} should be {image} when it's {how}")
    for name, other in (("give", "make"), ("make", "take"), ("take", "break"), ("break", "give"), ("less", "one"), ("yardstick", "still"), *((one, two) for row in TRIPLES for one, two in zip(row, row[1:]))):
        failures.expect(signs.shape[other] == glyphs.quarter(signs.shape[name]), f"lines: {name} should be {other} after a quarter turn")
    for shape in glyphs.shapes():  # only turned words can be signs of mathematics: what runs through them stands upright
        if glyphs.shape_of("2-5 5-8") <= shape and len(shape) == 4:
            failures.expect(glyphs.shape_of("4-5 5-6") <= glyphs.quarter(shape), f"lines: {glyphs.code_of(shape)} isn't a word when it's turned")
    for name in contradictions.EXCHANGES:
        failures.expect(glyphs.mirror(signs.shape[name]) == signs.shape[name], f"lines: {name} should be its own mirror image")
    failures.expect(glyphs.over(signs.shape["heat"]) == signs.shape["attract"], "lines: heat should be attract, upside down")
    pages = dict(glyphs.texts())
    page, turned = ([signs.shapes(row) for row, _ in pages[title]] for title in ("A page that turns", "The page, turned"))
    failures.expect([[glyphs.mirror(glyphs.over(shape)) for shape in reversed(row)] for row in reversed(page)] == turned, "texts: the page that turns doesn't turn into the other one")
    return len(seen) + len(SAID) + len(TURNS)


def test_proofs(failures):
    """Every theorem holds, wrong steps are refused, and sums come out right."""
    for name, _, steps in axioms.proved():
        failures.expect(not isinstance(steps, glyphs.Problem), f"axioms: {name}: {steps}")
    for above, below in WRONG:
        try:
            axioms.chain([above, below])
            failures.append(f"axioms: '{below}' shouldn't follow from '{above}'")
        except glyphs.Problem:
            pass
    sums = [(a, b) for a in range(1, 20) for b in range(1, 20)]
    for a, b in sums:
        rows, _, right = axioms.prove(f"{a} + {b} = {a + b}")
        failures.expect(right and sum(axioms.NUMBER[sign] for sign in rows[-1].split()) == a + b, f"axioms: {a} + {b} comes out as {rows[-1]}")
    for a, b in ((2, 3), (4, 2), (3, 3), (1, 5)):
        rows, _, _ = axioms.prove(f"{a} * {b} = {a * b}")
        failures.expect(sum(axioms.NUMBER.get(sign, 0) for sign in rows[-1].split()) == a * b, f"axioms: {a} * {b} comes out as {rows[-1]}")
    ones = axioms.run("busy beaver")[-1].split().count("one")
    failures.expect(ones == 6, f"machines: the busy beaver writes {ones} ones, and not 6")
    failures.expect(axioms.run("one more")[-1].split()[2:5] == ["zero", "zero", "one"], "machines: 3 and one more should be 4")
    return len(axioms.theorems()) + len(WRONG) + len(sums) + 6


def test_contradictions(failures):
    for text, part in CLASHES:
        said, found = [row for _, some in translate.translate(text) for row in some], ""
        found = " ".join(why for _, _, why in contradictions.find(said))
        failures.expect(part in found if part else not found, f"contradictions: '{text}': expected {part}, got '{found}'")
    return len(CLASHES)


def test_grammar(failures):
    writer = say.Say()
    for english, latis in WRITTEN:
        got = translate.written(english, writer)
        failures.expect(got == latis, f"say: '{english}' should be '{latis}', and not '{got}'")
    for text, wrong in GRAMMAR:
        writer.text(text)
        got = [(a, b) for _, a, b in writer.it.mistakes]
        failures.expect(got == wrong, f"english: '{text}': expected {wrong}, got {got}")
    return len(WRITTEN) + len(GRAMMAR)


def test_sounds(failures):
    """Every sign comes back from its sound, and the website's recording has the same sounds."""
    failures.extend(f"sounds: {wrong}" for wrong in sounds.check())
    voice = sounds.Sounds()
    for name in ("Lena", "Tom", "Marie", "Rex", "Anna"):
        failures.expect(sounds.named(name) not in glyphs.signs().name and sounds.named(name) != sounds.named(name + "2"), f"sounds: {name} should get a glyph without a word, and a second one if that's taken")
    for name, row in ((name, row) for name in glyphs.signs().phrase for row in glyphs.signs().rows(name)):
        failures.expect(voice.hear(" ".join(map("".join, voice.say(row)))) == list(row), f"sounds: '{name}' doesn't come back")
    return len(glyphs.signs().shape) + len(glyphs.signs().phrase)


def test_website(failures):
    """The translator in the browser has every file it needs, and says the same as this one."""
    with tempfile.TemporaryDirectory() as folder:
        with zipfile.ZipFile(glyphs.HERE / "docs/latis.zip") as packed:
            packed.extractall(folder)
        said = [subprocess.run([sys.executable, "tools/translate.py", "She ran out of paper. Two plus two is four."], cwd=where, capture_output=True, text=True).stdout for where in (folder, glyphs.HERE)]
    failures.expect(said[0] and said[0] == said[1], "docs/latis.zip doesn't work or is out of date: run tools/website.py")
    return 1


def test_readme(failures):
    """What the README says about glyphs and sentences is so."""
    readme = (glyphs.HERE / "README.md").read_text()
    run = lambda *args: subprocess.run([sys.executable, *args], cwd=glyphs.HERE, capture_output=True, text=True)
    arrays = re.findall(r"\| `([^`]+)` \| `(\[[^`]+\])`", readme)
    for words, array in arrays:
        failures.expect(run("first-version/lang.py", "write", words).stdout.splitlines()[:1] == [array], f"README.md: the array for '{words}' is out of date")
    rows = re.findall(r"^\| \*([a-z>→← 0-9-]+)\* \| [^|]+ \| ([^|]+) \|$", readme, re.M)
    for row, said in rows:
        got = " ".join(glyphs.told(glyphs.unwritten(row)))
        failures.expect(said.strip() == got, f"README.md: the lines of '{row}' say '{got}'")
    return len(arrays) + len(rows)


# ---- The first version ----

CASES = {
    "descriptions": [
        ("clash", "man me", "woman me"),
        ("clash", "big the 1 dog", "small the 1 dog"),
        ("clash", "hot me", "cold me"),
        ("clash", "happy me", "sad me"),
        ("clash", "old Rex", "new Rex"),
        ("clash", "day the 1 night"),
        ("clash", "hard the 1 water"),
        ("clash", "-alive the 1 tree"),
        ("fine", "big the 1 dog", "small the 2 dog"),
    ],
    "descriptions don't leak into each other": [
        ("fine", "old the 1 dog", "small the 1 dog"),
        ("fine", "hot the 1 dog", "slow the 1 dog"),
        ("fine", "sad the 1 dog", "good the 1 dog"),
        ("fine", "hungry the 1 dog", "fast the 1 dog"),
        ("fine", "hungry me", "(not tired) me"),
    ],
    "usually": [
        ("odd", "bad the 1 dog"),
        ("odd", "small the 1 mountain"),
        ("odd", "-alive the 1 dog"),
        ("odd", "usually up all bird", "(not up) the 1 bird"),
        ("fine", "star the 1 sun"),
    ],
    "all, none and not all": [
        ("clash", "(not big) all bird", "big the 1 bird"),
        ("clash", "big all bird", "not big all bird"),
        ("clash", "(not old) all dog", "old the 1 dog"),
        ("clash", "old all animal", "new the 1 dog"),
        ("clash", "up all bird", "(not up) the 1 bird"),
        ("fine", "not big all bird", "big the 1 bird"),
    ],
    "names": [
        ("clash", "man Marie"),
        ("clash", "Marie me", "man me"),
        ("clash", "tired me", "Marie me", "(not tired) Marie"),
        ("clash", "Marie Rex"),
        ("clash", "good all person", "bad Marie"),
        ("clash", "Marie me", "(not Marie) me"),
        ("clash", "(not dog) Rex"),
        ("fine", "(not dog) Marie"),
    ],
    "more than, if, or and maybe": [
        ("clash", "((me than) more big) you", "((you than) more big) me"),
        ("fine", "((you than) more big) me", "((you than) less good) me"),
        ("clash", "((tired me) if) hungry me", "tired me", "(not hungry) me"),
        ("fine", "((tired me) if) hungry me", "(not hungry) me"),
        ("clash", "((tired me) if) bad me", "good me", "tired me"),
        ("clash", "((hungry or) tired) the 1 dog", "(not hungry) the 1 dog", "(not tired) the 1 dog"),
        ("clash", "((hungry or) old) me", "(not hungry) me", "((old me) if) bad me", "good me"),
        ("clash", "((hot me) or) old me", "cold me", "new me"),
        ("fine", "maybe tired me", "(not tired) me"),
    ],
    "time and events": [
        ("clash", "past small Rex", "past big Rex"),
        ("fine", "past small Rex", "past then big Rex"),
        ("clash", "past small Rex", "past then big Rex", "still small Rex"),
        ("clash", "past (not hungry) me", "no-longer hungry me"),
        ("fine", "past hungry me", "no-longer hungry me"),
        ("clash", "((me*doer sleep) before) me*doer eat", "((me*doer eat) before) me*doer sleep"),
        ("clash", "(the 1 dog*doer) sleep", "not (the 1 dog*doer) sleep"),
        ("clash", "past ((the 1 house) inside) Rex", "past not ((the 1 house) inside) Rex"),
    ],
}

# texts with a mistake in them, which have to be refused
MISTAKES = [
    "()", "(big dog", "big dog)", "the dog", "big 3 dog", "big not", "the 1", "dog*doer", "me*doer*receiver eat",
    "man*woman", "wolf", "Nobody", "tired me if", "past rain if me", "(me than) big you", "(me than) more big you",
    "past future tired me",
]
BROKEN_ARRAYS = [[0, 3], [-5], [0, 0, 3, 5], [1, -1], [3, -1]]


def make_grammar(language):
    """A grammar with people of its own, so names.txt can change freely."""
    grammar = lang.Grammar(language)
    grammar.names = {"Marie": 1, "Rex": 2}
    grammar.facts = {1: language.read("woman"), 2: language.read("dog")}
    grammar.called = {1: "Marie", 2: "Rex"}
    return grammar


def test_cases(grammar, failures):
    for title, cases in CASES.items():
        for want, *text in cases:
            wrong, odd = grammar.judge([s for line in text for s in grammar.from_words(line)])
            got = "clash" if wrong else "odd" if odd else "fine"
            failures.expect(got == want, f"{title}: {' . '.join(text)}\n    should be {want}, but is {got} {wrong or odd or ''}")
    return sum(map(len, CASES.values()))


def test_mistakes(grammar, failures):
    for read, tries in ((grammar.from_words, MISTAKES), (grammar.from_array, BROKEN_ARRAYS)):
        for text in tries:
            try:
                read(text)
                failures.append(f"a mistake went unnoticed: {text}")
            except lang.Problem:
                pass
    return len(MISTAKES) + len(BROKEN_ARRAYS)


def test_words(language, failures):
    """Every word has a number of its own, and the number says what the word means."""
    seen = {}
    for word, meaning in language.words.items():
        failures.expect(language.read(language.number(meaning)) == meaning, f"{word} doesn't survive being a number")
        failures.expect(not language.clash(meaning), f"{word} contradicts itself")
        other = seen.setdefault(meaning, word)
        failures.expect(other == word, f"{word} and {other} have the same number")
    return len(language.words)


def random_text(grammar, words, depth=0):
    def item():
        r = random.random()
        if depth < 4 and r < 0.35:
            return f"({random_text(grammar, words, depth + 1)})"
        if r < 0.45:
            return f"{random.choice(lang.NUMBERED)} {random.choice([0, 1, 2, 97, 10**25])}"
        return "not" if r < 0.5 else random.choice(words) + random.choice(["", "", "*doer", "*receiver", "*big", "*-firm", "*~good"])

    last = random.choice(words + ["Marie", "Rex"] * 20) + random.choice(["", "*receiver" if depth else ""])
    return " ".join([*(item() for _ in range(random.randint(0, 3))), last])


def test_reading_back(grammar, failures, tries=4000):
    """Random texts come back unchanged from an array, and from being written out again."""
    words, count = [w for w in grammar.lang.words if w not in lang.NUMBERED], 0
    for _ in range(tries):
        text = random_text(grammar, words)
        try:
            statements = grammar.from_words(text)
        except lang.Problem:
            continue
        count += 1
        failures.expect(grammar.from_array(grammar.to_array(statements)) == statements, f"doesn't survive being an array: {text}")
        failures.expect(grammar.from_words(" . ".join(map(grammar.to_words, statements))) == statements, f"doesn't survive being read back: {text}")
    return count


def test_order(grammar, failures, tries=250):
    """Without words about time, the order of the sentences never changes the verdict."""
    who, what = ["me", "you", "Marie", "Rex", "the 1 dog", "all dog", "all animal"], ["big", "small", "good", "bad", "hungry", "tired", "old"]

    def simple():
        r = random.random()
        if r < 0.2:
            return f"((({random.choice(who[:5])}) than) {random.choice(lang.AMOUNTS)} {random.choice(what[:3])}) {random.choice(who)}"
        if r > 0.92:
            return f"{random.choice(['Marie', 'Rex', 'me'])} {random.choice(['me', 'you', 'the 1 dog'])}"
        return (f"(not {random.choice(what)})" if r < 0.4 else random.choice(what)) + f" {random.choice(who)}"

    for _ in range(tries):
        text = [f"(({simple()}) {random.choice(['if', 'or'])}) {simple()}" if random.random() < 0.3 else simple() for _ in range(random.randint(2, 6))]
        verdicts = set()
        for _ in range(3):
            random.shuffle(text)
            verdicts.add(bool(grammar.judge([s for line in text for s in grammar.from_words(line)])[0]))
        failures.expect(len(verdicts) == 1, f"the verdict depends on the order of: {' . '.join(text)}")
    return tries


def test_texts(grammar, failures):
    """The texts in the project have no mistakes in them, and no contradictions."""
    project, count = lang.Grammar(grammar.lang), 0
    for name, number in grammar.names.items():  # these texts are about Marie and Rex, whoever names.txt lists
        if name not in project.names:
            project.names[name], project.facts[10**6 + number] = 10**6 + number, grammar.facts[number]
    for name in ("sentences.txt", "story.txt", "hard.txt"):
        statements, mistakes, lines = lang.compile_text(project, lang.HERE / name)
        failures.extend(f"{name}: {mistake}" for mistake in mistakes)
        failures.extend(f"{name}: {wrong}" for wrong in project.judge(statements)[0])
        count += lines
    return count


def test_atoms(language, failures):
    ideas = atoms.Ideas()
    seen = {}
    for name, tree in ideas.full.items():
        other = seen.setdefault(tree, name)
        failures.expect(other == name, f"atoms.txt: {name} and {other} come out the same")
    for particle in language.primes:
        failures.expect(particle in ideas.ideas or particle in ideas.refused, f"atoms.txt says nothing about the particle {particle}")
    return len(ideas.full)


def test_script(grammar, failures):
    """Every word has a shape of its own, opposites cross, and the story can be drawn."""
    language, lines = grammar.lang, script.load_lines()
    for particle in language.primes:
        failures.expect(particle in lines, f"lines.txt has no line for {particle}")
    for one, other in language.clashes:
        failures.expect(script.cross(lines[one], lines[other]), f"lines.txt: {one} and {other} clash, so their lines should cross")
    shapes = {}
    for word, meaning in language.words.items():
        shape = frozenset((lines[p], look) for p, look in script.strokes(meaning.has, meaning.lacks, meaning.usual))
        failures.expect(shapes.setdefault(shape, word) == word, f"{word} looks the same as {shapes[shape]}")
    for text in ("((tired me) if) hungry me", "(not big) Rex", "Marie*doer (count 12 fish*receiver) past give", "something"):
        cells = [lang.laid_out(grammar, s) for s in grammar.from_words(text)]
        parseString(script.page(lines, "a < b", [(text, cells)]))
    return len(shapes)


def main():
    random.seed(1)
    language, failures = lang.Language(), Failures()
    grammar = make_grammar(language)
    for title, count in (
        ("shapes that the rules allow, turned as well", test_glyphs(failures)),
        ("shapes that all say something different", test_meanings(failures)),
        ("proofs, sums and wrong steps", test_proofs(failures)),
        ("texts that should or shouldn't contradict themselves", test_contradictions(failures)),
        ("examples of the grammar", test_grammar(failures)),
        ("words that come back from their sound", test_sounds(failures)),
        ("website that works", test_website(failures)),
        ("README examples", test_readme(failures)),
        ("first version: texts with a known verdict", test_cases(grammar, failures)),
        ("first version: mistakes that have to be noticed", test_mistakes(grammar, failures)),
        ("first version: words", test_words(language, failures)),
        ("first version: ideas built from atoms", test_atoms(language, failures)),
        ("first version: words with a shape of their own", test_script(grammar, failures)),
        ("first version: sentences in its own texts", test_texts(grammar, failures)),
        ("first version: random texts read back", test_reading_back(grammar, failures)),
        ("first version: random texts in different orders", test_order(grammar, failures)),
    ):
        print(f"{count:6,} {title}")
    for failure in failures[:20]:
        print(f"FAILED {failure}")
    print(f"{len(failures)} failed" + (", only the first 20 are shown" if len(failures) > 20 else "") if failures else "Everything works.")
    return 1 if failures else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (lang.Problem, glyphs.Problem) as problem:
        print(f"FAILED {problem}")
        sys.exit(1)
