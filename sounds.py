#!/usr/bin/env python3
"""How Latis sounds: two atoms make a glyph, and a glyph is one syllable.

sounds.py                check every syllable and every word
sounds.py say WORDS...   how words sound: "old wolf"
sounds.py hear SOUND     a sound back into atoms: "penfë"
sounds.py record         speak every syllable into docs/sounds.mp3, for the website
                         (needs espeak-ng and ffmpeg)

The first atom is the consonant and the second is the vowel. The opposite of an
atom has the same consonant with a voice, or the same vowel with an n after it.
An atom that is left over at the end of a word has a short, weak vowel: ë.
Every word starts with a stressed syllable.
"""
import hashlib
import re
import subprocess
import sys
from array import array

import grids

# atom: consonant, consonant of its opposite, vowel. The opposite's vowel ends in n.
SOUNDS = {
    "x": ("f", "v", "a"),
    "equal": ("t", "d", "i"),
    "union": ("l", "r", "u"),
    "and": ("w", "y", "oi"),
    "excess": ("p", "b", "ai"),
    "successor": ("k", "g", "e"),
    "interior": ("s", "z", "o"),
    "potential": ("ch", "j", "au"),
}
WEAK = "ë"

RECORDING = grids.HERE / "docs" / "sounds.mp3"
SLOT = 0.7  # seconds for each syllable in the recording
RATE = 22050
# How the voice, which speaks Esperanto, spells our sounds.
SPELLING = {"ch": "ĉ", "j": "ĝ", "y": "j", "w": "ŭ", "ai": "aj", "oi": "oj", "au": "aŭ"}
WEAK_CODES = {"ch": "tS", "j": "dZ", "y": "j", "r": "R"}


class Sounds:
    def __init__(self, latis):
        self.start, self.end, self.number = {}, {}, grids.atom_numbers(latis)
        for one, other in latis.atoms:
            soft, voiced, vowel = SOUNDS[one]
            self.start[one], self.start[other] = soft, voiced
            self.end[one], self.end[other] = vowel, vowel + "n"
        starts = {sound: atom for atom, sound in self.start.items()}
        ends = {sound: atom for atom, sound in self.end.items()}
        self.back = {a + b: (starts[a], ends[b]) for a in starts for b in ends} | {a + WEAK: (starts[a],) for a in starts}
        # no syllable starts with a vowel or an n, so it's always clear where the next one starts
        self.syllable = re.compile("|".join(sorted(self.back, key=len, reverse=True)))

    def say(self, row):
        """The syllables of a row of atoms."""
        return [self.start[row[i]] + (self.end[row[i + 1]] if i + 1 < len(row) else WEAK) for i in range(0, len(row), 2)]

    def hear(self, sound):
        """A sound back into a row of atoms."""
        row, at = [], 0
        while at < len(sound):
            if not (some := self.syllable.match(sound, at)):
                raise grids.Problem(f"no syllable starts at “{sound[at:]}”")
            row += self.back[some[0]]
            at = some.end()
        return row


    def all(self):
        """Every syllable, in the order of the recording: all pairs of atoms by number, then the single ones."""
        atoms = sorted(self.start, key=self.number.get)
        return [self.start[a] + self.end[b] for a in atoms for b in atoms] + [self.start[a] + WEAK for a in atoms]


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
    parts = [(start, end) for some in sounds.all() for start, end in [(some[:-1], WEAK) if some.endswith(WEAK) else next((a, b) for a in sounds.start.values() for b in sounds.end.values() if a + b == some)]]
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
    sounds, wrong = Sounds(latis), []
    if len(sounds.back) != 16 * 16 + 16:
        wrong.append("two pairs of atoms sound the same")
    heard = {}
    for name, row in latis.words.items():
        sound = "".join(sounds.say(row))
        if sounds.hear(sound) != list(row):
            wrong.append(f"{name} doesn't come back from “{sound}”")
        if heard.setdefault(sound, tuple(row)) != tuple(row):
            wrong.append(f"{name} sounds like another word")
    if not RECORDING.exists() or mark(sounds).encode() not in RECORDING.read_bytes()[:4096]:
        wrong.append("docs/sounds.mp3 is missing or out of date: run ./sounds.py record")
    return wrong


def main(args):
    import dictionary
    latis = dictionary.Dictionary()
    for name in latis.made:
        latis.find(name)
    sounds = Sounds(latis)
    if args[:1] == ["say"] and args[1:]:
        for text in grids.split(" ".join(args[1:]), " "):
            print(f"{text:16} {'-'.join(sounds.say(latis.piece(text)))}")
    elif args[:1] == ["hear"] and len(args) == 2:
        row = sounds.hear(args[1].replace("-", ""))
        latis.parse(row)
        who, idea = latis.unnamed(row) or ("", row)
        print(" ".join(row))
        for name, made in latis.words.items():
            if list(made) == idea:
                print(f"{who} is called “{name}”" if who else name)
    elif args == ["record"]:
        record(sounds)
    elif not args:
        wrong = check(latis)
        long = sorted(len(sounds.say(row)) for row in latis.words.values())
        print(*wrong, f"{len(sounds.back)} syllables, and {len(long)} words that all come back from their sound" if not wrong else f"{len(wrong)} problems", sep="\n")
        print(f"Syllables in a word: {long[len(long) // 2]} in the middle, {long[-1]} at most")
        return bool(wrong)
    else:
        print(__doc__)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except grids.Problem as problem:
        sys.exit(f"Problem: {problem}")
