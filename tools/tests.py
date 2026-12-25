#!/usr/bin/env python3
"""Checks that the language still works after a change.

  tests.py           run everything, in a few seconds

Each case is a short text and the verdict it should get: "clash" if it can't be
true, "odd" if it's only surprising, "fine" otherwise. To add one, put a line
in the list it belongs to.
"""
import random
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.dom.minidom import parseString

import compute
import contradictions
import doubt
import glyphs
import grids
import laws
import reading
import say
import sounds
import translate

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "first-version"))
import atoms  # noqa: E402
import lang  # noqa: E402
import script  # noqa: E402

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


class Failures(list):
    def expect(self, right, message):
        if not right:
            self.append(message)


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


ENGLISH = [
    ("fine", "A small oak stood on the hill."),
    ("fine", "He ate some grapes."),
    ("fine", "Three insects sat on a big flea."),
    ("fine", "The plane flew over the mountains."),
    ("fine", "The grass is high."),
    ("fine", "The minister is dead."),
    ("fine", "The king died. The king was dead."),
    ("clash", "The door is open and closed."),
    ("clash", "He is asleep and awake."),
    ("clash", "The soup is hot. The soup is still cold."),
    ("clash", "The dog is a cat."),
]


def test_english(failures):
    """Whether a text contradicts itself, with words from the whole dictionary."""
    it = translate.Translator()
    for verdict, text in ENGLISH:
        found = grids.clash(it.latis, [rows for _, _, rows in it.text(text)])
        failures.expect((found is not None) == (verdict == "clash"), f"'{text}' should be {verdict}")
    return len(ENGLISH)


SAID = [  # what the website says about it: part of the error, or None
    ("The cat is alive. The cat is dead.", "“The cat is alive.” and “The cat is dead.”"),
    ("The door is open. The door is closed.", "can't both be true"),
    ("The door is open. He closes the door. The door is closed.", None),
    ("The king was alive. The king was dead.", None),
    ("I was young. I am old.", None),
    ("Sometimes he is happy. Sometimes he is sad.", None),
    ("He is happy. She is sad.", None),
    ("The box is empty. The box is full.", "“empty” and “full”"),
    ("He is my father. He is a woman.", "“father” and “woman”"),
    ("The king is dead. The king sleeps.", "“dead” and “sleep”"),
    ("The dog is black. The dog is white.", "“black” and “white”"),
    ("The dog is black and white.", None),
    ("It is raining. It is not raining.", "can't both be true"),
    ("She is taller than him. He is taller than her.", "can't both be true"),
    ("All dogs are animals. My dog is not an animal.", "can't both be true"),
    ("Every bird can fly. This bird cannot fly.", "can't both be true"),
    ("The cat has a house. The cat does not have a house.", "can't both be true"),
    ("The cat has a house. The cat does not have a car.", None),
    ("I know everything. I know nothing.", "can't both be true"),
    ("I love cake. I don't love you.", None),
    ("Fast is not slow.", None),
    ("Fast is slow.", "“fast” and “slow”"),
    ("The unmarried man is a husband.", "contradicts itself"),
    ("The black snow is white.", "“black” and “white”"),
    ("The safe road is dangerous.", "“safe” and “dangerous”"),
    ("The invisible man is visible.", "“invisible” and “visible”"),
    ("The horse is a cow.", "contradicts itself"),
    ("The banana is brown. The horse is slow. The room is full.", None),
    ("The woman is small but strong. The hero is afraid.", None),
    ("The circle is a square.", "contradicts itself"),
    ("The dog is a tree.", "contradicts itself"),
    ("The bird is a fish.", "contradicts itself"),
    ("The bat is a bird. The whale is a fish.", "contradicts itself"),
    ("The bat is a mammal. The whale is a mammal. The dog is an animal.", None),
    ("The dead man works.", "“dead” and “work”"),
    ("The dead man speaks.", "“dead” and “say”"),
    ("The dead man thinks.", "“dead” and “think”"),
    ("The king is dead. The king speaks.", "can't both be true"),
    ("The dead man worked here.", None),  # when he lived
    ("The dead thief lies on the ground. The computer is dead. The dead leaf falls.", None),
    ("The machine works. The river runs. The robot walks.", None),
    ("The stone thinks.", "contradicts itself"),
    ("The stone sleeps.", "“stone” and “sleep”"),
    ("The stone falls. The stone kills the man. The chair needs a leg.", None),
    ("The man is asleep and awake.", "contradicts itself"),
    ("The liquid is solid.", "contradicts itself"),
    ("The gas is solid.", "contradicts itself"),
    ("The ice melts. The soup is salty.", None),
    ("The naked man wears a coat.", "“naked” and “wear”"),
    ("The black dog is fast. The beach is fun.", None),
    ("The dead man wants bread.", "“dead” and “want”"),
    ("The dead man hates you.", "“dead” and “hate”"),
    ("The stone wants water.", "“stone” and “want”"),
    ("The stone needs water. The dead plants need water.", None),  # what it needs, it needn't want
    ("My bike is old. I want to buy another one.", None),
    ("The farmer is a tree.", "“farmer” and “tree”"),
    ("The nurse is a stone.", "contradicts itself"),
    ("The robot is a teacher. The dog is a hero. The farmer is dead.", None),
    ("The knife is alive.", "“knife” and “alive”"),
    ("The carrot is a fish.", "“carrot” and “fish”"),
    ("The book is a dog.", "contradicts itself"),
    ("The song is sad. The coat is wet. The soup is sour. The coin is foreign.", None),
    ("The soldier shoots. The farmer whips the horse. The man shovels snow. The woman pins the paper. The farmer locks the door. The dead phone is old.", None),
]


ALIEN = [  # the same, for glyphs, also those that aren't a word
    ("hot cold", True),
    ("hot water cold", True),
    ("young teach old", False),
    ("house old / house young", True),
    ("house full / house empty", True),
    ("house old / house cold", False),
    ("man eat bread / man not eat bread", True),
    ("man see man / man see woman", False),
    ("king alive / king dead", True),
    ("[1-4 4-5 4-7 5-6] [1-2 2-6 5-6 5-7]", True),  # it fades, and it grows
    ("house [1-4 4-5 4-7 5-6] / house [1-2 2-6 5-6 5-7]", True),
    ("house [1-4 4-5 4-7 5-6] / house [1-4 4-7 4-8 6-8]", False),
]


def test_contradictions(failures):
    """What the translator reports when a text says something and its opposite."""
    it = translate.Translator()
    for text, about in SAID:
        found = " ".join(error for error, _ in contradictions.find(it, it.text(text)))
        failures.expect(about in found if about else not found, f"'{text}': expected {about or 'no contradiction'}, got '{found}'")
    opposites = it.latis.opposites
    for text, wrong in ALIEN:
        failures.expect(bool(contradictions.read(opposites, list(contradictions.spelled(text)))) == wrong, f"'{text}': expected {'a' if wrong else 'no'} contradiction")
    every = opposites.signs
    pairs = [(a, b) for a, b in every.other.items() if every.family.get(a) in ("measure", "level difference") and b in every.kind]
    for a, b in pairs:
        failures.expect(opposites.why(a, b), f"{a} is {b} in the mirror, so nothing can be both")
    return len(SAID) + len(ALIEN) + len(pairs)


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


def test_grammar(failures):
    """Verbs that don't go with who they're about: you am."""
    it = translate.Translator()
    for text, wrong in GRAMMAR:
        it.text(text)
        failures.expect([(a, b) for _, a, b in it.mistakes] == wrong, f"'{text}': expected {wrong}, got {it.mistakes}")
    return len(GRAMMAR)


DOUBTS = [
    ("The music was very hard.", "“hard”"),
    ("The cup hit the plate, and it broke.", "“it”"),
    ("He asked when the next one was coming.", "“the next one”"),
    ("Hope is good.", "“Hope”"),
    ("Hope is tired.", None),
    ("Summer came.", None),
    ("The dog sleeps in the garden.", None),
    ("I bought a red coat yesterday.", None),
    ("My sister doesn't like fish.", None),
]


def test_doubts(failures):
    """It says when it could be wrong, and not all the time."""
    it = translate.Translator()
    for text, about in DOUBTS:
        it.text(text)
        why = "; ".join(reason for _, reasons in it.doubts for reason in reasons)
        failures.expect(about in why if about else not why, f"'{text}': expected {'a doubt about ' + about if about else 'no doubt'}, got '{why}'")
    for word in it.doubt.two:
        failures.expect(it.english.word(word), f"doubts.txt: '{word}' isn't a word")
    failures.expect((glyphs.HERE / "english/rewordings.txt").read_text() == doubt.learned(), "rewordings.txt is out of date: run tools/doubt.py learn")
    return len(DOUBTS)


def test_website(failures):
    """The translator in the browser has every file it needs, and says the same as this one."""
    with tempfile.TemporaryDirectory() as folder:
        with zipfile.ZipFile(glyphs.HERE / "docs/latis.zip") as packed:
            packed.extractall(folder)
        said = [subprocess.run([sys.executable, "tools/translate.py", "She ran out of paper."], cwd=where, capture_output=True, text=True).stdout for where in (folder, glyphs.HERE)]
    failures.expect(said[0] and said[0] == said[1], "docs/latis.zip doesn't work or is out of date: run tools/website.py")
    return 1


def test_sounds(failures):
    """Every sign comes back from its sound, and the website's recording has the same sounds."""
    failures.extend(f"sounds: {wrong}" for wrong in sounds.check())
    voice = sounds.Sounds()
    for name, row in glyphs.signs().phrase.items():
        failures.expect(voice.hear(" ".join(map("".join, voice.say(row)))) == list(row), f"sounds: '{name}' doesn't come back")
    return len(glyphs.signs().shape) + len(glyphs.signs().phrase)


BROKEN = [  # shapes that break one rule each
    ("doesn't have 3 to 8 lines", "1-5 5-9"), ("doesn't fill the grid", "1-2 2-3 3-6"), ("has more than 3 lines at a point", "2-5 5-8 4-5 5-6"), ("isn't joined up", "1-2 2-3 7-8"), ("has lines that cross", "1-5 2-4 5-9 4-7"),
]


def test_glyphs(failures):
    """The rules for shapes notice what breaks them, and every shape survives being read and mirrored."""
    for shape in glyphs.shapes():
        failures.expect(glyphs.shape_of(glyphs.code_of(shape)) == shape, f"glyphs: {glyphs.code_of(shape)} doesn't come back")
        failures.expect(not glyphs.broken(laws.mirror(shape)), f"glyphs: {glyphs.code_of(shape)} breaks a rule in the mirror")
    for shape in random.sample(glyphs.shapes(), 400):  # in the mirror, left and right have traded places, and nothing else
        swapped = [(c, e, a, b) for a, b, c, e in laws.relation(shape)]
        failures.expect(laws.reduced(swapped) == list(laws.relation(laws.mirror(shape))), f"laws: {glyphs.code_of(shape)} says something else in the mirror")
    for rule, code in BROKEN:
        failures.expect(any(rule in one for one in glyphs.broken(glyphs.shape_of(code))), f"glyphs: '{code}' {rule}, but nothing says so")
    known = set(glyphs.shapes())
    for shape in random.sample(glyphs.shapes(), 300):  # one line changed: either it's a known shape, or a rule says why not
        for line in glyphs.LINES:
            other = shape ^ {line}
            failures.expect((other in known) != bool(glyphs.broken(other)), f"glyphs: the rules disagree about {sorted(other)}")
    return len(known)


LAWS = [  # what the lines of a sentence say
    ("wolf hunt sheep", ["The more there is of the wolf and the sheep, the more the wolf takes from the sheep."]),
    ("dog eat meat", ["What the meat loses, the dog gains."]),
    ("dog not eat meat", ["Nothing changes for the dog or the meat."]),
    ("man bite< dog", ["What the man loses, the dog gains."]),
    ("fire destroy old house", ["The house loses as long as the fire is there."]),
    ("old man", []),
    ("father sell friend have boat", ["What the father loses, the friend gains.", "What happens to the friend happens to the boat."]),
    ("man must go to> house", ["The man keeps moving at the same pace.", "The man gets closer and closer to the house."]),
]


def test_laws(failures):
    """What the lines say together, and the page that says something else after a quarter turn."""
    for row, hoped in LAWS:
        got = reading.tell(row.split())
        failures.expect(got == hoped, f"the lines of '{row}' should say {hoped}, not {got}")
    page, turned = (glyphs.signs().shapes(sign for row, _ in lines for sign in row) for title, lines in glyphs.texts() if title in ("A page that turns", "The page, turned"))
    for k, shape in enumerate(page):  # row r, column c goes to row c, column 2 - r
        quarter = frozenset(tuple(sorted((2 - y, x) for x, y in line)) for line in shape)
        failures.expect(turned[k % 3 * 3 + 2 - k // 3] == quarter, f"the page that turns: glyph {k + 1} isn't the same after a quarter turn")
    return len(LAWS) + len(page)


WRITTEN = [  # what each rule of the grammar gives
    ("The house near the sea is old.", "sea near house old"),
    ("The man in the house is old.", "house in man old"),
    ("The old man lives in a house near the sea.", "old man home stay in> house near sea"),
    ("The man died in the city.", "man dead in> city"),
    ("The man died yesterday.", "yesterday man dead"),
    ("The dog that the woman fears bit the man.", "woman fear dog bite man"),
    ("The man was bitten by the dog.", "dog bite man"),
    ("I eat the bread that you made.", "I eat bread make< you"),
    ("The bridge was destroyed.", "bridge destroy<"),
    ("The machine knows that the man must die.", "machine know man must dead"),
    ("I eat bread.", "I eat bread"),
    ("She lost her key.", "woman lose self key"),
    ("It rained yesterday.", "yesterday rain"),
    ("The dog is older than the cat.", "dog old cat"),
    ("Are you hungry?", "you is-it-so hungry"),
    ("Who broke the window?", "who break window"),
    ("Open the door!", "must open door"),
    ("You mustn't open the door.", "you must not open door"),
    ("You don't have to open the door.", "you not must open door"),
    ("Not all birds can fly.", "some bird not can fly"),
    ("The man slept. Then he left.", "man sleep / leave"),
    ("The man saw the king. He laughed.", "man see king / man laugh"),
    ("The stone moves. The movement of the stone is slow.", "stone movement / stone movement slow"),
    ("He moved the stone.", "man movement stone"),
    ("She sang a song.", "woman song"),
    ("Fast is not slow.", "fast not slow"),
    ("The king gave the woman a book.", "king give woman have book"),
    ("She sold her car.", "woman sell have self car"),
    ("The dog is less old than the cat.", "dog young cat"),
    ("Two plus two is four.", "two and two same four"),
    ("Five is more than two.", "five more two"),
]


def test_signs(failures):
    """The grammar, one example for each rule, and what "exact" adds."""
    it = say.Say()
    for english, hoped in WRITTEN:
        got = " / ".join(" ".join(row) for _, rows in it.text(english) for row in rows)
        failures.expect(got == hoped, f"'{english}' should be '{hoped}', not '{got}'")
    for english, hoped in (("The man laughed.", "man was laugh"), ("The man is laughing.", "man is laugh")):
        got = " / ".join(" ".join(row) for _, rows in it.text(english, exact=True) for row in rows)
        failures.expect(got == hoped, f"exactly, '{english}' should be '{hoped}', not '{got}'")
    return len(WRITTEN) + 2


def test_names(failures):
    """Any word can be a name, and nobody can take it for the word."""
    latis = translate.Translator().latis
    for name in latis.made:
        latis.find(name)
    for name, row in latis.words.items():
        failures.expect(not latis.unnamed(list(row)), f"'{name}' looks like a name")
        for who in "xy":
            named = latis.called([who], list(row))
            latis.parse(named)
            failures.expect(latis.unnamed(named) == (who, list(row)), f"'{name}' doesn't come back as a name")
    for text, clash in (("called(x, old) young", False), ("called(x, old) called(x, young)", False), ("called(x, old) called(y, old)", False), ("called(x, 5) equal(x, 4)", False), ("old young", True)):
        failures.expect(bool(grids.clash(latis, [[latis.piece(part) for part in grids.split(text, " ")]])) == clash, f"names: '{text}' should {'' if clash else 'not '}be a contradiction")
    return len(latis.words)


def test_readme(failures):
    """What the README shows is what you get."""
    readme = (glyphs.HERE / "README.md").read_text()
    run = lambda *args: subprocess.run([sys.executable, *args], cwd=glyphs.HERE, capture_output=True, text=True)
    examples = re.findall(r"\| `([^`]+)` \| `(\[[^`]+\])`", readme)
    for words, array in examples:
        failures.expect(run("first-version/lang.py", "write", words).stdout.splitlines()[:1] == [array], f"README.md: the array for '{words}' is out of date")
    return len(examples)


def main():
    random.seed(1)
    language, failures = lang.Language(), Failures()
    grammar = make_grammar(language)
    for title, count in (
        ("texts with a known verdict", test_cases(grammar, failures)),
        ("mistakes that have to be noticed", test_mistakes(grammar, failures)),
        ("words", test_words(language, failures)),
        ("ideas built from atoms", test_atoms(language, failures)),
        ("words with a shape of their own", test_script(grammar, failures)),
        ("sentences in the project's own texts", test_texts(grammar, failures)),
        ("random texts read back", test_reading_back(grammar, failures)),
        ("random texts in different orders", test_order(grammar, failures)),
        ("English texts with a known verdict", test_english(failures)),
        ("texts with right and wrong English verbs", test_grammar(failures)),
        ("texts that the website should or shouldn't call a contradiction", test_contradictions(failures)),
        ("English texts with a known doubt", test_doubts(failures)),
        ("website that works", test_website(failures)),
        ("shapes that the rules allow", test_glyphs(failures)),
        ("sentences and pages whose lines say what they should", test_laws(failures)),
        ("examples of the grammar", test_signs(failures)),
        ("words that come back from their sound", test_sounds(failures)),
        ("words that can be names", test_names(failures)),
        ("README examples", test_readme(failures)),
    ):
        print(f"{count:6,} {title}")
    if compute.check():
        failures.append("sums: see above, or run tools/compute.py")
    for failure in failures[:20]:
        print(f"FAILED {failure}")
    print(f"{len(failures)} failed" + (", only the first 20 are shown" if len(failures) > 20 else "") if failures else "Everything works.")
    return 1 if failures else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except lang.Problem as problem:
        print(f"FAILED {problem}")
        sys.exit(1)
