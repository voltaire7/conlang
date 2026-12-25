#!/usr/bin/env python3
"""How Latis sounds: every glyph is two syllables, for its upper and its lower half.

sounds.py                check every syllable and every word
sounds.py say TEXT       how a row of signs sounds: "man see sea"
sounds.py hear SOUND     a sound back into words
sounds.py record         speak every syllable into docs/sounds.mp3, for the website
                         (needs espeak-ng and ffmpeg)

A half is the lines that touch the top row, or the bottom row. Mirror images have the
same vowel, and one has a voice where the other has none: pa and ba. The 11 halves that
are their own mirror image have a short, weak vowel: ë. So after half a
turn, a glyph has its syllables the other way round, and p becomes b: opposites sound
like it.

Up to two more lines can lie in the middle. Mostly the halves say which they are. If
there is more than one way, a weak syllable between the two says so.

Every word is stressed on its first syllable.
"""
import hashlib
import re
import subprocess
import sys
from array import array
from collections import Counter, defaultdict
from functools import cache

import glyphs

# Without and with a voice.
CONSONANTS = [("p", "b"), ("t", "d"), ("k", "g"), ("s", "z"), ("f", "v"), ("ch", "j"), ("l", "r"), ("w", "y")]
VOWELS = ["a", "i", "u", "e", "o", "ai", "oi", "au", "oin"]  # the last one is for the last eight pairs
MIDDLE = [((0, 1), (1, 1)), ((1, 1), (2, 1))]
WEAK = "ë"
PLAIN = [one for pair in CONSONANTS for one in pair]
# The order of the recording.
STARTS = ["f", "t", "p", "k", "l", "s", "ch", "w", "y", "j", "z", "r", "g", "b", "d", "v"]
ENDS = ["a", "i", "ai", "e", "u", "o", "au", "oi", "oin", "aun", "on", "un", "en", "ain", "in", "an"]

RECORDING = glyphs.HERE / "docs" / "sounds.mp3"
SLOT = 0.7  # seconds for each syllable in the recording
RATE = 22050
# How the voice, which speaks Esperanto, spells our sounds.
SPELLING = {"ch": "ĉ", "j": "ĝ", "y": "j", "w": "ŭ", "ai": "aj", "oi": "oj", "au": "aŭ"}
WEAK_CODES = {"ch": "tS", "j": "dZ", "y": "j", "r": "R"}


def moved(half, move):
    return frozenset(tuple(sorted(map(move, line))) for line in half)


def mirrored(half):
    return moved(half, lambda p: (2 - p[0], p[1]))


def halves(shape):
    """The upper half, and the lower one turned up."""
    upper, lower = (frozenset(line for line in shape if row in (line[0][1], line[1][1])) for row in (0, 2))
    return upper, moved(lower, lambda p: (p[0], 2 - p[1]))


@cache
def pairs():
    """The shapes for each two halves, the one with the fewest lines first."""
    found = defaultdict(list)
    for shape in glyphs.shapes():
        found[halves(shape)].append(shape)
    return {key: sorted(some, key=lambda shape: (len(shape), [line not in shape for line in MIDDLE])) for key, some in found.items()}


@cache
def slots():
    """The halves in a fixed order: mirror images in twos, and those that are their own mirror image."""
    partners = Counter(upper for upper, _ in pairs())
    order = sorted(partners, key=lambda half: (-partners[half], sorted(half)))
    alone = [half for half in order if mirrored(half) == half]
    twos = [(half, mirrored(half)) for half in order if sorted(half) < sorted(mirrored(half))]
    return twos, alone


class Sounds:
    def __init__(self):
        twos, alone = slots()
        self.of = {one: CONSONANTS[place % 8][k] + VOWELS[place // 8] for place, two in enumerate(twos) for k, one in enumerate(two)}
        self.of |= {one: PLAIN[place] + WEAK for place, one in enumerate(alone)}
        self.half = {sound: one for one, sound in self.of.items()}
        self.middle = [some + WEAK for some in PLAIN[len(alone):len(alone) + 2]]  # the second and the third way to join two halves
        self.syllable = re.compile("|".join(sorted((a + b for a in STARTS for b in [*ENDS, WEAK]), key=len, reverse=True)))

    def glyph(self, shape):
        """The syllables of a glyph."""
        two = halves(shape)
        way = pairs()[two].index(shape)
        return [self.of[two[0]], *self.middle[way - 1:way], self.of[two[1]]] if way else [self.of[one] for one in two]

    def say(self, row):
        """The syllables of a row of signs: a few for each glyph."""
        return [self.glyph(shape) for shape in glyphs.signs().shapes(row)]

    def hear(self, sound):
        """A sound back into words. There is a space between glyphs."""
        shapes = []
        for word in sound.split():
            some = []
            while word:
                if not (one := self.syllable.match(word)):
                    raise glyphs.Problem(f"no syllable starts at “{word}”")
                some.append(one[0])
                word = word[one.end():]
            way = self.middle.index(some.pop(1)) + 1 if len(some) == 3 and some[1] in self.middle else 0
            ways = pairs().get(tuple(map(self.half.get, some)), ())
            if way >= len(ways):
                raise glyphs.Problem(f"no glyph sounds like “{'-'.join(some)}”")
            shapes.append(ways[way])
        return glyphs.signs().read(shapes)

    def all(self):
        """Every syllable, in the order of the recording. The language doesn't use all of them."""
        return [a + b for a in STARTS for b in ENDS] + [a + WEAK for a in STARTS]


# ---- Names ----
# A name that is no word gets a glyph that is no word either: the one that sounds most like it.
# Latis has no m, n or h, so they become the nearest sounds that it has.

SPELLED = [("tch", "ch"), ("sch", "ch"), ("ph", "f"), ("th", "t"), ("sh", "ch"), ("ck", "k"), ("qu", "kw"), ("wh", "w"), ("kn", "n"), ("x", "ks"), ("c(?=[eiy])", "s"), ("c(?!h)", "k"), ("q", "k"), ("m", "b"), ("n", "d"), ("(?<![c])h", ""),
           ("ee|ea|ie", "i"), ("oo|ou", "u"), ("ay|ey|ei", "e"), ("aw|ow", "au"), ("oy", "oi"), ("(?<=[a-z])y$", "i"), ("(?<=[bcdfgjklprstvwz])y(?=[bcdfgjklprstvwz])", "i"), ("(?<=[aeiou][bdfgjklprstvwz])e$", "")]
SOUND = re.compile("ch|ai|oi|au|[a-z" + WEAK + "]")
OPEN = {"a", "e", "i", "o", "u", "ai", "oi", "au", WEAK}


def heard(name):
    """The sounds of a name, as Latis can say them."""
    text = re.sub(r"[^a-z]", "", name.lower())
    for old, new in SPELLED:
        text = re.sub(old, new, text)
    return SOUND.findall(re.sub(r"(.)\1", r"\1", text))


def unlike(one, two):
    """How different two sounds are, from 0 to 1."""
    if one == two:
        return 0
    if (one in OPEN) != (two in OPEN):
        return 1.4
    if one in OPEN:
        return 0.35 if WEAK in (one, two) or one[0] == two[0] else 0.6
    return 0.25 if any({one, two} == set(pair) for pair in CONSONANTS) else 0.7


@cache
def nameless():
    """The glyphs that follow one thing from side to side and have no word: (their sounds, the glyph)."""
    signs, through, sounds = glyphs.signs(), glyphs.shape_of("4-5 5-6"), Sounds()
    return [(SOUND.findall("".join(sounds.glyph(shape))), shape) for shape in glyphs.shapes() if through <= shape and shape not in signs.name]


@cache
def named(name):
    """The glyph for a name. "Lena2" is the second best one for Lena, if somebody else already has the first."""
    said, rank = heard(name), int(re.sub(r"\D", "", name) or 1) - 1

    def far(some):
        last = [0.5 * k for k in range(len(some) + 1)]
        for i, one in enumerate(said, 1):
            now = [last[0] + 0.5]
            for k, two in enumerate(some, 1):
                now.append(min(last[k] + 0.5, now[-1] + (0.2 if two == WEAK else 0.5), last[k - 1] + unlike(one, two)))
            last = now
        return last[-1]

    some = sorted(nameless(), key=lambda one: (far(one[0]), glyphs.code_of(one[1])))
    return some[rank % len(some)][1]


def mark(sounds):
    """What the recording was made from, so that it can't go out of date unseen."""
    return "latis-" + hashlib.sha256(" ".join(sounds.all()).encode()).hexdigest()[:16]


def spoken(start, end):
    """One syllable from the voice, on one level tone, without the silence around it."""
    voice = ["espeak-ng", "-v", "eo", "-s", "150", "-p", "45", "-z", "--stdout"]
    if end == WEAK:
        said = [*voice, f"[[{WEAK_CODES.get(start, start)}'@]]"]
    else:
        n = ("'n" if start == "y" else "n") if end[-1] == "n" else ""  # "jan" and "jun" would be read as January and June
        vowel = end.removesuffix("n")
        said = [*voice, "-m", f'<speak><prosody range="0%">{SPELLING.get(start, start)}{SPELLING.get(vowel, vowel)}{n}</prosody></speak>']
    wave = subprocess.run(said, capture_output=True, check=True).stdout[44:]
    wave = array("h", wave[:len(wave) // 2 * 2])
    loud = [i for i, k in enumerate(wave) if abs(k) > 65]
    wave = wave[loud[0]:loud[-1] + 1]
    want = 9000 if end == WEAK else 15000
    most = max(map(abs, wave))
    return array("h", (round(k * want / most) for k in wave))


def record(sounds):
    whole, slot = array("h"), round(SLOT * RATE)
    parts = [(start, end) for some in sounds.all() for start, end in [(some[:-1], WEAK) if some.endswith(WEAK) else next((a, b) for a in STARTS for b in ENDS if a + b == some)]]
    for start, end in parts:
        wave = spoken(start, end)
        before = round(0.08 * RATE)
        if before + len(wave) > slot - before:
            raise glyphs.Problem(f"“{start}{end}” is too long for its place in the recording")
        whole.extend([0] * before)
        whole.extend(wave)
        whole.extend([0] * (slot - before - len(wave)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-",
                    "-metadata", f"title={mark(sounds)}", "-id3v2_version", "4", "-b:a", "40k", str(RECORDING)], input=whole.tobytes(), check=True)
    print(f"wrote {RECORDING.relative_to(glyphs.HERE)}: {len(parts)} syllables")


def check():
    """What is wrong with the sounds, if anything."""
    sounds, wrong, heard = Sounds(), [], {}
    used = [*sounds.of.values(), *sounds.middle]
    wrong += [f"{sound} means two things" for sound, n in Counter(used).items() if n > 1]
    wrong += [f"{sound} isn't in the recording" for sound in used if sound not in sounds.all()]
    for name in glyphs.signs().shape:
        sound = "".join(*sounds.say([name]))
        if heard.setdefault(sound, name) != name:
            wrong.append(f"{name} sounds like {heard[sound]}")
        elif sounds.hear(sound) != [name]:
            wrong.append(f"{name} doesn't come back from “{sound}”")
    if not RECORDING.exists() or mark(sounds).encode() not in RECORDING.read_bytes()[:4096]:
        wrong.append("docs/sounds.mp3 is missing or out of date: run tools/sounds.py record")
    return wrong


def main(args):
    sounds, signs = Sounds(), glyphs.signs()
    if args[:1] == ["say"] and args[1:]:
        row = [sign for word in " ".join(args[1:]).replace("→", ">").split() for sign in signs.row(word) or [word]]
        print(" ".join(map("-".join, sounds.say(row))))
    elif args[:1] == ["hear"] and args[1:]:
        print(" ".join(sounds.hear(" ".join(args[1:]).replace("-", ""))))
    elif args == ["record"]:
        record(sounds)
    elif not args:
        wrong = check()
        long = [len(sounds.glyph(shape)) for shape in signs.shape.values()]
        print(*wrong, f"{len(sounds.of)} halves, and {len(long)} signs that all come back from their sound" if not wrong else f"{len(wrong)} problems", sep="\n")
        print(f"{long.count(2)} signs have two syllables, and {long.count(3)} have three")
        return bool(wrong)
    else:
        print(__doc__)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except glyphs.Problem as problem:
        sys.exit(f"Problem: {problem}")
