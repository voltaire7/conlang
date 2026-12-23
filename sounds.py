#!/usr/bin/env python3
"""How Latis sounds: every building block is one syllable.

sounds.py                check every syllable and every word
sounds.py say TEXT       how a sentence sounds: "I want(x, sleep)"
sounds.py hear SOUND     a sound back into words
sounds.py record         speak every syllable into docs/sounds.mp3, for the website
                         (needs espeak-ng and ffmpeg)

Partners have the same vowel, and one has a voice where the other has none: pa and
ba. The nine blocks without a partner have a short, weak vowel: ë. So the shape of
a half already says how it sounds. Halves that mean nothing are silent.

Every word is stressed on its first block.
"""
import hashlib
import re
import subprocess
import sys
from array import array
from collections import Counter

import grids

# Without and with a voice.
CONSONANTS = [("p", "b"), ("t", "d"), ("k", "g"), ("s", "z"), ("f", "v"), ("ch", "j"), ("l", "r"), ("w", "y")]
VOWELS = ["a", "i", "u", "e", "o", "ai", "oi", "au", "oin"]  # the last one is for the last eight pairs
WEAK = "ë"
PLAIN = [one for pair in CONSONANTS for one in pair]
# The order of the recording.
STARTS = ["f", "t", "p", "k", "l", "s", "ch", "w", "y", "j", "z", "r", "g", "b", "d", "v"]
ENDS = ["a", "i", "ai", "e", "u", "o", "au", "oi", "oin", "aun", "on", "un", "en", "ain", "in", "an"]

RECORDING = grids.HERE / "docs" / "sounds.mp3"
SLOT = 0.7  # seconds for each syllable in the recording
RATE = 22050
# How the voice, which speaks Esperanto, spells our sounds.
SPELLING = {"ch": "ĉ", "j": "ĝ", "y": "j", "w": "ŭ", "ai": "aj", "oi": "oj", "au": "aŭ"}
WEAK_CODES = {"ch": "tS", "j": "dZ", "y": "j", "r": "R"}


class Sounds:
    def __init__(self):
        self.of = {}
        for block, (place, second) in grids.blocks().place.items():
            if place < 72:
                self.of[block] = CONSONANTS[place % 8][second] + VOWELS[place // 8]
            else:
                self.of[block] = PLAIN[place - 72] + WEAK
        self.block = {sound: block for block, sound in self.of.items()}
        self.syllable = re.compile("|".join(sorted((a + b for a in STARTS for b in [*ENDS, WEAK]), key=len, reverse=True)))

    def word(self, blocks):
        """The syllables of a row of blocks."""
        return [self.of[block] for block in blocks]

    def say(self, latis, *texts):
        """The syllables of a sentence: a row for each word."""
        return [self.word(word) for some in grids.in_words(latis, texts) for word in some]

    def hear(self, latis, sound):
        """A sound back into words. There is a space between words."""
        words = []
        for word in sound.split():
            words.append([])
            while word:
                if not (one := self.syllable.match(word)) or one[0] not in self.block:
                    raise grids.Problem(f"no syllable starts at “{word}”")
                words[-1].append(self.block[one[0]])
                word = word[one.end():]
        return grids.from_words(latis, words)

    def all(self):
        """Every syllable, in the order of the recording. The language doesn't use all of them."""
        return [a + b for a in STARTS for b in ENDS] + [a + WEAK for a in STARTS]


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
            raise grids.Problem(f"“{start}{end}” is too long for its place in the recording")
        whole.extend([0] * before)
        whole.extend(wave)
        whole.extend([0] * (slot - before - len(wave)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-",
                    "-metadata", f"title={mark(sounds)}", "-id3v2_version", "4", "-b:a", "40k", str(RECORDING)], input=whole.tobytes(), check=True)
    print(f"wrote {RECORDING.relative_to(grids.HERE)}: {len(parts)} syllables")


def check(latis):
    """What is wrong with the sounds, if anything."""
    sounds, wrong, heard = Sounds(), [], {}
    used = [*sounds.of.values()]
    wrong += [f"{sound} means two things" for sound, n in Counter(used).items() if n > 1]
    wrong += [f"{sound} isn't in the recording" for sound in used if sound not in sounds.all()]
    for name in latis.words:
        sound = " ".join(map("".join, sounds.say(latis, name)))
        if grids.meant(latis, sounds.hear(latis, sound)) != grids.meant(latis, [name]):
            wrong.append(f"{name} doesn't come back from “{sound}”")
        if heard.setdefault(sound, name) != name:
            wrong.append(f"{name} sounds like {heard[sound]}")
    if not RECORDING.exists() or mark(sounds).encode() not in RECORDING.read_bytes()[:4096]:
        wrong.append("docs/sounds.mp3 is missing or out of date: run ./sounds.py record")
    return wrong


def main(args):
    import dictionary
    latis = dictionary.Dictionary()
    for name in latis.made:
        latis.find(name)
    sounds = Sounds()
    if args[:1] == ["say"] and args[1:]:
        texts = grids.split(" ".join(args[1:]), " ")
        names = [latis.find(text) for text in texts]
        said = [sounds.word(latis.spelling[name]) for name in names] if all(name in latis.spelling for name in names) else sounds.say(latis, *texts)  # only words, or a sentence
        print(" ".join(map("-".join, said)))
    elif args[:1] == ["hear"] and args[1:]:
        print(" ".join(sounds.hear(latis, " ".join(args[1:]).replace("-", ""))))
    elif args == ["record"]:
        record(sounds)
    elif not args:
        wrong = check(latis)
        long = sorted(map(len, latis.spelling.values()))
        print(*wrong, f"{len(sounds.of)} blocks, and {len(long)} words that all come back from their sound" if not wrong else f"{len(wrong)} problems", sep="\n")
        print(f"Syllables in a word: {sum(long) / len(long):.1f} on average, {long[-1]} at most")
        return bool(wrong)
    else:
        print(__doc__)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except grids.Problem as problem:
        sys.exit(f"Problem: {problem}")
