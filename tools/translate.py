#!/usr/bin/env python3
"""Translates English into Latis.

  translate.py "She heard the dog."        translate
  translate.py exact "She heard the dog."  and say when, and how many
  translate.py text.txt                    translate a file
  translate.py draw "..." or text.txt      translate and draw it (translation.svg)
  translate.py test                        try all sentences of english/say-tests.txt
  translate.py learn                       write down how they are said now: read what changed

english.py reads the English, this file finds out who is who and which meaning a word has,
and say.py writes the signs. It works by rules, so it never makes anything up. Words that
it doesn't know are left out, and it says so.
"""
import re
import sys
import unicodedata
from pathlib import Path

import agreement
import english
import glyphs
import say
from doubt import rivals
from english import GAP, TOWARDS, Clause, English, Join, Node, Np
from vocabulary import HERE, Vocabulary

SAID = HERE / "english/say-tests.txt"

HOLDS = set("kilo gram litre weight-unit twelve drinking-glass mug carton can spoon packet tin cup glass bottle bowl group system herd crowd bag box drop pile slice basket bucket plate handful heap pair bunch jar barrel pot army list forest mountain sea flock row series".split())

KIN = set("child baby mother father parent son daughter sibling brother sister twin grandparent grandfather grandmother grandchild uncle aunt cousin nephew niece "
          "one-of ancestor descendant spouse husband wife bride groom friend lover enemy rival companion leader follower part piece half opposite".split())

MOTION = {"go", "come", "return", "travel", "walk", "run", "drive", "fly", "swim", "come-back", "ride", "sail", "hurry", "bring-along", "bring", "carry", "send"}

YOUNG = set("son daughter grandson granddaughter prince princess nephew niece brother sister boy girl schoolboy schoolgirl".split())

SENT = {"send", "hire", "pay"}

THINGS = set("type iron water milk mark nail stamp seal film queue score flood smoke handle heap pile knot load pin plug shelter slice spell stain strip whip whistle wreck".split())  # as verbs, these are always the word with -it

MEN = set("""Adam Alan Albert Andrew Anthony Arthur Ben Benjamin Bill Billy Bob Brian Carl Carlos Charles Charlie Chris Colin Daniel Dan Dave David Dennis Diego Edward Eric Ethan Felix Frank Fred Gary Geoff George Gerald Graham Greg Harry Henry Hugo Ian Isaac
    Ivan Jack Jacob Jake James Jason Jeff Jerry Jim Joe John Jonathan Joseph Josh Juan Karl Keith Ken Kevin Leo Leon Liam Louis Lucas Luke Marco Mark Martin Matthew Matt Max Michael Mike Mohammed Nathan Neil Nick Noah Oliver Omar Oscar Owen Pablo Patrick Paul Pedro
    Pete Peter Philip Phil Ralph Richard Rick Rob Robert Roger Ryan Sean Simon Stephen Steve Steven Stuart Thomas Tim Toby Tom Tony Victor Walter William Socrates""".split())

WOMEN = set("""Abigail Alice Amanda Amelia Amy Ana Andrea Angela Ann Anna Anne Barbara Bella Beth Betty Brenda Carla Carol Caroline Catherine Charlotte Chloe Christine Claire Clara Daisy Diana Donna Dorothy Elena Elizabeth Ella Ellen Emily Emma Eva Eve Fatima Fiona
    Grace Hannah Heather Helen Ida Irene Isabel Jane Janet Jennifer Jenny Jessica Joan Judith Julia Julie Karen Kate Katie Laura Lena Lily Linda Lisa Liz Louise Lucy Lydia Maggie Margaret Maria Marie Martha Mary Maya Megan Mia Molly Nancy Naomi Nina Nora Olivia Patricia Paula Rachel
    Rebecca Rita Rosa Rose Ruth Sandra Sara Sarah Sofia Sophia Sophie Stella Susan Susie Tina Vera Victoria Wendy Zoe""".split())

NOUNS = {"flat": "apartment", "sink": "basin", "chemist": "pharmacy", "ring": "ring-jewel", "watch": "wristwatch", "match": "contest", "cook": "cook-person", "guard": "guard-person", "park": "park-place", "letter": "mail-letter", "store": "shop", "present": "gift",
         "play": "drama", "dress": "dress-clothes", "fly": "fly-insect", "stick": "stick-wood", "sink": "basin", "tie": "tie-clothes", "flat": "apartment", "fine": "fine-payment", "shower": "shower-bath"}

QUALITIES = {"kind": "kind-hearted", "mean": "cruel", "second": "second-one", "light": "lightweight", "patient": "patience", "close": "near", "fine": "good", "last": "last-one", "well": "healthy"}

DEEDS = {"sign": "sign-it", "bark": "bark-it", "rest": "rest-it", "wave": "wave-it", "train": "train-it", "land": "land-it", "set": "set-it", "book": "reserve", "tear": "tear-up", "charge-it": "charge"}

HARD = set("bed rock ground floor stone bread wood seat chair surface wall ice metal nut shell".split())

RIDES = set("bus train taxi plane airplane ferry tram subway metro cab ship".split())

PAINTED = set("kitchen wall room house door fence gate ceiling boat chair table nail window bedroom bathroom shed car bike bench floor roof cupboard".split())

PLACES = set("shop cafe restaurant house flat apartment farm hotel bakery factory bar school garage garden cottage company office".split())

LESS_OF = set("work sleep talk speak walk run laugh cry smile travel worry eat drink smoke exercise read write study practise practice play sing dance rest hurt help listen think complain argue swim cook".split())  # to work more: more of the work itself, and not of something else

OPENED = set("door window box letter mail-letter book bag jar bottle gift present wallet envelope drawer gate parcel package suitcase lid can purse chest cupboard shop cafe restaurant museum bakery".split())

CATCHABLE = set("bus train tram plane flight boat ferry target goal shot ball meeting lesson class appointment chance opportunity turn call point mark deadline exit stop connection show film".split())  # to miss one is not to long for it

CHARGED = set("battery phone telephone laptop computer car camera toy torch".split())

MONEY = set("dollar euro pound cent coin money-unit penny".split())

CHANCE = set("Betty Bill Billy Eve Mark Pat Peter Rob Sue Will".split())  # these only look like a word: a Bill is no invoice

LANDS = set("China Turkey Bath Reading Nice Cork New North South East West Great United Saint San Los Mr Mrs Ms Miss Dr Prof St Sir Lord Lady King Queen Uncle Aunt".split())  # and these don't name anyone by an idea

TOWNS = set("town city village country market street station school shop supermarket park beach sea airport home work barn office".split())  # "it" is seldom one of these

BROKEN = set("clock watch phone telephone radio lamp television tv camera printer oven stove lift elevator heater heating fridge toaster fan button key torch battery machine toilet shower tap bell doorbell alarm".split())  # when these don't work, they are broken

MACHINES = set("motorcycle car engine machine bike bicycle boat bus truck van tractor computer lawnmower motor plane scooter lorry".split())

FELT_BY = set("glad happy sad sorry surprised pleased delighted disappointed proud".split())  # happy to see her: because of it

CHILDREN = set("child boy girl kid pupil student son daughter brother sister baby grandchild schoolchild".split())

GROUPS = set("class family team crew police government company crowd audience army couple staff band".split())

FELT = set("hungry thirsty tired afraid frightened happy sad scared angry sleepy ill sick alive dead lonely friendly thin fat asleep young shy frighten".split())


def sentences(text):
    """The sentences of a text, and what is said in them: ("said the king", (["I am cold"], all of it))."""
    held = []
    text = re.sub(r"\b(You (?:look|seem|sound) (?:very |so |a bit )?\w+), (are|do|did|have|can|will)(?= (?:I|you|we|they|he|she|it)\b[^.!]*\?)", lambda m: f"{m[1]}. {m[2].capitalize()}", text)
    if '"' not in text:  # I am cold, said the king.
        verbs, who = "said|asked|cried|answered|replied|shouted|whispered|thought", r"(?:(?:the|my|our|your|his|her|their|a|an) (?:[a-z]+ )?[a-z]+|he|she|they|I|[A-Z][a-z]+)"
        text = re.sub(rf"(?<![^.!?])(\s*)(?!(?:When|If|Because|After|Before|While|As|Although|Though|Since|Until|Once|Then|So|But|And|Yesterday|Today|Suddenly|Finally|In|On|At|One|The next|That)\b)([A-Z][^.!?]*?), ((?:{verbs}) {who}|{who} (?:{verbs}))(?:, ([^.!?]+))?([.!?])", lambda m: f'{m[1]}"{m[2]}{", " + m[4] if m[4] else ""}{m[5]}" {m[3]}.', text)

    def hold(match):
        held.append(match[1])
        last = match[1].rstrip()[-1:]
        return f" <{len(held) - 1}>" + ("" if last in ",;:" or last not in ".!?" else "")
    marked = re.sub(r'"([^"]*)"', hold, text)
    ends = {i for i, q in enumerate(held) if q.rstrip()[-1:] in (".", "!", "?")}
    # a quote that ends a sentence ends it outside too, unless "said the king" comes next
    marked = re.sub(r"<(\d+)>(?=\s*(?:[A-Z<]|$))", lambda m: f"<{m[1]}>." if int(m[1]) in ends else m[0], marked)
    verbs = "said|asked|cried|answered|replied|shouted|whispered|called|thought|says|asks"
    for sentence in re.findall(r"(?:[^.!?]|\.(?=\d))+[.!?]*", marked):
        if not re.search(r"\w", sentence):
            continue
        some = [held[int(k)] for k in re.findall(r"<(\d+)>", sentence)]
        if not some:
            yield sentence.strip(), None
            continue
        shown = re.sub(r"\s*<(\d+)>", lambda m: f' "{held[int(m[1])]}"', sentence).strip()
        frame = re.sub(r"<\d+>[,.]?", " ", sentence).strip(" ,.:")
        frame = re.sub(rf"^({verbs}) ((?:the|a|an|his|her|my|our|your|their) (?:(?!and |to |with |in |at |from )[a-z-]+ )*(?!and\b|to\b|with\b)[a-z-]+|[A-Z]\w+|he|she|they|i)\b(?= |,|$)", r"\2 \1", frame)
        yield re.sub(r"\s+", " ", re.sub(r"[,:]\s*$", "", frame)), (some, shown.removesuffix('".') + '"' if shown.endswith('".') else shown)


class Reader:
    """Reads a text, and remembers who was in it."""

    def __init__(self):
        self.words = Vocabulary()
        self.english = English(self.words)
        self.english.people = MEN | WOMEN
        self.start()

    def start(self):
        self.people, self.last, self.kinds, self.count, self.story, self.told = {}, [], {}, 0, False, {}
        self.source, self.mistakes = "", []  # verbs that don't go with who they're about
        self.unknown, self.loose = [], []  # words that nobody knows, and what couldn't be read
        self.prons, self.again, self.plural = [], set(), set()
        self.hint = self.sought = self.mine = self.met = None
        self.refs, self.keep, self.pair, self.voice, self.holder, self.subject = {}, [], None, None, None, None
        self.nobody, self.wares, self.joined, self.couple = set(), set(), False, None
        self.members, self.called, self.whole, self.seen, self.count_said, self.parts = {}, None, {}, {}, 0, set()
        self.lately, self.repairs, self.taken = None, False, set()
        self.born, self.weight, self.nouns, self.noun, self.lost, self.several, self.cash = {}, {}, {}, None, None, None, None
        self.english.names = set()

    def read(self, text):
        trees, skipped, strange = self.english.read(text)
        self.mistakes += [(text, *found) for found in agreement.find(trees, text) if found[0].lower() in self.source]
        self.senses(trees)
        return trees, skipped, strange

    def new(self, kind=""):
        self.count += 1
        self.kinds[self.count] = kind
        return self.count

    def number(self, np):
        """The number of someone: the same one for the same person."""
        if np.ref is not None:
            return np.ref
        if id(np) not in self.refs:
            weight, last, taken, many = dict(self.weight), self.last[-8:], set(self.taken), self.count
            self.refs[id(np)] = self.find(np)
            if np.pron in ("he", "she", "it", "they") and not self.voice and (other := rivals(self, np, self.refs[id(np)], weight, last, taken, TOWNS | PLACES)):
                self.prons.append((np.pron, *other))
            if np.words and self.refs[id(np)] <= many:
                self.again |= {w for w, _ in np.words}
            self.keep.append(np)  # or another one could get its id
            n = self.refs[id(np)]
            self.seen[n] = self.count_said
            self.born.setdefault(n, self.count_said)
            self.weight[n] = self.weight.get(n, 0) + (1.2 if np.pron in ("he", "she", "it", "they") else 0.3 if self.sought == id(np) else 1.5 if np.det == "a" else 1)
            if np.words:
                if self.joined and np.owner is not None and np.owner.words and self.english.folk(np):  # the farmer's son: it's sooner about Peter, whose name we know
                    self.weight[n] -= 0.9
                self.nouns.setdefault(n, np.words[-1])
                if n not in self.last and not self.english.is_time(np) and not np.none:
                    self.last.insert(0, n)
        if id(np) in self.refs:
            if np.number not in (None, 1, "?") and np.words and np.many is not False:
                self.plural.add(self.refs[id(np)])
        return self.refs[id(np)]

    def is_animal(self, word):
        return word in ("cat", "dog", "mouse", "horse") or self.words.is_a(word, "animal", "pet")

    def is_ware(self, word):
        """Whether someone could sell it: a bicycle, and not the end of August."""
        return self.words.topic.get(self.english.known.get(word)) in ("Things", "Everyday") and word not in MONEY | {"money"}

    def known_as(self, name):
        """Who was named before with more of a name, or with less of it: Billy Butcher, and then Billy."""
        parts = set(name.split())
        some = {n for other, n in self.people.items() if isinstance(other, str) and other[0].isupper() and (parts < (known := set(other.split())) or known < parts) and not (parts & known) <= LANDS}
        return some.pop() if len(some) == 1 else None

    def idea(self, name):
        """The words that a name is made of, if it has any: Rose, or Billy Butcher."""
        parts = name.split()
        if parts[0] in LANDS:
            return ""
        some = [english.SAME.get(p.lower(), p.lower()) for p in parts if p not in CHANCE]
        return " ".join(p for p in some if p in self.english.known )

    def head(self, np):
        return np.words[-1][0] if np.words else "thing"

    def related(self, word, head=None):
        """Whether a word is about two: a friend of someone, a part of something."""
        word = self.english.known.get(word, word)
        if word == "half" and head not in (None, "half"):  # half of her salary is half the salary, and not half of her
            return False
        return word in KIN or word in ("middle", "centre", "brain", "thumb") or self.words.is_a(word, "part")

    def owner(self, np, mine=None, of=""):
        """The number of whoever something belongs to: "his" is most likely about the one who does it."""
        if np.ref is None and id(np) not in self.refs:
            if np.pron == "they" and of in ("parent", "mother", "father", "grandmother", "grandfather", "teacher") and not (self.subject in self.plural and self.nouns.get(self.subject, ("",))[0] in CHILDREN):
                hint, self.hint = self.hint, "children"
                taken, self.taken = self.taken, {mine}
                self.number(np)
                self.hint, self.taken = hint, taken
                return self.number(np)
            subject, wants = self.subject, {"he": "man", "she": "woman"}.get(np.pron)
            if wants and self.met and self.met[0] == np.pron and self.met[1] not in (mine, subject) and self.kinds.get(subject) != wants:
                self.refs[id(np)] = self.met[1]  # the officer thanked her and wrote down her address
                return self.met[1]
            if np.pron in ("he", "she", "it", "they") and subject is not None and subject != mine and not np.notmine and not (wants and subject in self.nobody and any(self.kinds.get(n) in (wants, "name", "someone") and n not in self.nobody for n in self.last)) and not (wants and subject in self.plural) and subject not in (self.people.get("i"), self.people.get("you"), self.people.get("we")) \
                    and (self.kinds.get(subject) in (wants, *([] if any(self.kinds.get(n) in (wants, "someone") and n not in (self.people.get("i"), self.people.get("you")) for n in self.last) else [""]), "name", "someone") or not wants and (np.pron == "they" and (subject in self.plural or self.nouns.get(subject, ("",))[0] in GROUPS or not any(n in self.plural for n in self.last)) or np.pron != "they" and self.kinds.get(subject) in ("thing", ""))):
                self.refs[id(np)] = subject
                if wants:
                    self.kinds[subject] = wants
            else:
                taken, self.taken = self.taken, {mine, *([subject] if np.notmine else [])}
                self.number(np)
                self.taken = taken
        return self.number(np)

    def find(self, np):
        pron = np.pron
        if self.voice and pron in ("i", "you"):
            return self.voice[pron]
        if np.name:
            if np.name not in self.people:
                first = np.name.split()[0]
                self.people[np.name] = self.known_as(np.name) or self.new("man" if first in MEN or first == "Mr" else "woman" if first in WOMEN or first in ("Mrs", "Ms", "Miss") else "name")
            return self.people[np.name]
        if pron in ("i", "you", "we"):
            if pron not in self.people:
                self.people[pron] = self.new("someone")
            return self.people[pron]
        if pron in ("he", "she", "it", "they"):
            if self.mine and self.mine[0] == pron and self.mine[1] not in self.taken:  # his mother made him eat
                return self.mine[1]
            wants = {"he": "man", "she": "woman"}.get(pron)
            if self.holder is not None and (pron == "they" or self.holder not in self.plural) and self.holder not in (self.people.get("i"), self.people.get("you")) and pron != "it" and self.kinds.get(self.holder) in (wants, "", "name", "someone") and self.holder not in self.taken:
                self.kinds[self.holder] = wants or self.kinds[self.holder]  # "he said that he": most likely the same one
                return self.holder
            if self.joined and pron in ("it", "they") and self.subject is not None and self.subject not in self.taken and self.kinds.get(self.subject) in ("", "thing"):
                return self.subject  # the city burned because it was dry
            if pron == "they" and self.pair and not set(self.pair) & self.taken and None not in self.pair:  # the cat and the mouse
                n = self.new("")
                self.plural.add(n)
                self.members[n] = self.whole[n] = list(self.pair)
                return n
            if pron == "they" and self.hint == "children" and not any(n in self.plural and n not in self.taken and self.nouns.get(n, ("",))[0] in CHILDREN for n in self.last):  # their parents: the boy's and his sister's
                pair = [n for n in reversed(self.last) if self.nouns.get(n, ("",))[0] in CHILDREN and n not in self.taken and n not in self.plural][:2]
                if len(pair) == 2:
                    n = self.new("someone")
                    self.plural.add(n)
                    self.members[n] = self.whole[n] = pair
                    return n
            if pron == "they" and self.hint == "children":  # they told their parents
                for n in reversed(self.last):
                    if n in self.plural and n not in self.taken and self.nouns.get(n, ("",))[0] in CHILDREN:
                        return n
            folks = [n for n in reversed(self.last) if self.kinds.get(n) in ("man", "woman", "someone", "name") and n not in self.nobody and n not in self.taken and n not in self.plural and n not in (self.people.get("i"), self.people.get("you"))]
            many = [n for n in self.last if n in self.plural and self.nouns.get(n)]
            if self.called and pron in ("he", "she") and self.hint == "comer" and self.called[1] == self.count_said - 1 and self.called[0] not in self.taken and self.kinds.get(self.called[0]) in (wants, "someone", ""):
                self.kinds[self.called[0]] = wants  # she called his son; he came at once
                return self.called[0]
            if pron == "they" and self.hint == "friends" and len(folks) > 1 and not any(self.seen.get(n, 0) > self.count_said - 2 and self.nouns[n][0] not in GROUPS for n in many):
                n = self.new("someone")
                self.plural.add(n)
                self.members[n] = self.whole[n] = list(self.couple or folks[:2])
                return n
            late = pron == "they" and len(folks) > 1 and many and not set(folks[:2]) & self.parts and self.seen.get(folks[1], 0) > max(self.seen.get(n, 0) for n in many) + 1 and self.count_said - self.seen.get(folks[1], 0) < 2  # the two who were just spoken of, and not the others from long ago
            for n in sorted(self.last[:-9:-1], key=lambda n: -self.weight.get(n, 0)) if pron == "they" and not late else ():
                if (n in self.plural or self.nouns.get(n, ("",))[0] in GROUPS) and n not in self.taken and not self.taken & set(self.whole.get(n, ())) and n not in self.nobody and not (self.hint == "human" and self.kinds.get(n) not in ("man", "woman", "someone", "name") and self.nouns.get(n, ("",))[0] not in GROUPS and self.nouns.get(n)):
                    return n
            if pron == "they":  # the farmer and his wife
                pair = [n for n in reversed(self.last) if self.kinds.get(n) in ("man", "woman", "someone", "name") and n not in self.nobody and n not in self.taken and n not in (self.people.get("i"), self.people.get("you"))]
                near = [n for n in pair if self.count_said - self.seen.get(n, 0) < 4]
                if len(near) > 2 and not self.taken:  # whose boat it was matters less than who brought it, and to whom
                    near.sort(key=lambda n: -self.weight.get(n, 0))
                    pair = near
                pair = pair[:2]
                if len(pair) == 1 and self.taken:  # they visited her: the boy and his dog
                    pair += [n for n in reversed(self.last) if self.kinds.get(n) == "" and n not in self.taken and n not in self.plural and n not in pair][:1]
                if len(pair) == 2 and self.last and set(self.last[-3:]) & set(pair):
                    n = self.new("")
                    self.plural.add(n)
                    self.members[n] = self.whole[n] = pair
                    return n
            if pron == "it" and self.hint == "lifeless":  # it burned: the toast, and not the cat
                for n in reversed(self.last):
                    if self.kinds.get(n) == "thing" and n not in self.taken and n not in self.nobody and n not in self.plural:
                        return n
            if pron == "it" and self.hint == "box":  # she put grass in it: in the box
                some = [n for n in self.last if self.nouns.get(n, ("",))[0] in HOLDS | OPENED | {"pocket", "pan", "oven", "fridge", "nest", "cage", "car", "drawer", "hole"} and n not in self.taken and n not in self.plural]
                if some and self.count_said - self.seen.get(some[-1], 0) < 3:
                    return some[-1]
            if pron == "it" and self.hint == "machine" and self.sought is None and self.repairs:  # money to repair it: the roof, and not the storm
                some = [n for n in self.last if n in self.nouns and self.is_ware(self.nouns[n][0]) and n not in self.taken and n not in self.plural and n not in self.nobody]
                if some and not any(self.nouns[n][0] in MACHINES for n in some):
                    return max(some, key=lambda n: self.weight.get(n, 0))
            if pron == "it" and self.hint == "machine":  # it started: the motorcycle, and not the petrol
                some = [n for n in self.last if self.nouns.get(n, ("",))[0] in MACHINES | {"horse", "donkey", "camel", "elephant"} and n not in self.taken and n not in self.plural]
                if some:
                    return max(some, key=lambda n: self.weight.get(n, 0))
            if pron == "it" and self.hint == "lost" and self.lost in self.last and self.lost not in self.taken:  # he lost his ring, and looked for it
                return self.lost
            if pron == "it" and self.hint == "latest":  # it was the ring: what was just found
                for n in reversed(self.last):
                    if self.kinds.get(n) in ("thing", "") and n != self.subject and n not in self.taken and n not in self.nobody and n not in self.plural:
                        return n
            if pron == "it":  # she looked for her; it was hungry: the cat
                for n in self.last:
                    if self.kinds.get(n) in ("man", "woman") and self.is_animal(self.nouns.get(n, ("",))[0]):
                        self.kinds[n] = ""
            both = {m for n in self.last if self.weight.get(n, 0) > 1 for m in self.whole.get(n, ())}  # Tom and Lisa were spoken of together
            for sure in (True, False):
                for n in sorted(reversed(self.last), key=lambda n: -self.weight.get(n, 0) - ((0.3 if n in both else 0.8) if wants and self.kinds.get(n) == wants else 0) + (1 if pron == "it" and self.nouns.get(n, ("",))[0] in TOWNS and n not in self.wares else 0)):  # whoever the text is about comes to mind first
                    if pron != "they" and n in self.plural and self.nouns.get(n, ("",))[0] not in ("money-unit", "coin"):
                        continue
                    kind = self.kinds.get(n)
                    if sure and pron == "it" and (self.hint == "alive" and kind != "" or self.hint == "open" and self.nouns.get(n, ("",))[0] not in OPENED):
                        continue
                    if self.hint == "ware" and sure and n in self.nouns and not self.is_ware(self.nouns[n][0]) and self.nouns[n][0] not in PLACES and kind != "":  # they had sold it: not the money
                        continue
                    if self.hint == "handy" and sure and self.nouns.get(n, ("",))[0] in TOWNS | PLACES:  # he gave it back: not the house
                        continue
                    if n in self.taken or n in (self.people.get("i"), self.people.get("you"), self.people.get("we")) or n in self.nobody or pron in ("he", "she") and kind == "thing" or pron == "it" and kind in ("man", "woman", "name", "someone"):
                        continue
                    if wants and kind in ("man", "woman") and kind != wants:
                        continue
                    if not sure or wants and kind in (wants, "someone") or pron == "it" and kind in ("thing", ""):
                        if wants and kind != "thing":
                            self.kinds[n] = wants
                        return n
            n = self.new(wants or ("thing" if pron == "it" else ""))
            if pron == "they" and self.hint == "human" and self.last:  # they had already sold it: people that weren't named
                self.nouns[n] = "people", ""
                self.plural.add(n)
            return n
        if pron == "those" and np.of and np.owner is not None and np.owner.pron == "they":  # one of the men is a man
            self.parts.add(self.count + 1)
            return self.new(next((self.kinds.get(n) for n in reversed(self.last) if n in self.plural and self.kinds.get(n) in ("man", "woman", "someone", "thing")), ""))
        if pron or np.items or not np.words:
            return self.new("someone" if pron in ("someone", "who", "everyone", "nobody") else "thing" if pron == "something" else "")
        head = self.head(np)
        owner = np.owner and not np.owner.gap and not np.of and self.owner(np.owner, None, head) or None
        if head in ("brother", "sister", "twin", "friend") and owner is not None and len(np.words) == 1 and self.nouns.get(owner, ("",))[0] == head and owner not in self.plural:
            for n in reversed(self.last):
                if n != owner and n not in self.plural and n not in self.taken and self.nouns.get(n, ("",))[0] == head:
                    return n
        if (np.det == "the" or np.owner) and not np.fresh:
            for (name, whose), n in reversed([(k, n) for k, n in self.people.items() if isinstance(k, tuple)]):
                if n in self.plural and (np.many is False and np.owner or np.ones and not np.many):  # two friends; his friend
                    if name == head and np.ones and not np.owner and n not in self.members and np.det == "the":
                        np.among = n
                    continue
                if n in self.plural and name == head and np.many is False and any(d in ("excess", "most") or w in ("first", "second-one", "last-one", "other") for w, d in np.words[:-1]) and not np.owner and n not in self.members:  # two sisters; the older sister is one of them
                    np.among = n
                    continue
                fresh = {w for w, _ in np.words} - {w for w in self.told.get(n, ()) if isinstance(w, str)} - {head}
                if name == head and n not in self.taken and not fresh - {"other", "same"} and (owner is None or whose in (None, owner)):
                    return n
        if np.det == "the" and not np.owner and len(np.words) > 1:  # the older brother, once more
            for n in reversed(self.last):
                if n not in self.taken and self.nouns.get(n, ("",))[0] == head and (n in self.plural) == bool(np.many) and all((w, d) in self.told.get(n, ()) for w, d in np.words[:-1]):
                    return n
        if np.det == "the" and not np.owner and len(np.words) > 1 and not {w for w, _ in np.words} & {"other", "another", "same", "second-one", "last-one", "first", "next", "new"} and (n := self.people.get((head, None))) is not None and np.among is None \
                and n not in self.taken and not (np.ones and not np.many and n in self.plural) and not any(isinstance(w, tuple) and w[0] not in (head, "all") for w in self.told.get(n, ())):  # a cake; the black cake
            return n
        if np.det == "the" and head in ("man", "woman", "boy", "girl") and len(np.words) == 1:  # his granddaughter came; the girl was cold
            for (name, whose), n in reversed([(k, n) for k, n in self.people.items() if isinstance(k, tuple)]):
                young, kind = name in YOUNG, self.kinds.get(n)
                if n not in self.taken and n not in self.plural and name not in ("king", "queen", "man", "woman", "boy", "girl", "god", "father", "mother", "husband", "wife") \
                        and kind == {"boy": "man", "girl": "woman"}.get(head, head) and young == (head in ("boy", "girl")):
                    return n
        if np.det == "the" and head in ("man", "woman") and [w for w, _ in np.words] == ["old", head]:  # his grandfather's; the old man
            for n in reversed(self.last):
                if self.nouns.get(n, ("",))[0] == {"man": "grandfather", "woman": "grandmother"}[head] and n not in self.taken:
                    return n
        kind = "man" if head in ("man", "boy", "father", "son", "brother", "king", "husband", "god", "grandfather", "grandson", "uncle", "nephew") or self.words.is_a(self.english.word(head), "he") else \
            "woman" if head in ("woman", "girl", "mother", "daughter", "sister", "queen", "wife", "grandmother", "granddaughter", "aunt", "niece") or self.words.is_a(self.english.word(head), "she") else \
            "thing" if not self.english.is_folk(head) else "someone" if self.words.topic.get(self.english.known.get(head)) == "People" else ""
        if head in ("government", "country", "city", "village", "army", "family", "crowd", "crew", "court", "company", "party"):
            kind = ""  # it, or they
        n = self.new(kind)
        self.people.pop((head, owner), None)
        self.people[head, owner] = n
        return n

    def senses(self, tree):
        """Picks the meaning that fits what a word does: a ring on a finger, but a bell that rings."""
        if isinstance(tree, (list, tuple)):
            for one in tree:
                self.senses(one)
            return
        if not isinstance(tree, Node):
            return
        if isinstance(tree, Join) and tree.kind == "since":  # since the war ended, or since he is ill
            tree.kind = "after" if isinstance(tree.main, Clause) and (tree.main.tense == "before" or tree.main.tense == "past" and tree.main.agree) else "because"
        if isinstance(tree, Np) and tree.called:  # my brother Tom: from then on Tom is that brother
            tree.title = tree.called
            if tree.called in self.people:
                tree.ref = self.people[tree.called]
            else:
                self.people[tree.called] = self.number(tree)
            tree.called = None
        if isinstance(tree, Np) and tree.words and tree.rels:  # a dog called Max: from then on Max is that dog
            for rel in tree.rels:
                if isinstance(rel, Clause) and rel.verb in ("call", "name", "name-it") and rel.passive and rel.obj is not None and rel.obj.name and not rel.obj.words:
                    tree.rels = [one for one in tree.rels if one is not rel] or None
                    self.people.setdefault(rel.obj.name, self.number(tree))
                    tree.title = rel.obj.name
                    break
        if isinstance(tree, Np) and tree.pron == "those" and tree.of and tree.owner is not None and tree.owner.pron == "they":  # one of them, and the other one
            self.several = next((self.nouns[n] for n in sorted(reversed(self.last), key=lambda n: -self.weight.get(n, 0)) if n in self.plural and n in self.nouns), self.several)
            self.noun = self.several or self.noun
        if isinstance(tree, Np) and tree.pron == "those" and tree.of and tree.number not in (None, 0) and tree.owner is not None and tree.owner.words and tree.owner.det == "the" and tree.owner.many and not tree.words:  # one of the men: a man
            group = tree.owner
            known = None if group.owner is not None else next((n for (name, _), n in reversed([(k, n) for k, n in self.people.items() if isinstance(k, tuple)]) if name == self.head(group) and n in self.plural), None)
            tree.words, tree.owner, tree.number = group.words, group.owner, tree.number
            tree.pron = tree.of = None
            tree.det, tree.many, tree.rels, tree.pps = "a" if tree.number == 1 else "", tree.number != 1, group.rels, group.pps
            tree.fresh, tree.among = True, known
        if isinstance(tree, Clause) and not tree.sensed:  # the car, or it: "a new one" is another of those
            for np in (tree.subj, tree.obj):
                if isinstance(np, Np) and not np.gap and np.det in ("the", None):
                    if np.pron == "it" and tree.verb != "be":
                        some = [n for n in self.last if self.kinds.get(n) == "thing" and n in self.nouns and n not in self.plural and self.is_ware(self.nouns[n][0])]
                        self.lately = self.nouns[max(some, key=lambda n: self.weight.get(n, 0))] if some else self.lately
                    elif np.words and not np.pron and not np.ones and not self.english.folk(np) and not self.english.is_time(np) and self.head(np) not in TOWNS | PLACES and self.words.topic.get(self.english.known.get(self.head(np))) in ("Things", "Everyday"):
                        self.lately = np.words[-1]
                elif isinstance(np, Np) and np.words and np.det == "a" and not np.ones:
                    self.lately = None
        if isinstance(tree, Clause) and not tree.sensed and tree.subj is not None and tree.subj.words:  # this printer is better than the old one
            for np in (tree.than, *(i[4] for i in tree.comp or [] if isinstance(i, tuple) and len(i) > 4)):
                if isinstance(np, Np) and np.ones and np.words and not np.many:
                    np.words, np.ones = [*np.words, tree.subj.words[-1]], None
        if isinstance(tree, Np) and tree.ones and tree.det == "a" and tree.words and not tree.sensed and self.lately and any(w in ("new", "another", "different", "better") for w, _ in tree.words):  # sold it and bought a new one
            tree.words = [*tree.words, self.lately]
            tree.ones = None
        if isinstance(tree, Np) and tree.ones and tree.words and not tree.sensed and self.noun:  # a new one
            tree.words = [*tree.words, self.several if tree.det == "the" and self.several else self.noun]  # two brothers: the older one
        if isinstance(tree, Np) and tree.words and not tree.sensed:
            head, time = len(tree.words) - 1, self.english.is_time(tree)
            signs = tree.owner and self.head(tree.owner) in ("word", "alphabet", "name", "sentence")
            tree.words = [(NOUNS.get(w, w) if k == head and not (w == "letter" and signs) else "previous" if w == "last" and time else QUALITIES.get(w, w) if k < head else w, d) for k, (w, d) in enumerate(tree.words)]
            if self.head(tree) == "form" and not tree.of:
                tree.words[-1] = ("document", "")
            if self.head(tree) == "date" and tree.det == "a":
                tree.words[-1] = ("date-meeting", "")
            name = self.head(tree)
            if name == "bank" and tree.owner and self.head(tree.owner) in ("river", "lake", "sea", "canal", "stream"):
                tree.words[-1] = ("shore", "")
            if name == "glass" and (tree.det == "a" or tree.of or tree.number not in (None, 1)):
                tree.words[-1] = ("drinking-glass", "")
            if name == "light" and tree.many:
                tree.words[-1] = ("lamp", "")
            tree.words = [("hard-solid" if w == "hard" and name in HARD else "pleasant" if w == "kind-hearted" and not self.english.folk(tree) else "good" if w == "great" and not self.english.folk(tree) else w,
                           "excess" if w == "great" and not self.english.folk(tree) else d) if k < head else (w, d) for k, (w, d) in enumerate(tree.words)]
            tree.sensed = True
            if self.head(tree) in MONEY and not tree.pred:
                self.cash = tree.words[-1]
            elif tree.det in ("a", "", None) and not time and (not tree.number or isinstance(tree.number, int)):
                self.noun = tree.words[-1] if not tree.pred else self.noun
                self.cash = None
                if tree.number not in (None, 1) and not tree.pred:
                    self.several = self.noun
        if isinstance(tree, Np) and tree.pron == "those" and tree.number == 1 and not tree.sensed and not tree.det and self.noun and not (tree.words or tree.of or tree.owner or tree.pps or tree.rels):  # he looked for a name, but he didn't find one
            tree.pron, tree.number, tree.det, tree.words, tree.sensed = None, None, "a", [self.lately if self.lately and self.noun[0] in TOWNS | PLACES else self.noun], True
        if isinstance(tree, (Clause, Np)):
            for way, np in tree.pps or []:
                if way in ("at", "by", "before", "after", "since", "until", "around") and np.pron == "those" and np.number == 1 and not np.of:  # at one: an hour
                    np.sensed = True
        if isinstance(tree, Clause) and not tree.sensed:
            tree.sensed = True
            if tree.than is not None and tree.obj is not None and tree.obj.more and tree.obj.number in ("few", "many"):  # less money than him: she has it less than he does
                tree.fewer, tree.obj.number = tree.obj.number == "few" or None, None
            for i in tree.comp or []:
                if isinstance(i, tuple) and i[0] == "who" and i[4] is not None:
                    i[4].pred = True  # he was a doctor: "the other one" isn't another doctor
            s, obj, head = tree.subj, tree.obj, self.head(tree.obj) if tree.obj is not None and tree.obj.words else ""
            thing = s is not None and bool(s.words) and not self.english.folk(s) or s is not None and s.pron == "it"
            if tree.comp:
                known = {**QUALITIES, **({"free": "empty" if s is not None and s.words and self.head(s) in ("seat", "room", "table", "chair", "place", "line", "bed") else "free-of-cost"} if thing else {}), **({"light": "light"} if s is not None and s.words and self.head(s) in ("room", "sky", "day", "house", "morning") else {}), **({"fine": "healthy"} if not thing else {})}
                tree.comp = [(i[0], known.get(i[1], i[1]), *i[2:]) if isinstance(i, tuple) and i[0] in ("is", "more", "less", "as") and not (len(i) > 4 and i[4] is True) else i for i in tree.comp]
            if tree.verb == "go" and s is not None and s.words and self.head(s) in ("light", "fire", "candle", "lamp", "electricity") and any(a[0] == "outside" for a in tree.advs or []):
                tree.verb, tree.advs = "end", [a for a in tree.advs if a[0] != "outside"]  # the lights went out
            if tree.verb in ("look", "sound", "taste", "smell") and obj is None and not tree.comp and any(way == "like" for way, _ in tree.pps or []) and not any(way == "at" for way, _ in tree.pps):  # he looks like a king: nobody is looking
                tree.verb, tree.comp = "be", []
            if tree.comp and thing:
                tree.comp = [(i[0], {"kind-hearted": "pleasant", "nice": "pleasant", "great": "good"}.get(i[1], i[1]), *i[2:]) if isinstance(i, tuple) and i[0] == "is" else i for i in tree.comp]
            if tree.verb in ("get", "be") and s is not None and len(tree.comp or []) == 1 and isinstance(tree.comp[0], tuple) and tree.comp[0][:2] == ("is", "marry") and not any(way in ("by", "to") for way, _ in tree.pps or []):
                if s.pron in ("we", "they") or s.items:
                    if tree.verb == "get":
                        tree.verb, tree.comp, tree.obj = "marry", None, Np(pron="each-other")
                elif tree.verb == "get":
                    tree.comp = [("is", "spouse", "", "base", False)]
            if thing and s.words and self.head(s) in ("watch", "wristwatch", "clock"):
                tree.advs = [({"fast": "early", "slow": "late"}.get(a[0], a[0]), *a[1:]) for a in tree.advs or []] or None
            if thing and s.words and self.head(s) in ("watch", "wristwatch", "clock"):
                tree.comp = [(i[0], {"fast": "early", "slow": "late"}.get(i[1], i[1]), *i[2:]) if isinstance(i, tuple) and i[0] == "is" else i for i in tree.comp or []] or None
            if tree.verb in ("know", "tell", "ask", "forget", "learn", "see", "say") and tree.times and (obj is None or self.english.folk(obj)):
                if (np := next((np for np in tree.times if np.det == "the" and self.head(np) == "time"), None)) is not None:  # do you know what time it is
                    tree.times = [one for one in tree.times if one is not np] or None
                    if obj is None:
                        tree.obj = obj = np
                    else:
                        tree.pps = [*(tree.pps or []), ("about", np)]
            if tree.verb == "be" and len(tree.comp or []) == 1 and isinstance(tree.comp[0], tuple) and tree.comp[0][0] == "is" and any(way == "by" for way, _ in tree.pps or []):
                if base := next((b for b, form in self.english.forms(tree.comp[0][1]) if form == "part"), None):
                    tree.verb, tree.comp, tree.passive = base, None, True  # broken by a ball
            if tree.verb in SENT and isinstance(tree.to, Np) and not tree.aim and isinstance(tree.obj, Np) and tree.to.rels and isinstance(tree.to.rels[-1], Clause) and tree.to.rels[-1].modal == "can" and tree.to.rels[-1].passive and tree.to.rels[-1].obj is None and self.english.folk(tree.to):  # sent two men to carry his goods
                tree.aim, tree.to.rels = tree.to.rels[-1].but(modal=None, passive=None, subj=None, obj=tree.obj), tree.to.rels[:-1]
                tree.obj, tree.to = tree.to, None
            if tree.verb in SENT and isinstance(tree.obj, Np) and not tree.aim and tree.obj.rels and isinstance(tree.obj.rels[-1], Clause) and tree.obj.rels[-1].modal == "can" and tree.obj.rels[-1].subj is not None and tree.obj.rels[-1].subj.gap and self.english.folk(tree.obj):  # hired two men to carry it
                tree.aim = tree.obj.rels[-1].but(modal=None, passive=None, subj=None)
                tree.obj.rels = tree.obj.rels[:-1]
            if tree.pps and tree.verb != "be" and len(like := [np for way, np in tree.pps if way == "as"]) == 2 and like[0].pron == "those" and like[0].number == "many":  # she loves him as much as gold
                tree.alike, tree.pps = like[1], [p for p in tree.pps if p[0] != "as"]
            lifeless = lambda np: np is not None and np.words and not self.english.folk(np) and not np.thinks
            if isinstance(tree.obj, Np) and not tree.obj.more and tree.verb != "be" and s is not None and (s.pron in ("i", "you", "he", "she", "we", "they") or self.english.folk(s)) and (lifeless(tree.than) or lifeless(tree.alike)):
                tree.better = True  # she loves him more than gold: gold loves nobody
            if tree.verb == "be" and tree.inner and tree.inner[0] == "to" and tree.tense in ("past", "before") and any(isinstance(i, tuple) and i[1] in FELT_BY for i in tree.comp or []):  # happy to see her
                tree.aim, tree.inner = tree.inner[1], None
            if tree.verb == "be" and tree.than is not None and len(tree.comp or []) == 1 and isinstance(tree.comp[0], tuple) and tree.comp[0][0] == "is" and tree.comp[0][2] in ("excess", "deficit"):  # better at chess than I am
                what = "skilled" if tree.comp[0][1] == "good" and any(way == "at" for way, _ in [*(tree.pps or []), *(tree.deeds or [])]) else tree.comp[0][1]
                tree.comp, tree.than = [("more" if tree.comp[0][2] == "excess" else "less", what, "", "", tree.than)], None
            if tree.comp and s is not None and self.english.folk(s) and (any(way == "at" for way, _ in tree.pps or []) or any(way == "at" for way, _ in tree.deeds or [])):
                tree.comp = [("is", "skilled", *i[2:]) if isinstance(i, tuple) and i[:2] == ("is", "good") else i for i in tree.comp]
                if any(isinstance(i, tuple) and i[:2] == ("is", "bad") for i in tree.comp):
                    tree.comp, tree.neg = [("is", "skilled", *i[2:]) if isinstance(i, tuple) and i[:2] == ("is", "bad") else i for i in tree.comp], not tree.neg
            if obj is not None and obj.pron == "those" and isinstance(obj.number, int) and obj.number > 1 and not (obj.words or obj.of or obj.owner or obj.pps or obj.rels or obj.det) and (self.cash or self.noun) and self.story is not None:  # it cost ten coins, but he had five
                obj.pron, obj.words, obj.sensed = None, [self.cash or self.noun], True
            if tree.verb in ("pay", "sleep-in") and any(a[0] == "well" for a in tree.advs or []):
                tree.advs, tree.degree = [a for a in tree.advs if a[0] != "well"], "excess"
            if tree.verb == "cost" and s is not None:  # it costs ten coins: its price is ten coins
                if obj is not None:
                    tree.verb, tree.subj, tree.obj, tree.comp = "be", Np(det="the", words=[("price", "")], owner=s, sensed=True), None, [("who", "", "", "", obj)]
                elif tree.degree:
                    tree.verb, tree.comp, tree.degree = "be", [("is", "expensive", tree.degree, "", False)], None
            if tree.verb == "be" and len(tree.comp or []) == 1 and isinstance(tree.comp[0], tuple) and tree.comp[0][0] == "who" and tree.comp[0][4].words == [("twice", "")] and (big := next((a for a in tree.advs or [] if a[1] == "as" and len(a) > 2), None)):  # twice as big: as big as two of them
                tree.comp, tree.twice = [("as", big[0], "", "", big[2])], True
                tree.advs = [a for a in tree.advs if a is not big] or None
            if tree.advs and any(a[0] == "twice" for a in tree.advs):
                tree.advs, tree.times = [a for a in tree.advs if a[0] != "twice"], [*(tree.times or []), Np(number=2, words=[("time", "")], many=True, sensed=True)]
            if tree.verb == "need" and isinstance(tree.also, Clause) and obj is None and tree.also.obj is None and not tree.inner:  # the windows need cleaning
                tree.inner, tree.also = ("to", tree.also.but(passive=True)), None
            if tree.verb == "learn" and tree.inner and tree.doing and isinstance(tree.inner[1], Clause) and tree.inner[1].pps:
                late = [q for q in tree.inner[1].pps if q[0] in ("for", "since") and self.english.is_time(q[1])]
                tree.inner[1].pps, tree.pps = [q for q in tree.inner[1].pps if q not in late], [*(tree.pps or []), *late]
            if tree.verb in ("steal", "borrow", "seize", "rob") and obj is not None and obj.owner and obj.owner.pron:
                obj.owner.notmine = True
            if tree.verb == "call" and obj is not None and len(tree.comp or []) == 1 and isinstance(tree.comp[0], tuple) and tree.comp[0][0] == "who" and tree.comp[0][4] is not None and self.english.is_time(tree.comp[0][4]):  # you called me last night: that's when, and not a name
                tree.verb, tree.times, tree.comp = "call-up", [tree.comp[0][4]], None
            if tree.verb == "call" and obj is not None and not tree.comp and tree.asks == "why":
                tree.verb = "call-up"
            if tree.verb in ("take", "use", "wait", "call", "ride", "enter") and obj is not None and obj.words and self.head(obj) == "lift":
                obj.words[-1] = ("elevator", "")
                if tree.verb == "take":
                    tree.verb = "use"
            if s is not None and s.words and self.head(s) == "lift" and tree.verb in ("be", "stop", "stick", "break", "work", "go", "arrive", "come", "open", "close"):
                s.words[-1] = ("elevator", "")
            if tree.verb == "take" and obj is not None and obj.words and self.head(obj) in ("stairs", "stair", "path", "road", "way", "shortcut", "motorway"):
                tree.verb = "use"
            if tree.verb == "call" and obj is not None and not tree.comp and not tree.inner and self.english.folk(obj) and (tree.modal or tree.times or tree.order or any(a[0] == "back" for a in tree.advs or [])):
                tree.verb = "call-up"
            ways = [way for way, _ in tree.pps or []]
            if tree.verb in ("see", "meet", "find", "notice", "watch", "draw") and obj is not None and obj.words and ways == ["with"] and (self.english.folk(obj) or tree.pps[0][1].pron == "something" or tree.pps[0][1].pps):  # he saw a dog with something in its mouth
                obj.pps, tree.pps = [*(obj.pps or []), *tree.pps], None
            if tree.verb in ("allow", "permit", "forbid") and tree.passive and tree.advs and s is not None and (deed := s.deed or tree.aim) and isinstance(deed, Clause):  # smoking is not allowed here
                deed.advs, tree.advs = [*(deed.advs or []), *tree.advs], []
            if tree.verb in ("give", "leave", "get", "receive", "offer") and head == "tip":
                obj.words[-1] = ("tip-money", "")
            if tree.verb == "be" and len(tree.comp or []) == 1 and tree.inner and tree.inner[0] == "to" and isinstance(tree.inner[1], Clause) and isinstance(i := tree.comp[0], tuple) and i[0] == "who" and i[4].words and not i[4].rels \
                    and (any(w in ("first", "last", "last-one", "second-one", "only", "single") or d == "most" for w, d in i[4].words)):  # the first woman to climb it: who climbed it
                i[4].rels, tree.inner = [tree.inner[1].but(subj=GAP, tense=tree.tense)], None
            if tree.comp:
                tree.comp = [("is", "anxious", i[2], "base", False) if isinstance(i, tuple) and i[:2] == ("is", "worry") else i for i in tree.comp]
            if tree.verb == "worry" and tree.passive and obj is not None:  # worried about him
                tree.verb, tree.passive, tree.obj, tree.comp, tree.pps = "be", None, None, [("is", "anxious", "", "base", False)], [*(tree.pps or []), ("about", obj)]
            if obj is None and tree.verb in TOWARDS and len(tree.pps or []) == 1 and tree.pps[0][1].gap and tree.pps[0][0] in TOWARDS[tree.verb].split() and tree.verb not in ("know", "hear", "ask"):  # what are you waiting for
                tree.obj, tree.pps = tree.pps[0][1], None
                obj = tree.obj
            if obj is not None and obj.words and self.english.folk(obj) and "with" in ways and not tree.passive:  # a man with a grey beard
                worn = [q for q in tree.pps or [] if q[0] == "with" and q[1].words and (self.related(self.head(q[1])) and self.head(q[1]) not in KIN or self.head(q[1]) in ("beard", "moustache", "hat", "hair", "scar", "smile", "glasses", "voice"))]
                if worn and tree.verb not in ("hit", "touch", "kick", "push", "hold", "beat"):
                    obj.pps, tree.pps = [*(obj.pps or []), *worn], [q for q in tree.pps if q not in worn] or None
            if tree.verb == "double" and obj is None:
                tree.verb = "double-up"
            if tree.verb == "get" and obj is None and not tree.comp and "to" in ways:
                tree.verb = "go"
            if obj is not None and obj.words and "in" in ways and any(q[0] == "in" and self.head(q[1]) in ("size", "colour", "color", "style") for q in tree.pps if q[1].words):  # this shirt in a larger size
                worn = [q for q in tree.pps or [] if q[0] == "in" and q[1].words and self.head(q[1]) in ("size", "colour", "color", "style")]
                obj.pps, tree.pps = [*(obj.pps or []), *worn], [q for q in tree.pps if q not in worn] or None
            if obj is not None and head == "pound" and isinstance(obj.number, int) and tree.verb not in ("weigh", "lose", "gain") and not obj.of:
                obj.words[-1] = ("money-unit", "")
            if tree.verb in ("get", "feel") and s is not None and self.english.folk(s) and tree.comp:  # my mother gets better
                tree.comp = [("is", "healthy", *i[2:]) if isinstance(i, tuple) and i[:3] == ("is", "good", "excess") else i for i in tree.comp]
            if tree.verb in ("close", "open") and obj is None and not tree.passive and not tree.inner and thing and s.words and not tree.comp:  # the bank closes at four
                tree.verb, tree.comp = "become", [("is", "closed" if tree.verb == "close" else "open", "", "base", False)]
            if tree.verb in ("promise", "refuse", "agree", "offer", "want", "try", "forget", "decide", "hate", "love") and tree.inner and isinstance(tree.inner[1], Clause) and tree.inner[1].verb == "do" and tree.inner[1].obj is not None and tree.inner[1].obj.pron == "it":
                tree.inner[1].obj = None
            if tree.verb in ("thank", "praise", "blame", "punish", "apologize", "criticize", "arrest", "reward") and "for" in ways:  # thanked her for the flowers
                tree.pps = [("because-of" if way == "for" and not self.english.is_time(np) and not (self.english.folk(np)) else way, np) for way, np in tree.pps]
            if tree.verb == "do" and obj is None and any(a[0] == "also" for a in tree.advs or []) and not tree.inner and not tree.asks:  # he did too
                tree.verb = "do-so"
            if isinstance(tree.obj, Np) and tree.obj.pron == "those" and tree.obj.more and not tree.obj.words and not tree.obj.pps and not tree.obj.of and not tree.than and tree.obj.number in ("many", "few") and tree.verb in LESS_OF:  # he works more: the working is more
                tree.degree, tree.obj = "excess" if tree.obj.number == "many" else "deficit", None
            if tree.comp and tree.pps and any(isinstance(i, tuple) and i[0] == "is" and i[1] in ("tired", "interested") for i in tree.comp):  # tired of the rain, interested in the past
                tired = any(isinstance(i, tuple) and i[1] == "tired" for i in tree.comp)
                tree.pps = [("because-of" if tired and way == "of" else "of" if not tired and way == "in" and not self.english.is_time(np) else way, np) for way, np in tree.pps]
            if tree.verb == "lift" and obj is not None and (self.english.folk(obj) or obj.pron in ("he", "she", "i", "you", "we", "they")) and (set(ways) & {"from", "at", "after"} or tree.times):  # pick me up from the station
                tree.verb = "fetch"
            if tree.verb == "have" and tree.tense == "past" and obj is not None and obj.words and obj.words[-1][0] in ("baby", "kitten", "puppy", "calf", "lamb", "foal", "twin", "cub", "chick") and (tree.times or tree.advs) and not tree.there:
                tree.verb = "give-birth"
            if tree.verb == "spend" and obj is not None and obj.words and self.english.is_time(obj) and (tree.pps or tree.advs):  # spent three days in the mountains: stayed there for so long
                tree.verb, tree.obj, tree.pps = "stay", None, [*(tree.pps or []), ("for", obj)]
                obj = None
            if tree.verb in ("miss", "miss-it") and obj is not None and obj.items and all(self.english.folk(one) for one in obj.items):  # we miss him and his cat
                tree.verb = "long-for"
            if tree.verb in ("paint", "draw") and not tree.comp and obj is not None and obj.words and obj.words[-1][0] in PAINTED:
                tree.verb = "dye"
            if tree.verb == "exist" and tree.there and s is not None and s.words and s.words[-1][0] == "room" and not s.many and not s.det and not s.one:  # enough room for everyone
                s.words = [*s.words[:-1], ("free-space", "")]
            if tree.asks == "how" and tree.verb == "be" and len(tree.comp or []) == 1 and isinstance(tree.comp[0], tuple) and tree.comp[0][0] == "who" and tree.comp[0][4] is not None and self.english.is_time(tree.comp[0][4]):  # how is the weather today
                word = tree.comp[0][4].words[-1][0]
                tree.comp, tree.asks, tree.advs = [("is", "good", "?", "", False)], "how-much", [*(tree.advs or []), (word, "")]
            place = obj is not None and obj.words and self.head(obj) in PLACES
            if tree.verb in ("run", "lead", "guide", "have", "buy", "own", "open", "open-it", "sell", "manage") and place and tree.pps and all(way in ("near", "in", "on", "at") for way, _ in tree.pps):  # a shop near the harbour
                obj.pps, tree.pps = [*(obj.pps or []), *tree.pps], None
            if tree.verb in ("make", "cook", "bake", "prepare") and obj is not None and obj.owner is not None and obj.owner.pron == "she" and s is not None and s.words and not tree.to and head in ("breakfast", "lunch", "dinner", "supper", "tea", "coffee", "soup", "cake", "sandwich", "meal"):  # his wife made her breakfast: for her
                tree.to, obj.owner, obj.det = Np(pron="she"), None, ""
            if tree.verb in ("run", "lead", "guide") and place:
                tree.verb = "manage"
            if tree.verb == "point" and obj is None and (np := next((np for way, np in tree.pps or [] if way in ("to", "at")), None)) is not None:
                tree.verb, tree.obj, tree.pps = "point-at", np, [q for q in tree.pps if q[1] is not np]
            ways = [way for way, _ in tree.pps or []]
            deed = tree.deeds[-1][1] if tree.deeds else None
            if isinstance(deed, Clause) and deed.obj is None and not deed.pps and deed.verb in ("move", "go", "travel", "return", "come", "walk", "fly", "drive", "run") and set(ways) & {"to", "into", "from"} and tree.verb not in ("go", "come"):
                deed.pps, tree.pps, ways = tree.pps, None, []  # thinking of moving to the countryside
            if isinstance(deed, Clause) and deed.verb == "live" and deed.obj is None:
                deed.verb = "dwell"
                if not deed.pps and set(ways) & {"in", "on", "at", "near", "by", "with"}:
                    deed.pps, tree.pps, ways = tree.pps, None, []
            if tree.verb == "live" and not tree.obj and (set(ways) - {"without", "for", "until", "since", "after", "before", "during", "like"} or tree.asks == "where" or any(a[0] in ("here", "there", "together", "alone", "far", "away", "near", "upstairs", "downstairs", "abroad", "nearby", "outside") for a in tree.advs or []) or tree.where):
                tree.verb = "dwell"
            elif tree.verb == "move" and obj is None and not tree.passive:
                tree.verb = "go" if set(ways) & {"to", "into", "from", "out-of"} else "move"
            elif tree.verb == "take" and head in ("street", "road", "path", "turn", "way", "exit", "bridge", "stairs", "elevator", "lift"):
                tree.verb = "enter"
            elif tree.verb == "grow" and obj is not None and not tree.comp:
                tree.verb = "cultivate"
            elif tree.verb == "fire" and obj is not None and self.english.folk(obj):
                tree.verb = "dismiss"
            elif tree.verb == "pass" and head in ("exam", "test", "examination"):
                tree.verb = "succeed"
            elif tree.verb == "pick" and head in ("flower", "fruit", "apple", "berry", "rose", "strawberry", "cherry", "grape", "mushroom"):
                tree.verb = "gather"
            elif tree.verb == "save" and head in ("money", "time"):
                tree.verb = "keep"
            elif tree.verb in ("order", "order-it") and obj is not None and not tree.inner and not self.english.folk(obj):
                tree.verb = "ask-for"
            elif tree.verb == "take" and obj is not None and not tree.to and (self.english.folk(obj) or obj.pron) and "from" not in ways and (any(a[0] in ("home", "outside", "inside", "away", "there") for a in tree.advs or []) or set(ways) & {"to", "into", "out-of"}):
                tree.verb = "carry"
            elif tree.verb in ("turn-on", "turn-off") and head == "light":
                obj.words = [*obj.words[:-1], ("lamp", "")]
            elif tree.verb == "work" and thing and self.head(s) == "light":
                s.words = [*s.words[:-1], ("lamp", "")]
            elif tree.verb in ("pay", "buy", "pay-back"):
                for way, np in tree.pps or []:
                    if np.words and self.head(np) == "card":
                        np.words = [*np.words[:-1], ("credit-card", "")]
            if not any(a[0] == "back" for a in tree.advs or []):
                pass
            elif obj is not None or tree.passive:
                tree.advs = [("again", *a[1:]) if a[0] == "back" else a for a in tree.advs]
            else:
                tree.advs = [("return", *a[1:]) if a[0] == "back" else a for a in tree.advs]
            if tree.verb in ("like", "love", "enjoy", "like-it") and ("good", "most") in (tree.advs or []):
                tree.advs, tree.best = [a for a in tree.advs if a != ("good", "most")], True
            verb = tree.verb = DEEDS.get(tree.verb, tree.verb)
            if verb == "call" and not tree.comp and not tree.inner:
                tree.verb = "call-it" if obj is not None or tree.passive else "call-out"
            elif verb == "work" and thing and tree.neg and not tree.modal and not tree.asks and (self.head(s) in MACHINES | BROKEN if s.words else s.pron == "it" and any(self.nouns.get(n, ("",))[0] in MACHINES | BROKEN for n in self.last)):  # it doesn't work
                tree.verb, tree.neg, tree.comp, verb = "be", None, [("is", "broken", "", "base", False)], "be"
            elif verb == "work" and thing:
                tree.verb = "right"  # it does what it's for
            elif verb == "take" and head in RIDES and obj.det in ("the", "a") and not tree.to:
                tree.verb = "ride-in"
            elif verb == "catch" and head in RIDES:
                tree.verb = "ride-in"
            elif verb in ("miss", "miss-it") and head in RIDES | {"flight", "ferry", "tram"}:
                tree.verb = "miss-ride"
            elif verb in ("miss", "miss-it") and obj is not None and not obj.gap and (obj.pron in ("i", "you", "he", "she", "we", "they") or obj.name or obj.words and head not in CATCHABLE):
                tree.verb = "long-for"
            elif verb == "charge" and (head in CHARGED or tree.passive and s is not None and s.words and self.head(s) in CHARGED):
                tree.verb = "charge-up"
            elif verb in ("begin", "start", "begin-it") and obj is not None and (head in MACHINES or obj.pron == "it" and any(self.nouns.get(n, ("",))[0] in MACHINES for n in self.last)):
                tree.verb = "turn-on"
            elif verb == "ask-for" or verb == "deal" and obj is not None:
                pass
            elif verb in ("ignite", "hit") and head == "match":
                obj.words = [*obj.words[:-1], ("matchstick", "")]
            elif verb == "run" and obj is None and s is not None and not (ways) and (head_s := self.head(s) if s.words else next((self.nouns.get(n, ("",))[0] for n in reversed(self.last) if self.nouns.get(n, ("",))[0] in MACHINES), "") if s.pron == "it" else "") in MACHINES | {"engine", "motor"}:
                tree.verb = "work"  # the engine ran perfectly
            elif verb == "run" and obj is not None and not obj.gap and obj.words and self.english.known.get(head) in ("company", "shop", "store", "business", "country", "hotel", "school", "city", "farm", "factory", "restaurant"):
                tree.verb = "guide"
            if verb in ("have", "catch", "get") and head == "cold" and obj.det == "a":
                obj.words = [*obj.words[:-1], ("cold-illness", "")]
                tree.verb = "have" if verb == "have" else "get"
            for k, (way, np) in enumerate(tree.pps or []):
                if way == "off" and np.words and self.head(np) in RIDES and verb == "get":
                    tree.verb, tree.obj, tree.pps = "leave", np, [p for p in tree.pps if p[1] is not np]
                    break
                if way == "out-of" and np.words and not np.det and not np.owner and verb == "run" or way == "out-of" and np.words and self.head(np) in ("money", "time", "food", "water", "milk", "fuel", "gas", "bread", "sugar", "energy", "patience", "luck", "petrol", "wood") and verb == "run":
                    tree.verb, tree.obj, tree.pps = "lose", np, [p for p in tree.pps if p[1] is not np]
                    break
            if verb == "prefer":  # tea to coffee
                other = next((np for way, np in tree.pps or [] if way == "to"), None)
                tree.verb = "like"
                if other is not None:
                    tree.than, tree.pps, tree.better = other, [p for p in tree.pps if p[1] is not other], True
            if verb in ("like", "love", "want") and any(a[:2] == ("good", "excess") for a in tree.advs or []):  # which do you like better
                tree.degree, tree.advs = "excess", [a for a in tree.advs if a[:2] != ("good", "excess")]
            if verb not in ("be", "like", "love", "want", "sleep", "feel", "eat", "have", "taste", "smell", "look", "do") and tree.advs:
                tree.advs = [("skilled", *a[1:]) if a[0] == "good" else a for a in tree.advs]  # she sings better than I do
            if tree.fill is not None and tree.fill.words and tree.fill.number == "?" and self.english.is_time(tree.fill) and tree.obj is not None and tree.obj.gap and verb not in ("spend", "have", "waste", "need", "want", "take", "last"):  # how many hours do you sleep
                tree.times, tree.fill, tree.obj, tree.asks = [*(tree.times or []), tree.fill], None, None, None
            tree.advs = [("good" if verb in ("sleep", "feel", "eat") else "skilled", *a[1:]) if a[0] == "well" else a for a in tree.advs or []] or None
            if tree.passive and verb == "marry" and s is not None and (s.pron in ("we", "they") or s.items) and not any(way in ("by", "to") for way, _ in tree.pps or []):
                tree.passive, tree.obj = None, Np(pron="each-other")
            if tree.passive and verb == "marry" and not any(way == "by" for way, _ in tree.pps or []):
                tree.verb, tree.passive, tree.comp = "be", None, [("is", "spouse", "", "base", False)]
        for name, one in sorted(vars(tree).items(), key=lambda some: some[0] != "subj"):
            if isinstance(one, (Node, list, tuple)) and name != "words":
                self.senses(one)

    def spoken_to(self, english):
        """Tom, come here: you are Tom. Come here."""
        named = set()

        def turn(match):
            name, rest = (match[1], match[2]) if match[1] else (match[4], match[3])
            first = re.match(r"[A-Za-z]+", rest)[0]
            you = re.search(r"\b(?:you|your|I|me|my|we|us|our|let's)\b", rest, re.I) or self.english.is_verb(first.lower()) or first in ("Don't", "Do", "What", "Where", "Who", "How", "Why", "When", "Is", "Are", "Can")
            if not you or first.lower() in self.english.adjectives:
                return match[0]
            said = "" if name in named else f"You are {name}. "
            named.add(name)
            return said + rest[0].upper() + rest[1:] + (match[5] or "")
        return re.sub(r"(?<![^.!?] )(?:([A-Z][a-z]+), ((?!(?:and|or|but|who|which|where|a|an|the|my|his|her|their|our|with|like|in|on|at) )[a-zI][^.!?,]*(?:, [^.!?A-Z,]+)?(?=[.!?]))|([A-Z][^.!?,]*[a-z]), ([A-Z][a-z]+)([.!?]))", turn, english)

    def prepare(self, english):
        """A text as (what it shows, what is quoted in it, what to read), for each sentence."""
        self.start()
        self.source = " ".join(english.replace("’", "'").lower().split())
        if unit := re.search(r"\b(dollars|euros|pounds)\b", english):  # he offered it for thirty
            english = re.sub(r"\bfor (ten|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|\d+)(?=[.,!?])", rf"for \1 {unit[1]}", english[unit.end():]).join([english[:unit.end()], ""])
        there = r"((?:in|on|under|near|behind) (?:the|my|our|your|his|her|their) [a-z]+)"
        english = re.sub(rf"\bThere (is|are|was|were) ([a-z]+) ([a-z]+) {there},? and (one|two|three|four|five|six|some|a few|many) {there}(?=[.!])", r"There \1 \2 \3 \4. There \1 \5 \3 \6", english)
        mark = lambda m: f"{m[1]} named-{m[2].replace(' ', '-')}"
        english = re.sub(r"\b([a-z]+), (?:called|named) ((?:[A-Z][a-z]+ ?)+),", mark, english)  # the dog, called Star, barked
        english = re.sub(r"\b((?:[Aa]n?|[Oo]ne) (?:[a-z]+ ){0,2}[a-z]+) (?:called|named) ([A-Z][a-z]+(?: [A-Z][a-z]+)*)", mark, english)  # a man called Wolf lived here
        english = re.sub(rf"(?<![^.!?] )(Poor|Dear|Little|Old|Young|Lucky|Clever|Sweet) ({'|'.join(sorted(MEN | WOMEN))}) (?=[^.!?]*[.!])", lambda m: f"{m[2]} is {m[1].lower()}. {m[2]} ", english)  # poor Rose cried
        english = re.sub(r"\b(Mr|Mrs|Ms|Dr|Prof|St)\.(?= [A-Z])", r"\1", english)
        english = re.sub(r"(?<=[a-z,;] )(Mum|Mom|Mama|Dad|Papa|Grandma|Grandpa|Granny|Grandad)\b", lambda m: m[1].lower(), english)
        english = " ".join(english.replace("“", '"').replace("”", '"').split())
        english = "".join(c for c in unicodedata.normalize("NFKD", english) if not unicodedata.combining(c))  # café: cafe
        english = re.sub(r", (?:so|and|but) (?=(?:can|could|would|will|shall|do|does|did|is|are|was|were|have|has|what|where|why|how|who|when) (?:I|you|he|she|it|we|they|the|my|your)\b[^.!?]*\?)(\w)", lambda m: ". " + m[1].upper(), english)  # so could you buy some?
        english = re.sub(r"\b(You (?:can|may|could)\b[^.!?\"]*?), but ((?:please |don't |do not )?([a-z]+)\b)", lambda m: f"{m[1]}. {m[2].capitalize()}" if m[3] in ("give", "bring", "take", "put", "return") or m[2].startswith(("please", "don't", "do not")) else m[0], english)  # but give it back
        english = re.sub(r", or (?=(?:do|did|are|can|will) (?:I|you|he|she|it|we|they)\b[^.!?]*\?)(\w)", lambda m: "? " + m[1].upper(), english)
        english = re.sub(r", (?:so|and) please don't ", ". Don't ", english)  # it starts at nine, so please don't be late
        english = re.sub(r"(?<![^.!?] )\b(Yes|No), (?!no\b|yes\b)(\w)", lambda m: f"{m[1]}. {m[2].upper()}", english)
        if '"' not in english:
            english = self.spoken_to(english)
        words = re.findall(r"[a-z]+", re.sub(r'"[^"]*"', "", english).lower())
        verbs = [form for w in words for base, form in self.english.forms(w)[:1] if self.english.is_verb(base)]
        past = sum(w in ("was", "were", "had", "did") for w in words) + verbs.count("past")
        here = sum(w in ("is", "are", "am", "has", "does", "do", "will", "can", "must") for w in words) + verbs.count("s")
        self.story = past > here  # in a story, the past goes without saying
        return [(re.sub(r"\bnamed-([A-Z][A-Za-z-]*)", lambda m: f"called {m[1].replace('-', ' ')}", sentence if not quotes else quotes[1]), quotes, sentence) for sentence, quotes in sentences(english)]


def translate(text, exact=False, writer=None):
    """(English, rows of signs) for each sentence."""
    return (writer or say.Say()).text(text, exact)


def main(args):
    if args == ["test"]:
        return test()
    if args == ["learn"]:
        return learn()
    how = args.pop(0) if args and args[0] in ("exact", "draw") else ""
    if not args:
        print(__doc__.strip())
        return 2
    text = " ".join(args)
    if len(args) == 1 and text.endswith(".txt") and Path(text).exists():
        text = Path(text).read_text()
    writer = say.Say()
    lines = translate(text, how == "exact", writer)
    for shown, rows in lines:
        print(f"{shown}\n  {' / '.join(' '.join(row) for row in rows) or '(nothing)'}")
    for problem in writer.problems():
        print(problem)
    if how == "draw":
        picture(lines)
    return 0


def picture(lines):
    """Draws a translation: on the left the glyphs of each sentence, and on the right the English."""
    out, y = [], 48
    put, text = glyphs.pen(out)
    for shown, rows in lines:
        end = glyphs.draw_page(put, glyphs.set_out(rows), 48, y, 12) if rows else y
        text(560, y + 14, shown, 17, glyphs.INK)
        text(560, y + 34, " / ".join(" ".join(map(glyphs.written, row)) for row in rows), 12)
        y = max(end, y + 40) + 24
    glyphs.page("pictures/translation.svg", out, 1100, y)


def written(text, writer):
    return " / ".join(" ".join(row) for _, rows in writer.text(text) for row in rows)


def tests():
    return [line.partition(" = ")[::2] for line in SAID.read_text().splitlines() if line and not line.startswith("#")]


def learn():
    writer = say.Say()
    top = [line for line in SAID.read_text().splitlines() if line.startswith("#")]
    SAID.write_text("\n".join([*top, "", *(f"{text} = {written(text, writer)}" for text, _ in tests())]) + "\n")


def test():
    writer, wrong = say.Say(), 0
    for text, said in tests():
        if (now := written(text, writer)) != said:
            wrong += 1
            print(f"{text}\n  was {said}\n  now {now}")
    print(f"{len(tests())} sentences: {wrong or 'none'} wrong")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
