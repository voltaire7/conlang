#!/usr/bin/env python3
"""Translates simple English into Latis.

  translate.py "She heard the dog."   words, atoms and what they say
  translate.py text.txt               the same for a file
  translate.py draw text.txt          draw it (translation.svg)
  translate.py test                   try the sentences in translate-tests.txt
  translate.py arrange                give every word its lines again, from the lines of its ideas

It works by rules, so it never makes anything up: what it doesn't know, it leaves
out and says so. It also says where it could be wrong (doubt.py). First english.py reads a sentence, as a tree of who does what.
Then this turns the tree into Latis. The rules, and why they are like this, are
in grammar.md.
"""
import re
import sys
import unicodedata
from bisect import bisect_left
from collections import Counter
from heapq import heappop, heappush
from math import log
from multiprocessing import Pool
from pathlib import Path

import compute
import agreement
import contradictions
import english
import grids
from dictionary import Dictionary
from doubt import Doubt, rivals
from english import GAP, GIVE, TOWARDS, Clause, English, Group, Join, Node, Np
from grids import HERE, Problem

TESTS = HERE / "translate-tests.txt"

GETS = {"give", "send", "lend", "sell", "pay", "offer", "hand-over", "bring", "tell", "teach", "show", "bring-along", "ask"}
TAKE = {"take", "steal", "buy", "borrow", "receive", "get", "absorb", "earn", "seize"}
HOLDS = set("kilo gram litre weight-unit twelve drinking-glass mug carton can spoon packet tin cup glass bottle bowl group system herd crowd bag box drop pile slice basket bucket plate handful heap pair bunch jar barrel pot army list forest mountain sea flock row series".split())
ABOUT = set("picture story song book map photo portrait tale poem history image sign symbol painting film idea thought dream memory fear news".split())
KIN = set("child baby mother father parent son daughter sibling brother sister twin grandparent grandfather grandmother grandchild uncle aunt cousin nephew niece "
          "one-of ancestor descendant spouse husband wife bride groom friend lover enemy rival companion leader follower part piece half opposite".split())
MOTION = {"go", "come", "return", "travel", "walk", "run", "drive", "fly", "swim", "come-back", "ride", "sail", "hurry", "bring-along", "bring", "carry", "send"}
INTO = {"to": "successor ", "into": "successor ", "onto": "successor ", "toward": "successor ", "towards": "successor ", "from": "predecessor ", "off": "predecessor ",
        "out-of": "predecessor ", "after": "predecessor ", "since": "predecessor ", "before": "successor ", "until": "successor "}
BETWEEN_TWO = {"with": "connections", "about": "have", "to": "approach", "toward": "approach", "towards": "approach", "from": "depart", "for": "good", "outside": "outside", "above": "above", "over": "above",
               "in-front-of": "in-front-of", "under": "below", "below": "below", "behind": "behind", "into": "enter", "after": "after-that", "before": "before-that"}
YOUNG = set("son daughter grandson granddaughter prince princess nephew niece brother sister boy girl schoolboy schoolgirl".split())
FACT = set("know see hear learn understand notice discover realize recognize remember prove show find explain".split())
SAYING = set("say tell claim explain announce agree swear answer reply argue shout scream whisper write read admit teach complain declare warn suggest show prove cry call-out promise".split())
ASKED = set("think dream worry talk speak ask care forget sing laugh joke read write hear".split())
SENT = {"send", "hire", "pay"}
SPOKE = {"say", "ask", "cry", "answer", "reply", "shout", "whisper", "call", "think", "tell"}
COLOURS = set("red yellow green blue white black brown orange pink purple violet grey gray gold silver".split())
WEATHER = {"rain", "snow", "storm", "thunder", "hail"}


THINGS = set("type iron water milk mark nail stamp seal film queue score flood smoke handle heap pile knot load pin plug shelter slice spell stain strip whip whistle wreck".split())  # as verbs, these are always the word with -it
ATOMIC = {"people", "possible", "impossible", "true", "false", "certain", "necessary", "same"}  # said with atoms, and not always with a word


# In English "he" and "she" depend on who has a name like this. In Latis it doesn't, so these only say who is meant.
MEN = set("""Adam Alan Albert Andrew Anthony Arthur Ben Benjamin Bill Billy Bob Brian Carl Carlos Charles Charlie Chris Colin Daniel Dan Dave David Dennis Diego Edward Eric Ethan Felix Frank Fred Gary Geoff George Gerald Graham Greg Harry Henry Hugo Ian Isaac
    Ivan Jack Jacob Jake James Jason Jeff Jerry Jim Joe John Jonathan Joseph Josh Juan Karl Keith Ken Kevin Leo Leon Liam Louis Lucas Luke Marco Mark Martin Matthew Matt Max Michael Mike Mohammed Nathan Neil Nick Noah Oliver Omar Oscar Owen Pablo Patrick Paul Pedro
    Pete Peter Philip Phil Ralph Richard Rick Rob Robert Roger Ryan Sean Simon Stephen Steve Steven Stuart Thomas Tim Toby Tom Tony Victor Walter William Socrates""".split())
WOMEN = set("""Abigail Alice Amanda Amelia Amy Ana Andrea Angela Ann Anna Anne Barbara Bella Beth Betty Brenda Carla Carol Caroline Catherine Charlotte Chloe Christine Claire Clara Daisy Diana Donna Dorothy Elena Elizabeth Ella Ellen Emily Emma Eva Eve Fatima Fiona
    Grace Hannah Heather Helen Ida Irene Isabel Jane Janet Jennifer Jenny Jessica Joan Judith Julia Julie Karen Kate Katie Laura Lena Lily Linda Lisa Liz Louise Lucy Lydia Maggie Margaret Maria Marie Martha Mary Maya Megan Mia Molly Nancy Naomi Nina Nora Olivia Patricia Paula Rachel
    Rebecca Rita Rosa Rose Ruth Sandra Sara Sarah Sofia Sophia Sophie Stella Susan Susie Tina Vera Victoria Wendy Zoe""".split())


class NoRoom(Exception):
    """More people in one sentence than there are pointers."""


# Words with two meanings: which one it is depends on what the word does in the sentence.
NOUNS = {"flat": "apartment", "sink": "basin", "chemist": "pharmacy", "ring": "ring-jewel", "watch": "wristwatch", "match": "contest", "cook": "cook-person", "guard": "guard-person", "park": "park-place", "letter": "mail-letter", "store": "shop", "present": "gift",
         "play": "drama", "dress": "dress-clothes", "fly": "fly-insect", "stick": "stick-wood", "sink": "basin", "tie": "tie-clothes", "flat": "apartment", "fine": "fine-payment", "shower": "shower-bath"}
QUALITIES = {"kind": "kind-hearted", "mean": "cruel", "second": "second-one", "light": "lightweight", "patient": "patience", "close": "near", "fine": "good", "last": "last-one", "well": "healthy"}
DEEDS = {"sign": "sign-it", "bark": "bark-it", "rest": "rest-it", "wave": "wave-it", "train": "train-it", "land": "land-it", "set": "set-it", "book": "reserve", "tear": "tear-up", "charge-it": "charge"}
HARD = set("bed rock ground floor stone bread wood seat chair surface wall ice metal nut shell".split())
ABOUT_ONE = {"allergic", "similar", "different", "spouse", "popular", "addicted"}  # words about two: similar to you
GOOD_TO = {"kind": "good", "kind-hearted": "good", "nice": "good", "pleasant": "good", "friendly": "good", "polite": "good", "generous": "good", "gentle": "good", "rude": "bad", "cruel": "bad", "unkind": "bad", "unfair": "bad", "unfriendly": "bad"}
LIFELESS = set("burn melt boil ring rust spoil leak explode dry tear tear-up shatter crack".split())
RIDES = set("bus train taxi plane airplane ferry tram subway metro cab ship".split())
PAINTED = set("kitchen wall room house door fence gate ceiling boat chair table nail window bedroom bathroom shed car bike bench floor roof cupboard".split())
PLACES = set("shop cafe restaurant house flat apartment farm hotel bakery factory bar school garage garden cottage company office".split())
LESS_OF = set("work sleep talk speak walk run laugh cry smile travel worry eat drink smoke exercise read write study practise practice play sing dance rest hurt help listen think complain argue swim cook".split())  # to work more: more of the work itself, and not of something else
FEELINGS = set("anxious proud afraid surprised jealous happy sad angry satisfied disappointed bored unhappy glad annoyed tired pleased delighted content".split())
OPENED = set("door window box letter mail-letter book bag jar bottle gift present wallet envelope drawer gate parcel package suitcase lid can purse chest cupboard shop cafe restaurant museum bakery".split())
HUMAN = set("search look-for repair paint celebrate divorce drive decide plan phone order travel open close sing dance argue discuss clean wash print pay say tell ask sell buy laugh thank invite decide talk speak write read marry work build make smile promise listen answer agree cook call-up call help teach learn lend borrow steal arrest".split())
MET = set("visit thank invite help call call-up meet tell ask hug kiss marry greet introduce teach phone warn promise forgive join persuade".split())
CATCHABLE = set("bus train tram plane flight boat ferry target goal shot ball meeting lesson class appointment chance opportunity turn call point mark deadline exit stop connection show film".split())  # to miss one is not to long for it
CHARGED = set("battery phone telephone laptop computer car camera toy torch".split())
WORKED = set("company bank government newspaper firm hospital school university business factory shop museum agency police army council".split())
MONEY = set("dollar euro pound cent coin money-unit penny".split())
CHANCE = set("Betty Bill Billy Eve Mark Pat Peter Rob Sue Will".split())  # these only look like a word: a Bill is no invoice
LANDS = set("China Turkey Bath Reading Nice Cork New North South East West Great United Saint San Los Mr Mrs Ms Miss Dr Prof St Sir Lord Lady King Queen Uncle Aunt".split())  # and these don't name anyone by an idea
TOWNS = set("town city village country market street station school shop supermarket park beach sea airport home work barn office".split())  # "it" is seldom one of these
BROKEN = set("clock watch phone telephone radio lamp television tv camera printer oven stove lift elevator heater heating fridge toaster fan button key torch battery machine toilet shower tap bell doorbell alarm".split())  # when these don't work, they are broken
MACHINES = set("motorcycle car engine machine bike bicycle boat bus truck van tractor computer lawnmower motor plane scooter lorry".split())
CAUSED = set("boil bounce melt shrink roll spin spread shake sink swing drown explode float freeze".split())  # to boil water: to make it boil
FELT_BY = set("glad happy sad sorry surprised pleased delighted disappointed proud".split())  # happy to see her: because of it
WEATHERY = set("sunny cloudy windy foggy rainy stormy snowy misty frosty".split())
CHILDREN = set("child boy girl kid pupil student son daughter brother sister baby grandchild schoolchild".split())
GROUPS = set("class family team crew police government company crowd audience army couple staff band".split())
LIVING = set("sleep eat drink run walk jump climb bark die death live alive breathe look see hear love want swim fly follow visit play escape bite cry wake smell sit lie shake shiver like enjoy hate chase hide".split())
FELT = set("hungry thirsty tired afraid frightened happy sad scared angry sleepy ill sick alive dead lonely friendly thin fat asleep young shy frighten".split())
PUT = set("have put-back find see notice put leave keep hide store hang lay discover lose drop".split())  # where it's done is where the other one is

AMOUNTS = ("many", "few", "some", "most")


class Translator:
    def __init__(self):
        self.draws = True  # and checks every glyph
        self.latis = Dictionary()
        self.english = English(self.latis)
        self.english.people = MEN | WOMEN
        self.doubt = Doubt(self.latis, self.english, (MEN | WOMEN, NOUNS, QUALITIES, DEEDS))
        self.start()

    def start(self):
        self.people, self.seats, self.unknown, self.loose = {}, {"x": None, "y": None}, [], []
        self.light, self.than, self.plural = [], False, set()
        self.source, self.mistakes = "", []  # verbs that don't go with who they're about
        self.doubts, self.prons, self.again = [], [], set()  # why each sentence could be wrong; who a pronoun could also be; what was named before
        self.hint = self.sought = self.everys = None
        self.count, self.kinds, self.last, self.story, self.told = 0, {}, [], False, {}
        self.order, self.used, self.titled, self.asking = {}, set(), set(), False
        self.unsaid, self.joined = None, False
        self.tight, self.each, self.speaker = False, False, None
        self.nobody, self.mine, self.met, self.greeted = set(), None, None, None
        self.refs, self.keep, self.gaps, self.pair, self.voice, self.holder, self.subject = {}, [], [], None, None, None, None
        self.english.names = set()
        self.deed, self.members, self.sums, self.ahead = None, {}, [], False
        self.asked, self.wares, self.couple = None, set(), None
        self.called, self.whole, self.given = None, {}, set()
        self.seen, self.count_said, self.parts = {}, 0, set()
        self.lately, self.selling, self.repairs = None, False, False
        self.born, self.weight, self.nouns, self.noun, self.lost, self.several, self.cash = {}, {}, {}, None, None, None, None
        self.open()

    def open(self):
        """A new sentence of Latis."""
        self.names, self.said, self.before, self.busy, self.around, self.deep = {}, [], [], set(), set(), 0
        self.spots, self.late = set(), []
        self.causes = []
        self.taken = set()

    def read(self, text):
        trees, skipped, strange = self.english.read(text)
        self.mistakes += [(text, *found) for found in agreement.find(trees, text) if found[0].lower() in self.source]
        self.senses(trees)
        return trees, skipped, strange

    # ---- Who is who ----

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
        return word in ("cat", "dog", "mouse", "horse") or self.latis.made.get(self.english.known.get(word), "").split(" ")[0] in ("animal", "bird", "mammal", "reptile", "insect", "cat", "dog")

    def is_ware(self, word):
        """Whether someone could sell it: a bicycle, and not the end of August."""
        return self.latis.topic.get(self.english.known.get(word)) in ("07-things", "13-everyday") and word not in MONEY | {"money"}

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
        return " ".join(p for p in some if p in self.english.known and p not in self.latis.takes)

    def call(self, p, n):
        """What x or y is called, the first time that someone with a name is there."""
        for name, who in self.people.items():
            if who == n and isinstance(name, str) and (title := name.split()[0]) in ("King", "Queen", "Uncle", "Aunt") and " " in name and name not in self.titled:
                self.titled.add(name)
                self.said.append(self.put(title.lower(), p))
            if p in ("x", "y") and who == n and isinstance(name, str) and name[0].isupper() and name not in self.titled and (idea := self.idea(name)) and not any(self.idea(other) == idea for other in self.titled if self.people.get(other) == n):
                self.titled.add(name)
                self.said.append(f"called({p}, {idea})")

    def naming(self, c):
        """Who a clause gives a name to, and which: my name is Hope, she is called Rose, I am Rose."""
        if c.subj is None or c.modal or self.asking or self.deep and not (self.voice and c.verb == "be"):
            return None
        told = c.comp[0] if c.comp and len(c.comp) == 1 and isinstance(c.comp[0], tuple) and c.comp[0][0] == "who" and isinstance(c.comp[0][4], Np) else None
        name = told[4].name if told else None
        if c.verb == "be" and name:
            if c.subj.words and self.head(c.subj) == "name" and c.subj.owner is not None:
                return c.subj.owner, name
            if c.neg:
                return None
            if name not in self.people and not self.known_as(name) and not c.subj.name and not c.subj.gap and c.subj.pron not in ("who", "what", "nobody", "something") and self.idea(name):
                return c.subj, name
        elif c.verb in ("call", "call-it", "name", "name-it") and not c.neg:
            if c.passive and c.obj is not None and c.obj.name and not c.comp:
                return c.subj, c.obj.name
            if name and c.obj is not None and not c.passive and not c.obj.gap:
                return c.obj, name
        return None

    def head(self, np):
        return np.words[-1][0] if np.words else "thing"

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
        made = self.latis.made.get(self.english.word(head), "")
        kind = "man" if head in ("man", "boy", "father", "son", "brother", "king", "husband", "god", "grandfather", "grandson", "uncle", "nephew") or re.search(r"\bmale\(|\bman$", made) else \
            "woman" if head in ("woman", "girl", "mother", "daughter", "sister", "queen", "wife", "grandmother", "granddaughter", "aunt", "niece") or re.search(r"female\(|\bwoman$", made) else \
            "thing" if not self.english.is_folk(head) else "someone" if self.latis.topic.get(self.english.known.get(head)) == "06-people" else ""
        if head in ("government", "country", "city", "village", "army", "family", "crowd", "crew", "court", "company", "party"):
            kind = ""  # it, or they
        n = self.new(kind)
        self.people.pop((head, owner), None)
        self.people[head, owner] = n
        return n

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

    def place(self, np, doer=None):
        """The pointer for someone in this sentence. They keep the one they had, so whoever does something need not be x.

        When both are taken, they become something around whoever does it."""
        if np.gap:
            if isinstance(self.gaps[-1], str):
                if self.seats.get(self.gaps[-1]) is not None:
                    self.taken.add(self.seats[self.gaps[-1]])  # his friend, who smiled at him: not at herself
                return self.gaps[-1]
            np = self.gaps[-1]
        n = self.number(np)
        self.taken.add(n)
        if not (np.words and self.english.is_time(np)):  # spring came: that's never "it"
            self.last = [m for m in self.last if m != n] + [n]
        for p, who in self.seats.items():
            if who == n and (p in self.names or not self.deep or p in self.busy or True):
                self.busy.add(p)
                return p
        free = [p for p in "xy" if p not in self.busy]
        if not free:
            if doer is None and self.tight and "x" in self.busy and "exterior x" not in self.around:
                doer = "x"  # because his beak was short: the beak is something around him
            if doer is None:
                raise NoRoom
            if doer == "x" and np.pron == "i" and self.seats["x"] is not None and self.seats["x"] == self.people.get("we") and "exterior y" not in self.around:
                doer = "y"  # I am a part of us, and not around us
            at = f"exterior {doer}"
            if at in self.around:
                self.leave_out(np)
                return None
            self.around.add(at)
            if n not in self.order and n in self.nouns and np.pron and n not in self.members and (self.born.get(n, 0) < self.count_said or n in self.given):  # it was only named around the others so far
                self.said.append(self.much(self.put(self.nouns[n][0], at), self.nouns[n][1]))
            if np.name or np.pron in ("i", "you", "he", "she", "it", "we", "they") or self.told.get(n):
                self.said.append(f"equal({at}, {self.shown(n)})")
            return at
        if np.pron in ("he", "she", "it", "they") and n not in self.order and n in self.nouns and n not in self.members:  # it was only named around the others so far
            fresh = self.nouns[n]
        else:
            fresh = None
        # the one that was spoken of longest ago makes room
        p = min(free, key=lambda p: (self.seats[p] is not None, self.last.index(self.seats[p]) if self.seats[p] in self.last else -1))
        self.seat(p, n)
        if fresh:
            self.said.append(self.much(self.put(fresh[0], p), fresh[1]))
        return p

    def seat(self, p, n):
        self.seats[p] = n
        self.busy.add(p)
        self.names.pop(p, None)
        me = next((word for word in ("i", "you") if self.people.get(word) == n), None)
        self.names[p] = self.put({"i": "I", "you": "you"}[me], p) if me and not self.voice else f"equal({p}, {self.shown(n)})"
        self.call(p, n)

    def shown(self, n):
        """The number in the text: below nothing, so that it can't be how many there are. -1 is the text itself."""
        return self.order.setdefault(n, -2 - len(self.order))

    def leave_out(self, np):
        self.loose.append(np if isinstance(np, str) else np.name or " ".join(w for w, _ in np.words or []) or np.pron or "something")

    # ---- Words ----

    def put(self, word, x="x", y=None):
        """A word about someone: hear(y, x). Only what differs from x and y is written."""
        self.used.add(word)
        name = self.latis.find(self.english.word(word) or word)
        shown = self.english.word(word) or word
        row = self.latis.words[name]
        has_x, has_y = "x" in row, "y" in row
        if has_y and y is None:
            y = f"exterior {x}" if re.search(r"[(]", x) else "_"  # nobody said who
        if has_x and has_y:
            return shown if (x, y) == ("x", "y") else f"{shown}({x}, {y})"
        if has_y:
            return shown if y == "y" else f"{shown}(x, {f'exterior {x}' if y == '_' else y})"
        return shown if x == "x" else f"{shown}({x})"

    def takes_other(self, word):
        return "y" in self.latis.words[self.latis.find(self.english.word(word) or word)]

    def much(self, text, degree):
        if degree == "most":  # the tallest: more so than all around it
            name, _, args = text.partition("(")
            return f"excess({text}) deficit({name}(exterior {args or 'x)'})"
        if degree == "almost":  # almost dead: hardly not dead
            return f"deficit(not({text}))"
        if degree == "?":  # how much
            return f"or(excess({text}), deficit({text}))"
        return f"{degree}({text})" if degree in ("excess", "deficit") else text

    def related(self, word, head=None):
        """Whether a word is about two: a friend of someone, a part of something."""
        word = self.english.known.get(word, word)
        if word == "half" and head not in (None, "half"):  # half of her salary is half the salary, and not half of her
            return False
        return word in KIN or word in ("middle", "centre", "brain", "thumb") or self.latis.made.get(word, "").startswith("part ") and not self.latis.made[word].startswith("part house")

    # ---- What they are ----

    def describe(self, np, at):
        """Everything that is said of someone, wherever they are."""
        if at is None:
            return []
        if np.gap:
            if isinstance(self.gaps[-1], str):
                return []
            np = self.gaps[-1]
        if np.items:
            some = [" ".join(self.describe_one(one, at) or [f"equal({at}, {self.shown(self.number(one))})"]) for one in np.items]
            if np.conj == "and":
                return some
            text = some[-1]
            for one in some[-2::-1]:
                text = f"or({one}, {text})"
            return [text]
        return self.describe_one(np, at)

    def describe_one(self, np, at):
        n = self.number(np)
        told = self.told.setdefault(n, set())
        if np.det in ("every", "no") or np.pron in ("everyone", "nobody", "everything", "nothing"):
            told = set()  # that's not anyone in particular
        if at not in ("x", "y"):
            told = set()
        out, whole = [], ("all", id(np))
        if whole in told:
            return []
        for word, degree in np.words or []:
            if word == "people" and np.number not in (None, *(n for n in AMOUNTS if n != "few")):
                word = "someone"
            if (word, degree) in told and (word in KIN or not np.owner) or word in told and not degree:
                self.used.add(word)  # that's known by now
                continue
            told |= {word, (word, degree)}
            if np.owner and self.related(word, self.head(np)):
                continue
            if degree == "past":  # the stolen money
                out.append(self.put(word, f"exterior {at}", at) if self.takes_other(word) else self.put(word, at))
            else:
                out.append(self.much(self.put(word, at), degree))
                if degree == "excess" and word in self.english.compared and np.det in ("a", "") and np.number is None:  # a bigger desk: bigger than the one before
                    out.append(self.much(self.put(word, f"predecessor {at}"), "deficit"))
        told.add(whole)
        if np.pron == "we" and "I" not in told:
            told.add("I")
            out.append(self.put("we", at))
        elif np.pron in ("i", "you") and at not in ("x", "y") and not self.voice:
            out.append(self.put({"i": "I", "you": "you"}[np.pron], at))
        if n in self.members:  # they: this one and that one are part of them
            out += [f"part({self.shown(m)}, {at})" for m in self.members.pop(n)]
        if np.pron in ("someone", "nobody", "everyone"):
            out.append(self.put("someone", at))
        if np.pron == "something":
            out.append(self.put("exist", at))
        if np.pron == "who" or np.asks and np.number != "?":
            out.append(self.put("unknown", at, at))
        if np.pron == "everything" and not np.rels:
            out.append(self.put("everything", at))
        if np.number == "?":
            out.append(f"unknown(interior {at}, interior {at})")
        elif np.number in AMOUNTS:
            out.append(self.much(self.put(self.amount(np), at), np.very))
        elif np.number not in (None, 1):
            out += self.counted(f"interior {at}", np)
        if np.pron == "those" and np.of and np.owner is not None and np.owner.pron in ("they", "we", "you"):  # one of them
            if np.owner.pron == "they" and self.subject is not None and self.subject not in self.plural:  # the company sent three of them: not of the company
                np.owner.notmine = True
            whole = self.owner(np.owner)
            kind = self.nouns.get(whole)
            out += [*([self.put(kind[0], at)] if kind and kind[0] != "people" else []), f"part({at}, {self.shown(whole)})"]
        if np.among is not None and at in ("x", "y"):
            out.append(f"part({at}, {self.shown(np.among)})")
        if np.only:  # only four
            out.append(self.put("few", at))
            if np.number == 1:
                out.append(f"equal(interior {at}, 1)")
        if np.rank:  # page ten: up to it, there are ten
            out += [f"equal(interior predecessor {at}, {np.rank})"]
        more = []
        if np.owner:
            more.append(([np.owner], lambda: self.owned(np, at)))
        for way, where in np.pps or []:
            more.append(([], lambda way=way, where=where: self.where(way, where, at, None)))
        for rel in np.rels or []:
            more.append((self.others(rel), lambda rel=rel: self.relative(rel, at)))
        for who, say in more:
            if at in ("x", "y") and not self.deep and not self.room(who, at):
                self.aside(at, out, say)
                out = []
            else:
                out += say()
        return out

    def at_new(self, at):
        return at in self.names

    def others(self, c):
        """Who else has a part in a clause."""
        if isinstance(c, Group):
            return [who for one in c.items for who in self.others(one)]
        if not isinstance(c, Clause):
            return []
        some = [c.subj, c.obj, c.to, c.fill] + [np for way, np in c.pps or [] if way == "by" and c.passive or np.pron and np.pron not in ("this", "something") or np.name] + [i[4] for i in c.comp or [] if isinstance(i, tuple) and i[0] in ("more", "less", "as")]
        return [who for who in some if who is not None and not who.gap and not who.own and not who.deed]

    def room(self, some, at):
        taken = self.taken
        if self.seats.get(at) is not None and not any(np.pron == "it" for np in some):  # his friend, who smiled at him: not at herself
            self.taken = {self.seats[at]}
        numbers = {self.number(np) for np in some if not np.gap}
        self.taken = taken
        seats = numbers - set(self.seats[p] for p in self.busy)
        return len(seats) <= 2 - len(self.busy)

    def aside(self, at, words, say):
        """What needs the other pointer goes into a sentence of its own, before this one."""
        other = "y" if at == "x" else "x"
        names, said, busy, around, seated = self.names, self.said, self.busy, self.around, self.seats[other]
        self.names, self.said, self.busy, self.around = {}, [], {at}, set()
        if at in names:
            self.names[at] = names.pop(at)
        more = say()
        self.before.append([*self.names.values(), *words, *self.said, *more])
        self.names, self.said, self.busy, self.around = names, said, busy, around
        if self.seats[other] != seated and seated is not None:
            self.seat(other, seated)
        self.seats[other] = seated

    def owned(self, np, at):
        """Her friend, the king's horse."""
        words = [w for w, _ in np.words or [] if self.related(w, self.head(np))]
        if np.of and not words and self.head(np) in ABOUT and not self.english.folk(np.owner):
            return self.describe(np.owner, f"exterior {at}")
        if np.of and not words and (np.owner.many or self.head(np) in HOLDS) and not np.owner.det and not np.owner.owner:
            return self.describe(np.owner, f"interior {at}")  # a cup of tea, a system of signs
        owner = self.gaps[-1] if np.owner.gap else self.whose(np.owner, at)
        if owner is None:
            return [self.put(w, at, "_") for w in words]
        out = [self.put(w, at, owner) for w in words]
        out += [] if np.owner.gap or owner == at else self.describe(np.owner, owner)
        if at.endswith(f"exterior {owner}") and not at.startswith("interior") and np.owner.pron:
            return out  # with her teeth, in his garden: it's around them already
        if not self.related(self.head(np)) and owner != at:
            out.append(self.put("have", owner, at))
        return out

    def whose(self, owner, at):
        """The pointer for whoever something belongs to."""
        self.owner(owner, self.seats.get(at))
        taken, self.taken = self.taken, {self.seats.get(at)}
        p = self.place(owner, at)
        self.taken = taken
        return p

    def relative(self, rel, at):
        out = []
        self.gaps.append(at)
        said, self.said, subject = self.said, [], self.subject
        self.subject = self.seats.get(at, subject)
        for one in self.spread(rel):
            out += self.claim(one, None, tail=True)
        out = self.said + out
        self.said, self.subject = said, subject
        self.gaps.pop()
        return out

    # ---- One at a time ----

    def spread(self, c):
        """She saw a dog and a cat: she saw a dog, she saw a cat."""
        if isinstance(c, Group):
            if c.conj == "and":
                return [one for item in c.items for one in self.spread(item)]
            return [c]
        if not isinstance(c, Clause):
            return [c]
        s = c.subj
        if s is not None and s.items and (s.conj == "and" and not (len(s.items) == 2 and self.together(c)) or s.neg or c.neg and s.conj == "or"):
            return [one for item in s.items for one in self.spread(c.but(subj=item, neg=bool(c.neg) != bool(s.neg)))]
        for part in ("obj", "to", "fill"):
            np = getattr(c, part)
            if np is not None and np.items and (np.conj == "and" or np.neg):
                return [one for item in np.items for one in self.spread(c.but(**{part: item}, **({"neg": True} if np.neg else {})))]
        for k, (way, np) in enumerate(c.pps or []):
            if np.items and np.conj == "and" and way != "between":
                return [one for item in np.items for one in self.spread(c.but(pps=[*c.pps[:k], (way, item), *c.pps[k + 1:]]))]
        if c.inner and c.inner[0] in ("that", "to", "does") and not c.passive:
            some = self.spread(c.inner[1])
            if len(some) > 1:
                return [c.but(inner=(c.inner[0], one)) for one in some]
        return [c]

    def together(self, c):
        """Whether two people can do it side by side, with a pointer for each."""
        return not (c.obj and c.obj.pron != "each-other" or c.to or c.fill or c.than or c.inner or c.aim or any(np.pron or np.name or np.owner for _, np in c.pps or [])
                    or any(i[0] in ("more", "less", "as") or i[0] == "who" and (i[4].owner or i[4].name or i[4].pron) for i in c.comp or [] if isinstance(i, tuple)))

    # ---- Claims ----

    def body(self, c, doer=None):
        """A claim inside another, as one text."""
        said, self.said = self.said, []
        subject, self.deep = self.subject, self.deep + 1
        if isinstance(c, Join):
            words = self.join(c)
        else:
            words = [w for one in self.spread(c) for w in self.claim(one, doer)]
        out = list(dict.fromkeys([*self.said, *words]))
        self.said, self.subject, self.deep = said, subject, self.deep - 1
        return " ".join(out) or "exist"

    def claim(self, c, doer=None, tail=False):
        """What a clause says, as words. Who the pointers are goes to self.names, what they are to self.said."""
        if isinstance(c, Join):
            return self.join(c)
        if isinstance(c, Group):
            texts = [" ".join(self.claim(one, doer, tail)) for one in c.items]
            if c.conj == "and":
                return texts
            text = texts[-1]
            for one in texts[-2::-1]:
                text = f"or({one}, {text})"
            return [text]
        for word in c.lost or []:
            self.leave_out(word)
        if c.fill is not None:
            self.gaps.append(c.fill)
        try:
            return self.one_claim(c, doer, tail)
        finally:
            if c.fill is not None:
                self.gaps.pop()

    def one_claim(self, c, doer, tail):
        if naming := self.naming(c):
            who, name = naming
            self.used |= {"name", "call", "call-it", "name-it"}
            if c.neg:  # my name is not Rose
                p, idea = self.place(who), self.idea(name)
                return [*self.describe(who, p), f"not(called({p}, {idea}))" if idea and p in ("x", "y") else f"not(equal({p}, {self.shown(self.number(Np(name=name)))}))"]
            a = None if c.verb == "be" or c.passive else self.place(c.subj)
            n = self.number(who)
            self.people[name] = n
            if self.deep:  # "I am Rose," said the girl
                p, idea = self.place(who), self.idea(name)
                self.titled.add(name)
                return [f"called({p}, {idea})" if idea and p in ("x", "y") else f"equal({p}, {self.shown(n)})"]
            if a:  # they called the boy Wolf
                b = self.place(who, "y")
                known = [*self.describe(c.subj, a), *self.describe(who, b)]
                self.call(b, n)
                return self.wrap([*known, self.put("name-it", a, b)], [], c, a, False, None, tail)
            p = self.place(who)
            self.call(p, n)
            return [f"equal({p}, {self.shown(n)})", *self.describe(who, p)]
        if c.verb == "do-so":  # but my father did not
            if self.deed is None:
                self.leave_out("did")
                return []
            c = self.deed.but(subj=c.subj, neg=c.neg, tense=c.tense or self.deed.tense, modal=c.modal, advs=[*(self.deed.advs or []), *(c.advs or [])])
            self.used.add("do-so")
            self.keep.append(c)
        elif c.verb not in (None, "be", "exist") and not self.deep and c.subj is not None and not c.subj.gap:
            self.deed = c
        self.than = c.than is not None or bool(c.rather)
        self.taken = {self.seats[doer]} if c.subj is None and doer in self.seats else set()
        s, negative, given, pair = c.subj, bool(c.neg), None, None
        self.hint = "latest" if s is not None and s.pron == "it" and c.verb == "be" and c.tense == "past" and self.story and not self.deep and c.comp and len(c.comp) == 1 and isinstance(c.comp[0], tuple) and c.comp[0][0] == "who" and c.comp[0][4].det == "the" and not c.comp[0][4].owner else "human" if s is not None and s.pron == "they" and (c.verb in HUMAN or any(a[0] in ("together", "happily") for a in c.advs or [])) or c.obj is not None and c.obj.pron == "they" and c.verb in MET else "lifeless" if s is not None and s.pron == "it" and c.verb in LIFELESS and (c.obj is None or c.passive) else "machine" if s is not None and s.pron == "it" and c.verb in ("begin", "start", "break-down", "stop", "crash") and c.obj is None else "alive" if (c.verb in LIVING or any(isinstance(i, tuple) and i[1] in FELT for i in c.comp or []) or any(self.is_animal(self.nouns.get(n, ("",))[0]) for n in self.last) and any(isinstance(i, tuple) and i[1] in FELT for i in c.comp or [])) and not c.passive else None
        if s is not None and s.pron == "they" and any(np is not None and np.owner is not None and np.owner.pron == "they" and np.words and np.words[-1][0] in ("parent", "mother", "father", "teacher", "homework", "toy") for np in (c.obj, c.to, *(np for _, np in c.pps or []))):
            self.hint = "children"
        if s is not None and s.pron == "they" and any(isinstance(i, tuple) and i[0] == "who" and i[4] is not None and i[4].words and self.head(i[4]) in ("friend", "enemy", "neighbour", "couple", "twin") for i in c.comp or []):
            self.hint = "friends"
        if c.verb in WEATHER and (s is None or s.pron == "it") and c.so is not None:  # it rained so hard that we couldn't see
            c = Join(kind="because", main=c.so, sub=c.but(so=None), front=True)
            self.keep.append(c)
            return self.claim(c)
        if c.verb in WEATHER and (s is None or s.pron == "it"):
            around = [w for way, np in c.pps or [] if self.english.is_time(np) or np.words and way in ("during", "in", "on", "at") for w in self.where(way, np, "exterior x", None, c.verb)] + [w for adverb in c.advs or [] for w in self.how(adverb, "exterior x", c.verb)] + [w for np in c.times or [] for w in self.when(np, "exterior x")]
            return self.wrap([self.put(c.verb, "exterior x")], around, c, "x", negative, None, tail)
        if s is not None and s.deed:
            return self.judged(c, s.deed, negative, tail)
        if s is not None and s.pron == "it" and c.verb == "be" and any(isinstance(i, tuple) and i[1] in WEATHERY for i in c.comp or []):
            sx = "exterior x"  # when it's sunny: that's not the hat
        elif s is not None and s.pron == "it" and c.verb == "be" and c.comp and not (self.gaps and False) and not any(self.kinds.get(n) == "thing" or self.kinds.get(n) == "" for n in self.last if n):
            sx = "exterior x"  # it was dark
        elif s is not None and s.pron == "it" and c.verb == "be" and c.comp and all(isinstance(i, tuple) and i[0] == "who" and self.english.is_time(i[4]) for i in c.comp):
            sx = "exterior x" if "x" in self.busy or not self.deep else "x"  # it was her first day
        elif s is None:
            sx = doer or self.place(Np(pron="someone"))
        else:
            if s.pron == "they" and self.pair and self.together(c) and s.ref is None and id(s) not in self.refs:
                s = Np(items=[Np(ref=n) for n in self.pair], conj="and")
            if s.items and s.conj == "and":
                sx, pair = self.place(s.items[0]), self.place(s.items[1])
                self.pair = tuple(self.number(one) for one in s.items)
                self.couple = self.pair if len(s.items) == 2 and all(one.name or self.english.folk(one) for one in s.items) and not {self.people.get("i"), self.people.get("you")} & set(self.pair) else self.couple
            else:
                if s.pron == "they" and c.obj is not None and (c.obj.pron in ("he", "she") or c.obj.words and c.obj.det == "the" and self.english.folk(c.obj)) and id(s) not in self.refs:  # they visited her: she isn't one of them
                    self.taken.add(self.number(c.obj))
                if s.pron in ("he", "she") and c.verb in ("come", "arrive", "come-back", "hurry", "answer", "answer-it", "pick-up", "climb", "bring", "bring-along", *(("give", "refuse", "say", "tell", "agree", "smile", "nod", "laugh") if self.asked == self.count_said - 1 else ())) and not self.deep and self.hint is None:
                    self.hint = "comer"
                sx = self.place(s)
                if not tail and not (s.gap):
                    self.pair = None
                if not self.deep and sx in self.seats:
                    self.weight[self.seats[sx]] = self.weight.get(self.seats[sx], 0) + 0.7
            if not tail and sx in self.seats:
                self.subject = self.seats[sx]
                if s.owner and s.owner.pron in ("he", "she", "they", "it") and not self.deep:
                    self.mine = s.owner.pron, self.owner(s.owner, self.seats[sx])
        quantified = s is not None and not s.gap and not s.items and (s.det in ("every", "no") or s.pron in ("everyone", "nobody", "nothing") or s.pron == "everything" and s.rels)
        if quantified and sx in self.seats and s.det != "every" and s.pron not in ("everyone", "everything"):
            self.nobody.add(self.seats[sx])  # nobody knows where he is: he isn't nobody
        if s is not None and s.rels and c.obj is not None and c.obj.pron in ("it", "they", "he", "she") and id(c.obj) not in self.refs:  # whoever finds the ring may keep it
            for np in [np for rel in s.rels for np in self.others(rel) if np.words]:
                if c.obj.pron == "they" or self.english.folk(np) == (c.obj.pron != "it"):
                    self.refs[id(c.obj)] = self.number(np)
        if sx in self.seats and s is not None and not quantified:
            for np in (c.obj, c.to, *(np for _, np in c.pps or []), *(i[4] for i in c.comp or [] if isinstance(i, tuple) and len(i) > 4)):
                for rel in (np.rels or [] if isinstance(np, Np) else []):
                    who = rel.subj if isinstance(rel, Clause) else None
                    if isinstance(who, Np) and who.pron in ("he", "she", "they") and not who.gap and id(who) not in self.refs and who.pron != np.pron:
                        kind, wants = self.kinds.get(self.seats[sx]), {"he": "man", "she": "woman"}.get(who.pron)
                        if who.pron == s.pron or wants and kind == wants or who.pron == "they" and self.seats[sx] in self.plural:
                            self.refs[id(who)] = self.seats[sx]
        if quantified:
            negative = negative != (s.det == "no" or s.pron in ("nobody", "nothing"))
        if s is not None and s.none:
            negative = not negative
        self.each = quantified and not negative
        was = bool(c.neg)
        self.sought = id(c.obj) if c.verb in ("look-for", "search", "seek", "search-for") else None  # nobody has it yet
        self.hint = "lost" if c.verb in ("look-for", "search", "seek", "search-for", "find") else "machine" if c.verb in ("ride", "drive", "park", "repair", "turn-on", "refuel", "begin-it") else "open" if c.verb in ("open", "open-it", "close", "close-it", "lock", "unlock") else "alive" if c.verb in ("feed", "pet", "stroke", "adopt", "kill", "wake") or c.verb in ("give", "feed") and c.to is not None and c.to.pron == "it" else None
        if self.hint is None and c.verb in GIVE | {"carry", "take", "put", "eat", "drink", "hold", "throw", "wash", "give-back", "return", "hide", "drop", "wear", "lose"} and (c.obj is not None and c.obj.pron == "it"):
            self.hint = "handy"
        if self.hint is None and c.verb in ("visit", "invite", "thank", "marry", "tell", "ask", "teach", "greet") and c.obj is not None and c.obj.pron == "they":
            self.hint = "human"
        self.selling, self.repairs = c.verb in ("sell", "buy"), c.verb in ("repair", "fix")
        if self.repairs and self.hint is None:
            self.hint = "machine"
        ware = c.obj if self.selling or c.verb in ("own", "rent") else None
        c, sy, theme, by = self.sort(c, sx)
        self.hint = None
        self.wares.add(self.refs.get(id(ware)))
        if c.verb in ("call-it", "call-up", "phone", "send-for", "telephone") and sy in self.seats and not self.deep:
            self.called = self.seats[sy], self.count_said
        elif c.verb in ("ask", "ask-for", "beg") and sy in self.seats and not self.deep and c.obj is not None and c.obj.words and self.english.folk(c.obj) and not self.asking:  # she asked the neighbour for eggs; he gave her five
            self.called, self.asked = (self.seats[sy], self.count_said), self.count_said
        if isinstance(c.obj, Np) and c.obj.pron in ("he", "she") and id(c.obj) in self.refs and s is not None and s.words:
            self.greeted = c.obj.pron, self.refs[id(c.obj)]
        if bool(c.neg) != was:  # seen by nobody
            negative = not negative
        self.each = False
        if c.verb == "have" and c.obj is not None and sy and c.obj.words and self.related(self.head(c.obj)) and not c.obj.owner and not c.than and sx in self.seats:
            mine = c.obj.but(owner=Np(ref=self.seats[sx]))  # she has a brother: he is her brother
            self.keep.append(mine)
            self.refs[id(mine)] = self.number(c.obj)
            c = c.but(obj=mine, verb="own-kin")
        some = []
        # who does it
        if s is not None and s.items and s.conj == "and":
            some += self.describe_one(s.items[0], sx) + self.describe_one(s.items[1], pair)
            self.said += some
            if not any(i[0] == "who" and self.related(self.head(i[4])) for i in c.comp or [] if isinstance(i, tuple)) or c.verb == "be":
                self.said.append(self.put("connections", *sorted((sx, pair))))
        elif s is not None and quantified:
            held, self.said = self.said, []
            given = self.describe(s, sx) or [self.put("exist", sx)]
            given, self.said = self.said + given, held
        elif s is not None and not s.gap and not (c.there and (negative or c.asks == "whether")):
            self.said += self.describe(s, sx)
        inside = []
        if c.there and (negative or c.asks == "whether") and not quantified:
            inside += self.describe(s, sx)
        if s is not None and s.det == "no" and c.there:
            inside, given, quantified = given, None, False
        each = c.obj is not None and sy == f"exterior {sx}"
        if each:  # every dog sees a cat: each has one of its own
            inside += self.describe(c.obj, sy)
        # the other one
        self.taken = {self.seats.get(sx)}
        other = c.obj
        if other is not None and not each and not other.own and other.pron != "each-other" and sy:
            if other.pron in ("nobody", "nothing") or other.det == "no" or other.none:
                negative = not negative
            elif other.det == "every" or other.pron == "everyone" or other.pron == "everything" and other.rels:
                if negative and c.neg and not quantified:  # not everyone, and not no one
                    negative, c = False, c.but(notall=True, neg=None)
                given = [*(given or []), *self.describe(other, sy)]
                quantified = True
                other = None
            if other is not None and other.pron == "nothing":
                inside += [self.much(self.put(w, sy), d) for w, d in other.words or []] or [self.put("exist", sy)]
                for rel in other.rels or []:  # nothing to eat
                    inside += self.relative(rel, sy)
            elif other is not None and other.pron == "something" and c.neg and not quantified:  # couldn't eat anything
                inside += self.describe(other, sy)
            elif other is not None and negative and other.det in ("a", "no", "") and not other.name and not other.pron and (not other.owner or c.verb == "own-kin"):
                self.nobody.add(self.number(other))  # there's none, so "it" is something else
                inside += self.describe(other, sy)
            elif other is not None and (not self.deep or True):
                self.said += self.describe(other, sy)
        if sy in self.seats and any(np.pron in ("it", "they") for _, np in c.pps or []):  # a stamp on it: not on the stamp
            self.taken.add(self.seats[sy])
        if c.verb == "lose" and c.obj is not None and c.obj.words and not c.neg:
            self.lost = self.number(c.obj)
        core, around = self.core(c, sx, sy, pair, theme, by)
        if c.neg and any(w.startswith("reject(") for w in core):
            negative = not negative
        out = self.wrap([*inside, *core], around, c, sx, negative, given if quantified else None, tail, sy)
        if c.so is not None and out:  # so fast that nobody could catch him
            out = [f"because({' '.join(out)}, {self.body(c.so)})"]
        if c.rather:  # he listens more than he speaks
            way, deed = c.rather
            much, little = ("deficit", "excess") if way == "less" else ("excess", "deficit")
            out = [f"{much}({' '.join(out)})", f"{little}({self.body(deed)})"]
        return out

    def sort(self, c, sx):
        """Who gets the other pointer: whoever it is done to, or who gets it or loses it."""
        obj, to, theme, by, pps = c.obj, c.to, None, None, list(c.pps or [])
        if c.passive:
            for k, (way, np) in enumerate(pps):
                if way == "by" and not self.english.is_time(np):
                    if np.pron in ("nobody", "nothing") or np.det == "no":
                        c = c.but(neg=not c.neg)
                        np = np.but(pron={"nobody": "someone", "nothing": "something"}.get(np.pron), det="a" if np.det == "no" else np.det)
                        self.keep.append(np)
                    by = self.place(np, sx)
                    self.said += self.describe(np, by)
                    pps.pop(k)
                    break
            if c.verb in GIVE:
                theme, obj = obj, None
            return c.but(obj=None, pps=pps), by, theme, by
        if obj is not None and c.verb in GIVE | TAKE and not c.inner:
            ways = ("to",) if c.verb in GIVE else ("from",)
            for k, (way, np) in enumerate(pps):
                if to is None and way in ways:
                    to = np
                    pps.pop(k)
                    break
            if to is None and obj.pron in ("it", "this") and c.verb in ("sell", "send", "bring", "throw", "lend", "hand-over", "offer", "give"):
                theme, obj = obj, None
            elif to is None and c.verb in GIVE and (self.english.folk(obj) or obj.gap) and c.verb not in ("sell", "send", "show", "bring", "throw"):
                pass
            elif to is not None or not (c.verb in GIVE - GETS or obj.pron or obj.name or obj.gap or obj.items or obj.rels and c.verb in TAKE or self.english.folk(obj) and c.verb not in ("sell",)):
                theme, obj = obj, to
        if obj is None:
            return c.but(obj=None, pps=pps), None, theme, None
        if obj.pron == "each-other":
            return c.but(obj=obj, pps=pps), None, theme, None
        if obj.own:
            return c.but(obj=obj, pps=pps), sx, theme, None
        if theme is None and self.seats.get(sx) is not None and obj.gap and not isinstance(self.gaps[-1], str):
            obj = self.gaps[-1]
        if self.each and not (obj.name or obj.pron or obj.items or obj.gap) and (obj.det in ("a", "") and not obj.owner or obj.owner and obj.owner.pron in ("he", "she", "it", "they")):
            return c.but(obj=obj, pps=pps), f"exterior {sx}", theme, None
        return c.but(obj=obj, pps=pps), self.place(obj, sx), theme, None

    # ---- Words with two meanings ----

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
                    elif np.words and not np.pron and not np.ones and not self.english.folk(np) and not self.english.is_time(np) and self.head(np) not in TOWNS | PLACES and self.latis.topic.get(self.english.known.get(self.head(np))) in ("07-things", "13-everyday"):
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

    def verb(self, name, other):
        """Change-it for "change something", change for "it changes"."""
        if name.endswith("-it") and self.english.word(name) is not None:
            return name
        if (other or name in THINGS) and f"{name}-it" in self.english.known or self.english.word(name) is None or self.english.is_adjective(name) and f"{name}-it" in self.english.known:
            return f"{name}-it"
        return name

    def core(self, c, sx, sy, pair, theme, by):
        """The verb, and all that is around it."""
        verb, out, around = c.verb, [], []
        self.thing = sy if c.obj is not None and not c.obj.pron and not self.english.folk(c.obj) else None
        obj = c.obj
        about = [p for p in c.pps or [] if p[0] in ("of", "about") or p[0] in ("to", "from", "with") and any(isinstance(i, tuple) and i[1] in ABOUT_ONE for i in c.comp or [])]
        if verb is None:
            pass
        elif verb == "be" and about and len(c.comp or []) == 1 and isinstance(c.comp[0], tuple) and c.comp[0][0] == "is":  # afraid of death
            p = self.place(about[0][1], sx)
            if p:
                before = len(self.said)
                self.said += self.describe(about[0][1], p) if not c.neg or about[0][1].det == "the" else []
                inside = self.describe(about[0][1], p) if len(self.said) == before else []
                word, degree = c.comp[0][1:3]
                out = [self.much(self.put(word, sx, p), degree), *([] if self.takes_other(word) else [self.put("have", sx, p)]), *inside]
            c = c.but(pps=[q for q in c.pps if q is not about[0]])
        elif verb == "be" and len(c.comp or []) == 1 and isinstance(c.comp[0], tuple) and c.comp[0][0] == "is" and any(way in ("of", "at", "to", "in", "with", "on") for way, _ in c.deeds or []):  # afraid of flying
            deed = next(deed for way, deed in c.deeds if way in ("of", "at", "to", "in", "with", "on"))
            out = [*self.is_what(c.but(deeds=None), sx, pair), f"have({sx}, potential({self.body(deed, sx)}))"]
            c = c.but(deeds=[d for d in c.deeds if d[1] is not deed])
        elif verb == "be":
            out = self.is_what(c, sx, pair)
        elif verb == "own-kin":
            self.used.add("have")
        elif verb == "exist" and c.there:
            out = [self.put("exist", sx)]
        elif c.passive and verb == "make" and not by and any(way in ("of", "from", "out-of") for way, _ in c.pps or []):
            way, np = next((way, np) for way, np in c.pps if way in ("of", "from", "out-of"))
            out = self.describe(np, f"interior {sx}")
            c = c.but(pps=[p for p in c.pps if p[1] is not np])
        elif c.passive and c.inner:
            out = [f"have({sx}, {self.body(c.inner[1])})"]
        elif c.passive:
            out = [self.put(self.verb(verb, True), by or f"exterior {sx}", sx)]
            if theme is not None:
                out += self.describe(theme, f"interior {sx}")
        elif c.inner:
            out = self.holding(c, sx, sy)
        elif verb == "make" and sy and (more := [a for a in c.advs or [] if a[0] not in ("again", "also") and self.english.is_adjective(a[0]) and (len(a) > 2 or a[1] == "most")] or [i[1:3] for i in c.comp or [] if isinstance(i, tuple) and i[0] == "is" and i[2] == "most"]):  # tea makes me happier than coffee does
            self.used.add("make")
            (word, degree, *who), around = more[0], [w for w in around if word not in w]
            c = c.but(advs=[a for a in c.advs or [] if a not in more])
            other = self.place(who[0], sx) if who else f"exterior {sx}"
            if who and other:
                self.said += self.describe(who[0], other)
            much, little = ("deficit", "excess") if degree == "less" else ("excess", "deficit")
            out = [f"make({sx}, {much}({self.put(word, sy)}))", f"make({other}, {little}({self.put(word, sy)}))"] if other else [f"make({sx}, {much}({self.put(word, sy)}))"]
        elif c.comp and sy is None:
            out = self.turns(c, verb, self.is_what(c, sx, pair), sx)
        elif c.comp:  # it made him happy, they called her a fool
            what = " ".join(self.is_what(c.but(obj=None), sy, None))
            out = [f"declare({sx}, {what})"] if verb in ("call", "name-it") else [f"have({sx}, {what})"] if verb in ("find", "think", "consider") else [self.put(verb, sx, sy), f"successor({what})"] if verb in ("elect", "appoint", "choose") else [f"make({sx}, {what} {self.put('stay', sy)})" if verb in ("leave", "keep") else f"make({sx}, {what})"]
        elif obj is not None and obj.pron == "each-other":
            other = pair or f"exterior {sx}"
            out = [self.put(self.verb(verb, True), sx, other), self.put(self.verb(verb, True), other, sx)]
        else:
            name = self.verb(verb, obj is not None)
            if verb in ("lie", "lay") and obj is None and any(way in ("on", "in", "under", "by", "near", "between", "against", "at") for way, _ in c.pps or []):
                name = "lie-down"
                self.used.add(verb)
            if verb == "come" and c.there:
                name = "come"
            if verb == "have" and obj is not None and obj.words and self.related(self.head(obj)) and sy:
                out = [self.put("have", sx, sy)]
            else:
                out = [self.put(name, sx, sy or pair)]
            if sy and sy != sx and not self.takes_other(name) and theme is None:
                if verb in CAUSED and not (obj is not None and self.english.folk(obj)):
                    out[-1] = f"make({sx}, {self.put(name, sy)})"  # she boiled the water
                else:
                    out.append(self.put("hear", sy, sx) if verb in ("shout", "yell", "scream", "bark") and obj is not None and (obj.pron or self.english.folk(obj)) else self.put("without" if verb == "forget" else "have", sx, sy))  # she knows him: he is in her mind
            if theme is not None:  # what is given is what will be in the other
                holder = sx if verb in TAKE else sy or f"exterior {sx}"
                out += self.held(theme, f"interior {holder}")
                self.thing = f"interior {holder}"
        if c.aim is not None and c.overly:  # he came too late to see it
            why = " ".join(w for a in c.advs or [] if a[1] == "excess" for w in self.how(a, sx, verb)) or "have"
            around.append(f"because({why}, not(potential({self.body(c.aim, sx)})))")
            c = c.but(advs=[a for a in c.advs or [] if a[1] != "excess"])
        elif c.aim is not None and verb == "be" and c.tense in ("past", "before") and any(isinstance(i, tuple) and i[1] in FELT_BY for i in c.comp or []):
            out = [f"because({self.body(c.aim, sx)}, {' '.join(out)})"]  # happy to see her
        elif c.aim is not None:
            doer = sy if verb in SENT and sy and c.obj is not None else sx  # she sent him to buy bread: he buys it
            around.append(f"goal({doer}, {self.body(c.aim, doer)})")
        self.ahead = c.tense not in ("past", "before") and not self.story
        for way, np in c.pps or []:
            if way == "with" and np.det == "no" and sy and obj is not None and self.english.folk(obj):  # she hired a man with no experience
                around += self.where("without", self.held_on(np.but(det="")), sy, sx, verb)
                continue
            if (way == "since" or way == "at" and np.words and self.head(np) == "beginning" and not np.of or way == "for" and self.english.is_time(np)) and c.neg:  # that it began then isn't denied
                self.late += self.where(way, np, sx, sy, verb)
                continue
            if way == "for" and any(isinstance(i, tuple) and i[0] == "is" and i[3] == "too" for i in c.comp or []) and (p := self.place(np, sx)):  # too big for her
                around += [*self.describe(np, p), f"not({self.put('good', sx, p)})"]
                continue
            if way in ("in", "of", "on", "at") and not np.pron and not self.english.is_time(np) and any(isinstance(i, tuple) and i[0] == "who" and i[4] is not None and any(d == "most" for _, d in i[4].words or []) for i in c.comp or []) and f"exterior {sx}" not in self.around:
                around += self.describe(np, f"exterior {sx}")  # the best cook of all around: our family
                continue
            if way in ("with", "of", "at", "about") and any(isinstance(i, tuple) and i[0] == "is" and i[1] in FEELINGS for i in c.comp or []):  # happy with our work, angry with me
                if self.english.folk(np):
                    around += self.where("because-of", np, sx, sy, verb)
                    continue
                at = self.spot(sx)
                around += [self.put("because", at, sx), *self.describe(np, at)]
                continue
            how = [i[1] for i in c.comp or [] if isinstance(i, tuple) and i[0] == "is"]
            if verb == "be" and way == "to" and how and how[0] in GOOD_TO and (np.pron or np.name or self.english.folk(np)) and (p := self.place(np, sx)):  # rude to me
                around += [*self.describe(np, p), self.put(GOOD_TO[how[0]], sx, p)]
                continue
            if verb == "be" and way == "for" and how and how[0] in ("famous", "fame", "grateful", "sorry", "thankful") and not self.english.folk(np):  # famous for its cheese
                at = self.spot(sx)
                around += [self.put("because", at, sx), *self.describe(np, at)]
                continue
            if verb == "be" and way == "for" and how and how[0] == "responsible" and (np.words or np.pron == "everything"):
                at = self.spot(sx)
                around += [self.put("care", sx, at), *self.describe(np, at)]
                continue
            if verb in ("be", "arrive", "come") and way == "for" and np.words and (how and how[0] == "late" or any(a[0] == "late" for a in c.advs or [])):  # late for school
                around += self.where("to", np, sx, sy, verb)
                continue
            there = sy in ("x", "y") and not (verb == "have" and way == "at") and verb in PUT and way in ("in", "on", "under", "at", "near", "behind", "above", "below", "inside", "between") and not c.passive and not self.english.is_time(np)
            around += self.where(way, np, sy if there or sy and way == "without" and verb == "leave" and self.kinds.get(self.seats.get(sx)) == "thing" else sx, None if there else sy, verb)
        for np in c.times or []:
            around += self.when(np, sx)
        for adverb in c.advs or []:
            if c.neg and adverb[0] in ("beginning", "eventually", "end", "finally"):  # at first he didn't like it: that isn't denied
                self.late += self.how(adverb, sx, verb)
                continue
            around += self.how(adverb, sy if sy and (adverb[0] in ("away", "outside", "inside") and verb in ("leave", "put", "keep") or adverb[0] == "away" and verb in SENT) or adverb[0] == "away" and sy and verb in {"take", "drive", "carry", "chase", "push", "pull", "put", "bring", "bring-along", "lead"} else sx, verb)
        for deed in (c.also, c.first):
            if deed is not None:
                around += [w for one in self.spread(deed) for w in self.claim(one, sx if not deed.passive else None) if not deed.passive] if isinstance(deed, Clause) and not deed.passive else \
                    self.claim(deed.but(subj=Np(ref=self.seats[sx])), sx) if isinstance(deed, Clause) and sx in self.seats else [self.body(deed, sx)]
        self.causes = []
        for way, deed in c.deeds or []:
            text = self.body(deed, sx)
            if way in ("by", "for", "from"):
                self.causes.append(text)
            else:
                if way in ("of", "about") and verb in ("think", "dream", "talk", "say", "worry", "complain"):
                    text = f"have({sx}, potential({text}))"
                around.append({"without": f"not({text})", "after": f"predecessor({text})", "before": f"successor({text})"}.get(way, text))
        if c.where is not None:
            around.append(self.put("place", self.place(c.where), sx))
        return out, around

    def held_in(self, np, sx, verb=None):
        """Where "in it" is: a box, and not a bird."""
        hint, self.hint = self.hint, "box" if np.pron == "it" else self.hint
        p = self.place(np, sx)
        self.hint = hint
        if verb in ("be", "exist") and (n := self.refs.get(id(np))) is not None:  # the wallet that all this is in matters more than what is in it
            self.weight[n] = self.weight.get(n, 0) + 0.3
        return p

    def held(self, np, at):
        """What is in someone's hands."""
        if np.gap and isinstance(self.gaps[-1], str):  # the key that I gave you
            return [f"equal({at}, {self.gaps[-1]})"]
        if np.gap:
            np = self.gaps[-1]
        if np.pron == "those" and (np.of or np.words or np.number is not None):  # sent three of them
            return self.describe(np, at)
        if np.pron == "it" and self.selling:
            self.hint = "ware"
            self.number(np)
            self.hint = None
        if np.pron or np.name or np.gap:
            return [f"equal({at}, {self.shown(self.number(np))})"] if np.pron not in ("something", "nothing", "everything", "who", "this") and not np.gap else [self.put("unknown", at, at)] if np.pron == "who" else [self.put("exist", at)]
        if np.owner and np.owner.pron and not np.of and self.owner(np.owner) == self.subject:  # his cow: that's clear from the giving
            np = np.but(owner=None, ref=self.number(np))
            self.keep.append(np)
        if np.words and not np.items and not self.english.folk(np) and not self.english.is_time(np) and np.det in ("a", "the", ""):
            self.given.add(self.number(np))  # from now on, that can be "it"
        return self.describe(np, at)

    def is_what(self, c, sx, pair):
        """Old, a dog, near the sea, older than him."""
        out = []
        if c.verb == "be" and not c.comp and not c.inner and not c.pps and not c.advs and not c.times and not c.where:  # you are cold, I am not
            if c.asks or c.there:
                return [self.put("exist", sx)]
            if self.unsaid is None and not (c.pps or c.advs or c.times or c.where):  # I think, therefore I am
                return [self.put("exist", sx)]
            if self.unsaid is None:
                self.leave_out("is")
                return []
            c = c.but(comp=self.unsaid[0], conj=self.unsaid[1])
        elif c.comp and not any(not isinstance(i, tuple) for i in c.comp):
            self.unsaid = c.comp, c.conj
        for item in c.comp or []:
            if not isinstance(item, tuple):  # what is it
                np = self.gaps[-1]
                out += self.describe(np, sx) if not isinstance(np, str) else [self.put("same", *sorted((sx, np)))]
                continue
            kind, word, degree, _, np = (*item, None)[:5]
            if kind == "who" and np.det == "a" and np.words and not np.owner and not self.deep and not c.neg and self.seats.get(sx) and self.english.folk(np):  # one of them was a doctor; the doctor
                self.people.setdefault((self.head(np), None), self.seats[sx])
            if kind == "is" and np is True:
                out.append(self.much(self.put(self.verb(word, True), f"exterior {sx}", sx), degree))
            elif kind == "is" and word == "home":  # she is home
                out.append(self.put("home", f"exterior {sx}"))
            elif kind == "is":
                text = self.put(word, sx, pair if word in KIN or word in ("same", "different", "equal") else None)
                out.append(self.much(text, degree))
                if degree == "excess" and word in self.english.compared and not self.than and not (c.subj is not None and c.subj.asks):  # she is better today: better than before
                    out.append(self.much(self.put(word, f"predecessor {sx}"), "deficit"))
            elif kind in ("more", "less") and self.english.is_time(np) and not (c.subj is not None and self.english.is_time(c.subj)):  # cleaner than last summer
                much, little = ("deficit", "excess") if kind == "less" else ("excess", "deficit")
                out += [f"{much}({self.put(word, sx)})", f"predecessor({little}({self.put(word, sx)}) {' '.join(self.when(np, sx))})"]
            elif kind in ("more", "less", "as"):
                if len(item) > 5:  # a better swimmer than me
                    out += self.describe_one(item[5].but(ref=self.seats.get(sx)), sx)
                p = self.place(np, sx)
                self.said += self.describe(np, p)
                if p is None:
                    out.append(self.put(word, sx))
                elif kind == "as":  # one is as much so as the other
                    other = self.put(word, p)
                    out.append(f"equal({self.put(word, sx)}, {f'union({other}, {other})' if c.twice else other})")
                else:  # "this one is much of it, that one little": many languages compare like that
                    much, little = ("deficit", "excess") if kind == "less" else ("excess", "deficit")
                    if np.thinks:  # stronger than you think
                        out += [self.much(f"{much}({self.put(word, sx)})", degree), f"have({p}, potential({little}({self.put(word, sx)})))"]
                        continue
                    out += [self.much(f"{much}({self.put(word, sx)})", degree), f"{little}({self.put(word, p)})"]
            elif kind == "at":
                out += self.where(word, np, sx, None, "be")
            elif kind == "count" and c.subj is not None and c.subj.pron == "it" and isinstance(word, int) and word < 25:  # it's half past six
                out += self.where("at", Np(pron="those", number=word), sx, None, "be")
            elif kind == "count" and c.subj is not None and isinstance(word, int) and not c.subj.many and (c.subj.pron in ("i", "he", "she", "you") or c.subj.words and self.english.folk(c.subj)):  # she was twelve: years old
                out += [self.put("year", f"predecessor {sx}"), f"equal(interior predecessor {sx}, {word})"]
            elif kind == "count":
                out.append(f"equal(interior {sx}, {word})")
            elif kind == "how-old":  # how many years are before it
                out += [self.put("year", f"predecessor {sx}"), f"unknown(interior predecessor {sx}, interior predecessor {sx})"]
            elif kind in ("years-more", "years-less"):  # the years before it are two and those before that one
                p = self.place(np, sx)
                self.said += self.describe(np, p) if p else []
                a, b = (sx, p) if kind == "years-more" else (p, sx)
                out += [self.put("year", f"predecessor {sx}"), f"equal(interior predecessor {a}, union({word}, interior predecessor {b}))"]
            elif kind == "aged":
                out += [self.put(item[2] or "year", f"predecessor {sx}"), *self.counted(f"interior predecessor {sx}", word if isinstance(word, Np) else Np(number=word))]
            elif np.pron == "those" and not np.words and np.number is not None:  # we are many
                out.append(self.put(self.amount(np), sx) if np.number in AMOUNTS else " ".join(self.counted(f"interior {sx}", np)))
            elif np.name or np.pron and np.pron not in ("who", "something", "someone"):
                p = self.place(np, sx)
                self.said += self.describe(np, p) if p else []
                if p:
                    out.append(self.put("same", sx, p))
            elif np.pron == "who":
                out.append(self.put("unknown", sx, sx))
            elif not np.words and np.number in AMOUNTS:
                out.append(self.put(self.amount(np), sx))
            else:
                if pair and self.related(self.head(np)) and not np.owner:
                    out += [self.much(self.put(w, sx, pair if self.related(w) else None), d) for w, d in np.words]
                    continue
                if sx in self.seats:
                    self.refs[id(np)] = self.seats[sx]
                    if np.det == "the" or np.owner:  # this is the house: from now on, that's the house
                        self.people[self.head(np), None] = self.seats[sx]
                    if self.kinds.get(self.seats[sx]) in ("", None):
                        self.kinds[self.seats[sx]] = "thing" if not self.english.folk(np) else self.kinds.get(self.seats[sx]) or "someone"
                    self.told.setdefault(self.seats[sx], set()).difference_update({w for w, _ in (np.words or [])} | set((np.words or [])))
                if np.number == "many":  # stars are suns
                    np = np.but(number=None, ref=self.seats.get(sx))
                    self.keep.append(np)
                out += self.describe_one(np, sx)
        mixed = len(out) > 1 and c.comp and all(isinstance(i, tuple) and i[0] == "is" for i in c.comp) and (c.subj is not None and (c.subj.many or c.subj.number) or all(i[1] in COLOURS for i in c.comp)) \
            and grids.clash(self.latis, [[self.latis.together(w) for w in out]])  # the flowers are red and yellow: each of them is one or the other
        if (c.conj == "or" or mixed) and len(out) > 1:
            text = out[-1]
            for one in out[-2::-1]:
                text = f"or({one}, {text})"
            out = [text]
        if c.inner:
            way, deed = c.inner
            if way == "so":  # so cold that the river froze
                out = [f"because({' '.join(out)}, {self.body(deed)})"]
            elif way == "too" and self.kinds.get(self.seats.get(sx)) == "thing" and not any(isinstance(i, tuple) and i[1] in FELT for i in c.comp) and isinstance(deed, Clause) and deed.obj is None and self.takes_other(deed.verb):  # too hot to eat
                out = [f"because({' '.join(out)}, not(potential({self.put(deed.verb, f'exterior {sx}', sx)})))"]
            elif way == "too":  # too cold to swim
                out = [f"because({' '.join(out)}, not(potential({self.body(deed, sx)})))"]
            elif c.hole:  # easy to forget
                self.gaps.append(sx)
                out = [self.much(self.put(item[1], self.body(deed, f"exterior {sx}"), f"exterior {sx}"), item[2]) for item in c.comp]
                self.gaps.pop()
            elif not c.comp:  # my plan is to sleep
                out = [f"equal({sx}, {self.body(deed, sx)})"]
            elif way == "to":
                out.append(f"goal({sx}, {self.body(deed, sx)})")
            else:
                out.append(f"have({sx}, {self.body(deed)})")
        return out or ([] if any(way == "like" for way, _ in c.pps or []) else [self.put("exist", sx)])

    def turns(self, c, verb, what, sx):
        """She became a queen, he grew old, it seems good."""
        text = " ".join(what)
        if verb in ("become", "turn-into", "grow", "turn", "get", "go", "fall"):
            return [f"successor({text})"]
        if verb in ("seem", "look", "appear", "appearance", "emerge"):
            return [f"potential({text})"]
        if verb in ("stay", "remain", "keep"):
            return [f"stay({text})"]
        if verb == "feel":
            return [self.put({"good": "joy", "bad": "pain"}.get(c.comp[0][1], ""), sx)] if len(c.comp) == 1 and c.comp[0][1] in ("good", "bad") else [f"have({sx}, {text})"]
        if verb in ("smell", "taste", "sound") or verb in ("smell-it", "taste-it"):  # it smells good: someone smells it
            return [self.put({"sound": "hear"}.get(verb, verb.removesuffix("-it")), f"exterior {sx}", sx), text]
        return [self.put(self.verb(verb, True), sx), text]

    def judged(self, c, deed, negative, tail):
        """To sleep is good, it's possible that he left."""
        who = deed.subj if isinstance(deed, Clause) and deed.subj is not None else None
        if who is None and c.obj is not None and self.english.folk(c.obj) and not c.obj.items and isinstance(deed, Clause):
            who = c.obj  # reading makes you wise: it's you who reads
        sx = self.place(who or Np(pron="someone"))
        if who is None:
            self.last.pop()  # nobody in particular
        if who is not None:
            self.said += self.describe(who, sx)
        text = self.body(deed, sx)
        out = []
        if c.doing and c.verb not in (None, "be"):  # seeing is believing
            return self.wrap([f"if({text}, {self.body(c.but(subj=None, doing=None, tense=None), sx)})"], [], c.but(tense=None), sx, negative, None, tail)
        if c.verb == "be":
            for item in c.comp or []:
                if not isinstance(item, tuple) or item[0] not in ("is", "who", "more", "less"):
                    self.leave_out("is")
                    continue
                words = [(item[1], item[2])] if item[0] != "who" else item[4].words or []
                for word, degree in words:
                    known = {"possible": f"potential({text})", "impossible": f"not(potential({text}))", "true": text, "false": f"not({text})", "necessary": f"goal({sx}, {text})", "certain": text}
                    out.append(known.get(word) or self.much(self.put(word, text, sx), degree))
            if c.inner:
                out.append(f"if({text}, {self.body(c.inner[1], sx)})")
        else:
            c, sy, theme, by = self.sort(c, sx)
            if c.obj is not None and sy:
                self.said += self.describe(c.obj, sy)
            if c.comp and sy:
                out = [f"because({text}, {' '.join(self.is_what(c, sy, None))})"]
            elif c.inner:
                out = [f"because({text}, {self.body(c.inner[1], sy or sx)})"]
            else:
                out = [self.put(self.verb(c.verb, bool(sy)), text, sy or f"exterior {sx}")] if c.verb else []
        return self.wrap(out, [], c, sx, negative, None, tail)

    def holding(self, c, sx, sy):
        """What someone thinks, says, wants, sees or makes someone do."""
        verb, (way, deed) = c.verb, c.inner
        old, self.holder = self.holder, self.seats.get(sx) if way == "that" else None
        hears = [self.put("hear", sy, sx)] if sy and sy != sx else []
        try:
            if verb in ("argue", "fight", "complain", "talk", "speak", "shout", "scream", "whisper", "swear", "warn", "agree", "brag") and not c.passive:
                asked = deed.but(asks=way) if isinstance(deed, Clause) and way in ("whether", "why", "where", "when", "how") else deed
                return [self.put(verb, sx, sy), f"declare({sx}, {self.body(asked)})", *hears]
            if way in ("whether", "why", "where", "when", "how", "who"):
                asked = deed.but(asks=None if way == "who" else way) if isinstance(deed, Clause) else deed
                if way == "whether" and verb not in ("ask", "wonder", "say", "tell") and not (isinstance(deed, Clause) and deed.degree == "?"):
                    text = self.body(deed)
                    return [f"or(have({sx}, {text}), have({sx}, not({text})))"]
                doer = sy if sy in ("x", "y") and verb in ("teach", "tell", "show") else sx
                text = self.body(asked, doer if isinstance(deed, Clause) and deed.subj is None else None)
                if verb == "teach":
                    return [f"make({sx}, have({sy or f'exterior {sx}'}, {text}))"]
                if verb == "wonder":
                    return [f"want({sx}, have({sx}, {text}))"]
                return [f"declare({sx}, {text})", *hears] if verb in ("ask", "tell", "say", "explain", "show") else [f"not(have({sx}, {text}))" if verb == "forget" else f"have({sx}, {text})"]
            if c.neg and verb in ("want", "wish", "like", "love") and way in ("to", "does"):  # she doesn't want to: she wants not to
                return [f"reject({sx}, {self.body(deed, sy if way == 'does' and sy else sx)})"]
            if way == "quote":
                return [f"declare({sx}, {self.body(deed)})", *hears]
            if way == "that":
                if verb in FACT and not c.neg and not self.deep and verb not in SAYING:  # what one knows or sees is so
                    text = self.body(deed)
                    self.said.append(text)
                    return [f"have({sx}, {text})"]
                text = self.body(deed)
                if verb in SAYING:
                    text = f"successor({text})" if verb == "promise" and not text.startswith("successor") else text
                    return [f"declare({sx}, {text})", *hears]
                return {"hope": [f"want({sx}, {text})"], "wish": [f"want({sx}, {text})"], "want": [f"want({sx}, {text})"], "forget": [f"not(have({sx}, {text}))"], "doubt": [f"not(have({sx}, {text}))"],
                        "fear": [f"have({sx}, potential({text}))", self.put("fear", sx)], "worry": [f"have({sx}, potential({text}))", self.put("fear", sx)], "regret": [f"have({sx}, {text})", self.put("regret", sx)],
                        "imagine": [f"have({sx}, potential({text}))"], "dream": [f"have({sx}, potential({text}))"], "guess": [f"have({sx}, potential({text}))"], "suppose": [f"have({sx}, potential({text}))"],
                        "expect": [f"have({sx}, successor({text}))"], "predict": [f"declare({sx}, successor({text}))"], "seem": [f"potential({text})"], "pretend": [f"declare({sx}, {text})", f"not({text})"],
                        }.get(verb, [f"have({sx}, {text})"])
            text = self.body(deed, sy if way == "does" and sy else sx)
            if way == "does":
                y = sy or f"exterior {sx}"
                if verb in ("see", "hear", "watch", "feel", "find", "notice"):
                    return [self.put(self.verb(verb, True), sx, y), text]
                if verb in ("let", "allow", "teach"):
                    return [f"make({sx}, potential({text}))"]
                if verb in ("want", "need"):
                    return [f"want({sx}, {text})"]
                if verb == "expect":
                    return [f"have({sx}, successor({text}))"]
                if verb == "help":
                    return [self.put("help", sx, y), f"goal({y}, {text})"]
                if verb in ("ask", "beg", "invite"):
                    return [f"declare({sx}, want({sx}, {text}))", *hears]
                if verb in ("tell", "order", "order-it", "command", "warn", "forbid"):
                    return [f"declare({sx}, goal({y}, {f'not({text})' if verb == 'forbid' else text}))", *hears]
                return [f"make({sx}, {text})"]
            return {"want": [f"want({sx}, {text})"], "wish": [f"want({sx}, {text})"], "hope": [f"want({sx}, {text})"], "need": [self.put("must", sx), f"goal({sx}, {text})"],
                    "like": [f"because({text}, {self.put('joy', sx)})"], "love": [f"because({text}, {self.put('joy', sx)})"], "enjoy": [f"because({text}, {self.put('joy', sx)})"], "prefer": [f"want({sx}, {text})"],
                    "hate": [f"because({text}, {self.put('pain', sx)})"], "fear": [f"have({sx}, potential({text}))", self.put("fear", sx)], "begin": [f"begin({text})"], "start": [f"begin({text})"], "begin-it": [f"begin({text})"],
                    "stop": [f"end({text})"], "stop-it": [f"end({text})"], "finish": [f"end({text})"], "continue": [f"stay({text})"], "keep": [f"stay({text})"], "refuse": [f"not(want({sx}, {text}))"],
                    "avoid": [f"goal({sx}, not({text}))"], "seem": [f"potential({text})"], "appear": [f"potential({text})"], "learn": [self.put("learn", sx), f"goal({sx}, potential({text}))"], "forget": [f"goal({sx}, {text})", f"not({text})"], "fail": [f"goal({sx}, {text})", f"not({text})"],
                    "manage": [f"goal({sx}, {text})", text], "pretend": [f"declare({sx}, {text})", f"not({text})"], "dare": [text], "remember": [f"have({sx}, {text})"], "remember-to": [text], "imagine": [f"have({sx}, potential({text}))"], "miss": [f"want({sx}, {text})"], "regret": [text, self.put("regret", sx)],
                    "promise": [f"declare({sx}, successor({text}))"], "agree": [f"declare({sx}, successor({text}))"], "offer": [f"declare({sx}, potential({text}))"], "go": [self.put("go", sx), f"goal({sx}, {text})"], "afford": [f"potential({text})"],
                    "expect": [f"have({sx}, successor({text}))"]}.get(verb, [f"goal({sx}, {text})"])
        finally:
            self.holder = old

    # ---- Around it ----

    @staticmethod
    def counted(at, np):
        """How many there are: a number, or more or less than one."""
        if not np.bound:
            return [f"equal({at}, {np.number})"]
        limit = f"exterior {at}"
        over, under = f"excess({at}) deficit({limit})", f"deficit({at}) excess({limit})"
        return [f"equal({limit}, {np.number})", {"over": over, "under": under, "least": f"not({under})", "most": f"not({over})"}[np.bound]]

    def spot(self, sx):
        """What's around someone, or if that is taken, what's around that."""
        at = f"exterior {sx}"
        while at in self.spots or at in self.around:
            at = f"exterior {at}"
        self.spots.add(at)
        return at

    def where(self, way, np, sx, sy, verb=None):
        """Around, into, from: a place is what's around someone, and an atom says when."""
        if way == "from" and np.name and verb in ("be", "exist", None, "come") and sx in ("x", "y"):
            way = "origin"  # she is from Canada, and comes from there
        if way in ("origin", "of-language"):  # a Canadian song, a French dictionary
            p = self.place(np, sx)
            return [*self.describe(np, p), self.put("come-from" if way == "origin" else "sign", sx, p)] if p else []
        if way == "with" and np.det == "no":  # with no experience
            return self.where("without", self.held_on(np.but(det="")), sx, sy, verb)
        if np.pron == "each-other":  # they write to each other
            word = "hear" if way == "to" and verb in SAYING | {"say", "speak", "talk", "listen", "write"} else BETWEEN_TWO.get(way, "near")
            return [self.put(word, sx, f"exterior {sx}"), self.put(word, f"exterior {sx}", sx)]
        if np.pron == "everyone" and not np.rels:  # before everyone else
            np = Np(words=[("people", "")], many=True)
            self.keep.append(np)
        if np.items and np.conj == "or" or np.gap and isinstance(self.gaps[-1], str):
            p = self.place(np, sx)
            return [self.put(BETWEEN_TWO.get(way, "near") if way in ("with", "to", "from", "for") else "place" if False else BETWEEN_TWO.get(way, "near"), sx, p), *self.describe(np, p)] if p else []
        if np.gap:
            np = self.gaps[-1]
        if way in ("in", "inside", "into") and np.pron in ("it", "they") and (p := self.held_in(np, sx, verb)):  # there was money in it
            text = self.put("have", p, sy if sy and verb in PUT else sx)
            return [f"successor({text})" if way == "into" else text]
        if way == "between" and np.items and len(np.items) == 2:
            at = self.spot(sx)
            return [self.put("between", sx, at), *self.describe(np.items[0], at), *self.describe(np.items[1], f"exterior {at}")]
        if way == "same-as":
            alike = "same"
            if self.english.folk(np) and (mine := self.nouns.get(self.seats.get(sx))) and self.kinds.get(self.seats.get(sx)) == "thing":  # the same coat as my mother: as hers
                np = Np(det="the", words=[mine], owner=np, sensed=True, fresh=True)
                alike = "kind"
            p = self.place(np, sx)
            return [*self.describe(np, p), self.put(alike, sx, p)] if p else []
        if way == "like":
            if np.pron or np.name or np.owner and np.words and self.related(self.head(np)):  # she looks like her mother: like that very one
                p = self.place(np, sx)
                return [*self.describe(np, p), f"potential({self.put('same', sx, p)})"] if p else []
            return [f"potential({' '.join(self.describe_one(np.but(ref=self.new()), sx))})"]
        if way == "as" and sy in ("x", "y") and verb in ("give", "use", "take", "keep", "choose", "get", "send", "offer", "bring", "receive", "hire"):  # she gave him the map as a present: the map is it
            return self.describe_one(np.but(ref=self.new()), f"interior {sy}" if verb in ("give", "send", "offer", "bring") else sy)
        if way == "as":
            return self.describe_one(np.but(ref=self.new()), sx)
        if way in ("from", "to") and np.pron == "those" and isinstance(np.number, int) and np.number < 25 and not np.of and sx in ("x", "y"):  # from nine to five
            at = f"{'predecessor' if way == 'from' else 'successor'} exterior {sx}"
            return [self.put("hour", at), *self.counted(f"interior {at}", np)]
        if way in ("by", "until", "before") and np.of and np.owner is not None and self.english.is_time(np.owner) and self.head(np) in ("end", "beginning", "middle"):  # by the end of the week
            return [f"successor({' '.join(self.where('at', np, sx, sy, verb))})"]
        if way in ("at", "by", "before", "until", "after", "since", "around") and np.pron == "those" and isinstance(np.number, int) and np.number < 25:  # at six: six hours came before
            some = [self.put("hour", f"predecessor exterior {sx}"), *self.counted(f"interior predecessor exterior {sx}", np)]
            if getattr(np.number, "minutes", 0):  # half past five: five hours, and then thirty minutes
                some += [self.put("minute", f"exterior {sx}"), f"equal(interior exterior {sx}, {np.number.minutes})"]
            return some if way in ("at", "around") else [f"{'predecessor' if way in ('after', 'since') else 'successor'}({' '.join(some)})"]
        if way in ("in", "since", "after", "until", "before", "by") and np.pron == "those" and isinstance(np.number, int) and np.number > 99:  # in 1950
            some = [self.put("year", f"predecessor exterior {sx}"), *self.counted(f"interior predecessor exterior {sx}", np)]
            return some if way == "in" else [f"{'predecessor' if way in ('after', 'since') else 'successor'}({' '.join(some)})"]
        if self.english.is_time(np) and way in ("in", "at", "on", "for", "during", "by", "since", "until", "within", "after", "before"):
            return self.when(np, sx, way)
        if np.name and way in ("in", "inside", "into"):  # in Spain
            p = self.place(np, sx)
            return [self.put("place", p, sx) if way != "into" else f"successor({self.put('place', p, sx)})"] if p else []
        person = np.pron and np.pron not in ("this", "something", "nothing", "everything") or np.name or self.english.folk(np)
        if way == "without":
            if person:
                p = self.place(np, sx)
                return [*self.describe(np, p), self.put("without", sx, p)] if p else []
            return [f"without({sx}, {w})" for w in self.describe_one(np.but(ref=self.new()), sx)]
        if way == "about" and (self.thing or verb == "be"):  # a story about a wolf: it's a sign of the wolf
            at = self.thing or sx
            deep, self.deep = self.deep, self.deep + 1
            p = self.place(np, sx)
            self.deep = deep
            if p:
                return [*self.describe(np, p), self.put("sign", at, p)]
        if way == "about" and not person and (verb not in SAYING | SPOKE | FACT | ASKED or verb == "see" and sy):
            some = self.spot(sx)
            return [self.put("because", some, sx), *self.describe(np, some)]
        if way == "about":
            if not person:
                return self.describe(np, f"interior {sy or sx}")
            return [*self.describe(np, p), self.put("have", sx, p)] if (p := self.place(np, sx)) else []
        if way == "because-of":
            p = self.place(np, sx)
            return [*self.describe(np, p), self.put("because", p, sx)] if p else []
        if way == "by" and np.number is not None and self.head(np) in ("second", "minute", "hour", "day", "week", "month", "year"):  # late by three hours
            return self.when(np, sx, "for")
        if way == "for" and np.words and self.head(np) in MONEY | {"money"} and verb in ("buy", "sell", "get", "rent", "offer"):  # for fifty dollars
            if verb in ("sell", "offer"):
                return [self.put("get", sx), *self.describe(np, f"interior {sx}")]
            return [self.put("pay", sx), *self.describe(np, f"interior exterior {sx}")]
        if way == "for" and verb == "work" and np.words and self.head(np) in WORKED and (p := self.place(np, sx)):
            return [*self.describe(np, p), self.put("good", sx, p)]
        if way == "for" and np.pron in ("everything", "something", "nothing", "this") and not np.words:
            at = self.spot(sx)
            return [*self.describe(np, at), self.put("because", at, sx)]
        if way == "for" and not person and np.words:
            other = "y" if sx == "x" else "x"
            if other in self.busy or self.seats.get(other) is not None and verb in ("buy", "get", "need", "want"):  # a bag for the apples: the bag isn't the apples
                other = self.spot(sx) if sx in ("x", "y") else f"exterior {sx}"
            return [f"goal({sx}, {' '.join(self.describe_one(np.but(ref=self.new()), other))})"]
        if way == "for" and not person:
            return []
        if person:
            p = self.place(np, sx)
            if p is None or p == sx:
                return []
            text = self.describe(np, p)
            if way == "to" and verb in SAYING | {"say", "speak", "talk", "listen", "introduce"}:
                return [*text, self.put("hear", p, sx)]
            return [*text, self.put(BETWEEN_TWO.get(way, "near"), sx, p)]
        if way in ("under", "below", "above", "over", "behind", "in-front-of", "outside"):
            if way == "over" and verb in ("fight", "argue", "talk", "worry", "quarrel"):  # over the land: because of it
                return [self.put("because", f"exterior {sx}", sx), *self.describe(np, f"exterior {sx}")]
            if f"exterior {sx}" in self.spots and verb not in ("look-for", "search", "hide", "look", "run", "go"):  # a flat above a bakery: it's not we who are above it
                at = self.spot(sx)
                return [self.put(BETWEEN_TWO[way], at.removeprefix("exterior "), at), *self.describe(np, at)]
            return [self.put(BETWEEN_TWO[way], sx, f"exterior {sx}"), *self.describe(np, f"exterior {sx}")]
        if way == "near" and np.words:
            at = self.spot(sx)
            return [self.put("near", at.removeprefix("exterior "), at), *self.describe(np, at)]
        if np.det == "every" and np.words and not np.rels and sx in ("x", "y") and way in ("in", "at", "on") and not self.deep:  # in every garden: if it's a garden around her, she looked there
            self.everys = [*(self.everys or []), " ".join(self.describe_one(np.but(ref=self.new(), det="a"), self.spot(sx)))]
            return []
        n = self.number(np)
        if np.pron or n in self.seats.values() and self.seats.get(sx) != n:  # a place that was spoken of before
            p = self.place(np, sx)
            if p and p != sx and not p.startswith("ext"):
                return [*self.describe(np, p), f"{INTO.get(way, '')}place({p}, {sx})" if not INTO.get(way) else f"{INTO[way].strip()}({self.put('place', p, sx)})"]
        at = f"{INTO.get(way, '')}{self.spot(sx) if not INTO.get(way) else f'exterior {sx}'}"
        deep, self.deep = self.deep, self.deep + 1
        if n in self.last and len(self.last) > 1:  # "it" is sooner what is there than the place
            self.last.remove(n)
            self.last.insert(max(0, len(self.last) - 2), n)
        out = self.describe(np, at)
        self.deep = deep
        return out

    def held_on(self, np):
        self.keep.append(np)  # or another one could get its id
        return np

    def amount(self, np):
        """More water: more than before. More water than him: that's said by excess(...)."""
        return {"few": "fewer"}.get(np.number, "more") if np.more and not self.than else np.number

    def when(self, np, sx, way=""):
        """This morning, for three days, two years ago."""
        if np.ago and not np.words:
            return [self.put("time", f"predecessor {sx}"), self.put("long", f"predecessor {sx}")]
        if np.owner and not np.of:  # for her son's birthday
            return self.describe(np, f"exterior {sx}")
        some = np.words or []
        words = [self.much(self.put(w, sx if k == len(some) - 1 or not self.english.is_time_word(w) and w not in ("first", "second-one", "third", "last-one") or w == "previous" else f"exterior {sx}"), d) for k, (w, d) in enumerate(some)]
        if np.det == "every" and not np.whole:
            words.append(self.put("again", sx))
        if np.here and some and some[-1][0] in ("week", "month", "year", "morning", "afternoon", "evening", "winter", "spring", "summer", "autumn"):  # this year
            words.append(self.put("today" if some[-1][0] in ("morning", "afternoon", "evening") else "now", sx))
        if np.whole:  # all day
            words.append(self.put("whole", sx))
        if np.number == "?":  # how many hours
            words.append(f"unknown(interior exterior {sx}, interior exterior {sx})")
            return words
        if np.number in AMOUNTS:
            words.append(self.put(self.amount(np), f"exterior {sx}"))
        elif np.number not in (None, 1):
            words += self.counted(f"interior exterior {sx}", np)
        if np.owner and np.of and np.owner.words:  # the first Sunday of the month
            words += self.describe(np.owner, f"exterior exterior {sx}")
        if np.rank:  # the fourth day
            words.append(f"equal(interior predecessor exterior {sx}, {np.rank})")
        if way == "in" and (np.number not in (None, 1) or np.det == "a") and self.ahead and self.head(np) in ("second", "minute", "hour", "day", "week", "month", "year"):  # in ten minutes
            return [f"successor({' '.join(words)})"]
        if way == "since":  # it began before
            return [f"predecessor({self.put('begin', sx)} {' '.join(words)})"]
        if np.ago or way == "after":
            return [f"predecessor({' '.join(words)})"]
        return [f"successor({' '.join(words)})"] if way in ("before", "until", "by") else words

    def how(self, adverb, sx, verb):
        word, degree, *who = adverb
        if who:
            p = self.place(who[0], sx)
            if p is None:
                return [self.put(word, sx)]
            self.said += self.describe(who[0], p)
            if degree == "as":
                return [f"equal({self.put(word, sx)}, {self.put(word, p)})"]
            much, little = ("deficit", "excess") if degree == "less" else ("excess", "deficit")
            if who[0].thinks:
                return [f"{much}({self.put(word, sx)})", f"have({p}, potential({little}({self.put(word, sx)})))"]
            return [f"{much}({self.put(word, sx)})", f"{little}({self.put(word, p)})"]
        if word in ("home", "outside", "inside", "upstairs", "downstairs") and verb in MOTION | {"carry", "bring", "take", "bring-along"}:
            return [self.put(word, f"successor exterior {sx}")]
        if word in ("upstairs", "downstairs") or word == "home":
            return [self.put(word, f"exterior {sx}" if f"exterior {sx}" not in self.spots else f"successor exterior exterior {sx}")]
        self.used.add(word)
        word = {"now": "now", "once": "predecessor", "twice": "again", "finally": "end", "sudden": "sudden"}.get(word, word)
        if word == "predecessor":
            return []
        return [self.much(self.put(word, sx), degree)]

    def wrap(self, core, around, c, sx, negative, given, tail, sy=None):
        """How sure, when and whether."""
        text = " ".join(core)
        outer = [self.put(w, sx) for w, *_ in c.advs or [] if w in ("stay", "also", "already", "eventually")]
        if outer and text:
            around = [w for w in around if w not in outer]
            if text in outer:
                text = ""
            for w in outer:
                text = text.removesuffix(f" {w}")
        if self.everys and text:
            text, self.everys = f"if({' '.join(self.everys)}, {text})", None
        for cause in getattr(self, "causes", []):
            text = f"because({cause}, {text})"
        self.causes = []
        if c.alike is not None and sx in self.seats and text and (p := self.place(c.alike, sx)):
            self.said += self.describe(c.alike, p)
            text = f"equal({text}, {self.put(self.verb(c.verb, bool(sy)), sx, p) if c.better else self.put(self.verb(c.verb, bool(sy)), p, sy)})"
        if c.than is not None and sx in self.seats:  # she has more money than him
            p = self.place(c.than, sx)
            if p and c.better:  # she likes it more than she likes that
                self.said += self.describe(c.than, p)
                around, text = [*around, f"deficit({self.put(c.verb, sx, p)})"], f"excess({' '.join(core)})"
            elif p and c.than.thinks:  # less time than we thought: we think it's more
                self.said += self.describe(c.than, p)
                much, little = ("deficit", "excess") if c.fewer else ("excess", "deficit")
                around = [*around, f"have({p}, potential({little}({' '.join(core)})))"]
                text = f"{much}({' '.join(core)})"
            elif p:
                self.said += self.describe(c.than, p)
                again = " ".join(core)
                verb = self.verb(c.verb, bool(sy)) if c.verb not in ("be", None) else None
                around = [*around, self.much(self.put(verb, p), "excess" if c.fewer else "deficit")] if verb else around
                text = f"{'deficit' if c.fewer else 'excess'}({again})"
        if text and c.best:  # like it best: much, and what's around it only a little
            around, text = [*around, f"deficit({self.put(self.verb(c.verb, True), sx, f'exterior {sx}')})"], f"excess({text})"
        if text and c.degree and not (self.story is None):
            text = self.much(text, c.degree)
        tense = "before" if tail and c.tense == "past" or c.modal == "must" and c.tense == "past" and c.subj is not None else c.tense
        if around and text and (c.asks == "whether" and c.advs or c.modal == "must" and c.tense == "past" and c.advs or negative or given is not None or c.modal == "will" or c.order):  # "not in the forest" is about the forest too
            text, around = " ".join([text, *around]), []
        elif not text:
            text, around = " ".join(around), []
        if not text:
            return []
        for modal in (c.modal2, c.modal):
            if modal == "must" and c.notall:  # said below, around the "if"
                continue
            if modal == "must" and negative and c.free:  # you don't have to: nobody wants it
                text = f"want(exterior {sx}, {text})"
            elif modal == "must" and c.verb == "be" and c.subj is not None and (c.subj.pron in ("he", "she", "it", "they", "someone") or c.subj.words) and not c.comp and c.pps and c.pps[0][0] in ("in", "at", "on", "under", "near") and not c.times and len(c.pps) == 1:  # somebody must be at home
                text, negative = f"not(potential(not({text})))" if not negative else f"not(potential({text}))", False
            elif modal == "must" and c.verb == "be" and c.subj is not None and (c.subj.pron not in ("i", "you", "we") or any(isinstance(i, tuple) and i[0] == "is" and i[1] in ("hungry", "thirsty", "tired", "cold", "mad", "crazy", "mistaken", "wrong", "proud", "happy", "rich", "worried", "ill", "exhausted") for i in c.comp or [])) and any(isinstance(i, tuple) and i[0] in ("is", "aged", "who") and i[1] not in ("quiet", "careful", "polite", "ready", "clean", "closed", "still", "honest", "obey") for i in c.comp or []):
                text, negative = f"not(potential(not({text})))" if not negative else f"not(potential({text}))", False  # he must be sixty: it can't be otherwise
            elif modal == "must":  # it's others who want it, or there's no other way it could be
                person = c.subj is not None and c.subj.pron == "nobody" or c.subj is not None and not given and (self.english.folk(c.subj) or c.subj.pron == "they")
                if c.subj is not None and c.subj.pron == "nobody":  # nobody has to run: it's wanted of no one
                    text = f"want(exterior {sx}, {text})"
                    continue
                text = f"not({text})" if negative else text
                text, negative = f"want(exterior {sx}, {text})" if person or c.order else f"not(potential(not({text})))", False
            elif modal in ("can", "would"):
                text = f"potential({text})"
        if c.ended:
            text = f"end({text})"
        if negative:
            text = f"not({text})"
        if outer:
            text = " ".join([text, *(w for w in outer if w not in text.split())])
        if c.meant is not None:
            text = f"goal({sx}, {text}) {text}" if c.meant else f"not(goal({sx}, {text})) {text}"
        if c.order and not c.modal:  # a command says what someone wants: whoever says it, or all of us
            text = f"want({sx if c.subj and c.subj.pron == 'we' else f'exterior {sx}'}, {text})"
        elif c.modal == "will":
            text = f"successor({text})"
        elif tense == "before" or tense == "past" and not self.story:
            text = f"predecessor({text})"
        if given is not None:
            text = f"if({' '.join(given)}, {text})"
        if c.notall:
            text = f"not({text})"
            if c.modal == "must":
                text = f"want(exterior {sx}, {text})"
        E = f"exterior {sx}"
        if c.asks == "whether" and c.degree != "?":
            text = f"or({text}, not({text}))"  # a question is all of its answers
        elif c.asks == "why":
            text = f"because(unknown({E}, {E}), {text})"
        elif c.asks == "where":
            at = f"{INTO.get(c.end, '')}{E}" if not (sy and c.verb in PUT) else f"exterior {sy}"  # where the keys are, and not who looks
            around = [*around, f"unknown({at}, {at})"]
        elif c.asks in ("how-long", "how-often"):  # what is its length, how many times
            at = E if not re.search(rf"(?<!exterior ){E}\b", " ".join([text, *around])) else f"exterior {E}"
            around = [*around, f"duration({at}) unknown({at}, {at})" if c.asks == "how-long" else f"time({at}) unknown(interior {at}, interior {at})"]
        elif c.asks == "when":
            around = [*around, self.put("time", E), f"unknown({E}, {E})"]
        elif c.asks == "how":
            around = [*around, self.put("tool", E, sx), f"unknown({E}, {E})"]
        late, self.late = self.late, []
        return [text, *around, *late]

    def join(self, j):
        """Because, although, if, when: two claims in one."""
        def words(c):
            self.joined = c is not (j.sub if j.front else j.main)
            return [w for one in (self.spread(c) if not isinstance(c, Join) else [c]) for w in self.claim(one)]
        if j.front:
            a = words(j.sub)
            who = j.sub.subj if isinstance(j.sub, Clause) else None
            if isinstance(who, Np) and who.owner is not None and who.owner.pron in ("he", "she") and who.words and self.head(who) in KIN and isinstance(j.main, Clause) and j.main.subj is not None and j.main.subj.pron == "they":
                self.pair = (self.owner(who.owner), self.number(who))  # when her sister woke up, they ate it: the two of them
            b = words(j.main)
        else:
            b, a = words(j.main), words(j.sub)
        self.joined = False
        a, b = " ".join(a) or "have", " ".join(b) or "have"
        if j.kind in ("when", "while") and b.startswith("predecessor(") and not a.startswith("predecessor("):  # I used to play when I was a child: both were before
            tail = grids.split(b, " ")
            return [f"predecessor({a} {tail[0][len('predecessor('):-1]})", *tail[1:]]
        if j.kind in ("because", "although", "if"):
            return [f"{j.kind}({a}, {b})"]
        if j.kind == "as-if":  # he speaks as if he knew everything
            return [f"equal({b}, potential({a}))"]
        if j.kind == "unless":
            return [f"if(not({a}), {b})"]
        if j.kind == "so-that":
            sx = next((p for p, n in self.seats.items() if n == self.subject), "x")
            return [f"goal({sx}, {a})", b] if j.front else [b, f"goal({sx}, {a})"]
        if j.kind in ("after", "before"):
            return [f"{'predecessor' if j.kind == 'after' else 'successor'}({a})", b]
        return [a, b]

    # ---- Sentences ----

    def say(self, tree):
        """A tree as sentences of Latis, each a list of words."""
        if isinstance(tree, Group) and tree.conj == "and":
            return [line for one in tree.items for line in self.say(one)]
        if isinstance(tree, Join) and tree.kind in ("when", "after", "before", "if") and not tree.front and isinstance(tree.main, Clause) and tree.main.verb in ("promise", "hope", "plan", "say", "tell") and isinstance(tree.main.inner, tuple) and isinstance(tree.main.inner[1], Clause) \
                and (tree.main.verb in ("promise", "hope", "plan") or tree.main.inner[1].modal in ("would", "will")) and isinstance(tree.sub, Clause):  # he promised to call as soon as he landed: he hadn't landed yet
            way, inner = tree.main.inner
            inner = inner if inner.subj is not None else inner.but(subj=tree.main.subj, modal="will")
            tree = tree.main.but(inner=("that", Join(kind=tree.kind, main=inner, sub=tree.sub.but(tense=None), front=False)))
            self.keep.append(tree)
        some = self.spread(tree) if isinstance(tree, Clause) else [tree]
        if isinstance(tree, Clause) and some == [tree] and tree.verb == "leave" and tree.obj is None and tree.subj is not None and tree.subj.items and tree.subj.conj == "and" and not tree.neg:
            some = [tree.but(subj=one) for one in tree.subj.items]  # Rose and Ben left: each did, and not one from the other
            self.keep += some
        out = []
        for one in some:
            saved = self.state()
            self.open()
            try:
                self.mine = None
                self.met = self.greeted
                try:
                    words = self.claim(one)
                except NoRoom:
                    self.restore(saved)
                    saved, self.tight = self.state(), True
                    self.open()
                    words = self.claim(one)
            except NoRoom:
                self.restore(saved)
                if isinstance(one, Join):  # not enough pointers for everyone, so each half becomes its own sentence
                    first, then = (one.sub, one.main) if one.front or one.kind == "after" else (one.main, one.sub)
                    if one.kind not in ("when", "after", "before"):
                        self.leave_out(one.kind)
                    out += [line for part in (first, then) for line in self.say(part)]
                else:
                    self.leave_out("a sentence with too many people")
                continue
            finally:
                self.tight = False
            if isinstance(one, Join) and one.kind in ("when", "while", "as") and len(self.loose) > len(saved["loose"]):  # someone was left out, so say it in two
                left = [line for _ in [self.restore(saved)] for line in [*self.say(one.main), *self.say(one.sub.but(advs=[*(one.sub.advs or []), ("meanwhile", "")]) if isinstance(one.sub, Clause) else one.sub)]]
                out += left
                continue
            if self.subject is not None:  # who it was about comes to mind first
                self.last = [m for m in self.last if m != self.subject] + [self.subject]
            out += [*self.before, [w for some in (*self.names.values(), *self.said, *words) for w in grids.split(some, " ")]]
        return out

    def state(self):
        return {k: v.copy() if hasattr(v, "copy") else v for k, v in vars(self).items() if k in ("seats", "loose", "count", "kinds", "last", "refs", "people", "pair", "subject", "gaps", "order", "titled", "weight", "nouns", "born")} | {"told": {n: set(s) for n, s in self.told.items()}}

    def restore(self, state):
        vars(self).update(state)

    def sentence(self, text):
        """English to a list of sentences, each a list of words."""
        if made := compute.read(text, self.english.numbers):  # 2 is equal to 1 plus 1
            if said := compute.reply(made[0], self.latis, made[1]):
                self.sums.append((text, said))
            self.seats = {"x": None, "y": None}  # x and y were numbers, so whoever comes next says who they are
            return [made[0]]
        if (said := text.strip(" .!?,").lower()) in ("yes", "no"):  # what is around is true, or it isn't
            return [["true(exterior x)" if said == "yes" else "false(exterior x)"]]
        self.asking = text.rstrip(" \"'").endswith("?")
        trees, skipped, strange = self.read(text)
        if trees is None:
            self.loose.append(text)
            return []
        self.keep.append(trees)
        self.loose += skipped
        self.unknown += strange
        self.count_said += 1
        self.used, self.met, self.greeted = set(), None, None
        self.weight = {n: (0.6 if self.kinds.get(n) in ("man", "woman", "someone", "name") else 0.5) * w for n, w in self.weight.items()}
        out = self.tell(trees)
        self.loose += [w for w in content(trees) if w not in self.used and f"{w}-it" not in self.used and w not in self.loose]
        return out

    def tell(self, trees):
        out, k = [], 0
        while k < len(trees):
            tree = trees[k][1]
            while k + 1 < len(trees) and trees[k + 1][0] == "so":
                k += 1
                tree = Join(kind="because", main=trees[k][1], sub=tree, front=True)
                self.keep.append(tree)
            out += self.say(tree)
            k += 1
        for name, n in list(self.people.items()):  # Rose was only around the others so far, so say who she is
            if isinstance(name, str) and name[0].isupper() and n in self.order and name not in self.titled and self.idea(name) and n not in self.seats.values():
                self.open()
                self.seat("y", n)
                if self.said:
                    out.append([*self.names.values(), *self.said])
        return [list(dict.fromkeys(w for w in words if w)) for words in out if words]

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

    def text(self, english):
        """A whole text: (English, words, rows) for each sentence of Latis."""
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
        out, words = [], re.findall(r"[a-z]+", re.sub(r'"[^"]*"', "", english).lower())
        verbs = [form for w in words for base, form in self.english.forms(w)[:1] if self.english.is_verb(base)]
        past = sum(w in ("was", "were", "had", "did") for w in words) + verbs.count("past")
        here = sum(w in ("is", "are", "am", "has", "does", "do", "will", "can", "must") for w in words) + verbs.count("s")
        self.story = past > here  # in a story, the past goes without saying
        for sentence, quotes in sentences(english):
            saved = self.state()
            self.prons, sums = [], len(self.sums)
            try:
                made = self.sentence(sentence) if not quotes else self.speech(sentence, quotes)
            except (KeyError, TypeError, AttributeError, ValueError, IndexError):  # a mistake in here: better to say so than to stop
                self.restore(saved)
                self.said, self.before, made = [], [], []
            shown = re.sub(r"\bnamed-([A-Z][A-Za-z-]*)", lambda m: f"called {m[1].replace('-', ' ')}", sentence if not quotes else quotes[1])
            for k, words in enumerate(made):
                rows = [self.latis.together(w) for w in words]
                drawn = grids.write(self.latis, *words) if self.draws else []
                if self.draws and (any(rule for shape in drawn for rule in grids.broken(shape)) or not grids.reads_back(self.latis, *words)):  # the rules in AGENTS.md
                    raise Problem(f"a glyph of '{shown}' breaks the rules")
                out.append((shown if k == 0 else "", words, rows))
            if made and not self.sums[sums:] and (why := self.doubt.reasons(shown, " ".join(w for one in made for w in one), dict.fromkeys(self.prons), self.again)):
                self.doubts.append((shown, why))
            self.again |= {self.doubt.plain(w) for w in re.findall(r"[a-z]+", shown.lower())}
            low = re.findall(r"[a-z']+", shown.lower())
            self.light += re.findall(r"\bat least\b|\bat most\b", shown.lower()) if "excess(" not in " ".join(w for one in made for w in one) else []
            said = " ".join(w for one in made for w in one)
            self.light += [w for w in low if not (w == "yet" and re.search(r"\b(now|already)\b", said) or w == "just" and ("recent" in said or "exact" in said)) and w in ("even", "just", "yet", "however", "indeed", "actually", "quite", "absolutely") and not (w == "however" and "although(" in said) or w == "only" and "not only" not in shown.lower() and "single" not in said and "equal(interior" not in said]
            if not made and shown not in self.loose:
                self.loose.append(shown)
        return out

    def speech(self, frame, quotes):
        """"I am cold," said the king: in it, I is the king."""
        said, shown = quotes
        trees, skipped, strange = self.read(frame) if frame else ([("", Clause(verb="say", subj=Np(ref=self.speaker)))], [], [])
        if trees is None:
            self.loose.append(shown)
            return []
        self.used, kept = set(), len(self.keep)
        self.keep.append(trees)
        self.loose += skipped
        self.unknown += strange
        both = trees[0][1]
        if isinstance(both, Group) and both.conj == "and" and all(isinstance(tree, Clause) and tree.subj is not None for tree in both.items) and both.items[0].verb not in SPOKE:  # he stood up and said
            trees = [(trees[0][0] if k == 0 else "", tree) for k, tree in enumerate(both.items)] + trees[1:]
        saying = next((k for k, (_, tree) in enumerate(trees) if isinstance(tree, Clause) and tree.verb in SPOKE), 0)
        before, trees = self.tell(trees[:saying]) if saying else [], trees[saying:]  # she was angry, and she said
        first = trees[0][1]
        while isinstance(first, (Group, Join)):
            first = first.items[0] if isinstance(first, Group) else first.main
        self.taken = set()
        speaker = self.number(first.subj) if first.subj is not None and not first.subj.items else self.new("someone")
        hearer = next((np for np in (first.obj, *(np for way, np in first.pps or [] if way == "to")) if np is not None and self.english.folk(np)), None)
        self.speaker, out = speaker, []
        other = self.number(hearer) if hearer else next((n for n in reversed(self.last) if n != speaker and self.kinds.get(n) != "thing"), None) or self.new("someone")
        for k, quote in enumerate(s for q in said for s in re.findall(r"[^.!?]+[.!?]*", q) if re.search(r"\w", s)):
            inner, skipped, strange = self.read(quote.strip())
            if quote.strip(" .!?,").lower() in ("yes", "no"):
                inner, skipped, strange = [("", Clause(verb="be", subj=Np(pron="this"), comp=[("is", "true" if quote.strip()[0] in "Yy" else "false", "", "", False)]))], [], []
            if inner is None:
                self.loose.append(quote.strip())
                inner = []
            self.keep.append(inner)
            self.loose += skipped
            self.unknown += strange
            for link, tree in inner:
                self.voice = {"i": speaker, "you": other}
                out += self.say(Clause(verb="say", subj=Np(ref=speaker) if out else first.subj, inner=("quote", tree), advs=None if out else [a for a in first.advs or [] if a[0] in self.english.known], tense=first.tense if not self.story else None))
                self.voice = None
        if hearer is not None and hearer.words and other != speaker:
            out = [[f"equal(y, {self.shown(other)})", *self.describe(hearer, "y")], *out] if not set(self.told.get(other, ())) & {self.head(hearer)} else out
        rest = trees[1:] if first is trees[0][1] else [("", Group(items=trees[0][1].items[1:], conj="and"))] + trees[1:] if isinstance(trees[0][1], Group) else trees[1:]
        out += self.tell(rest)
        self.loose += [w for k in range(kept, len(self.keep)) for w in content(self.keep[k]) if w not in self.used and f"{w}-it" not in self.used and w not in SPOKE and w not in self.loose]
        return [list(dict.fromkeys(w for w in words if w)) for words in [*before, *out] if words]


def content(tree):
    """The words in a tree that have to be said in Latis too. What the rules above turn into atoms isn't among them."""
    if isinstance(tree, (list, tuple)):
        if len(tree) > 1 and tree[0] in ("is", "more", "less", "as") and isinstance(tree[1], str) and tree[1] not in ATOMIC:
            yield tree[1]
        for one in tree:
            yield from content(one) if not isinstance(one, str) else ()
        return
    if isinstance(tree, Np):
        yield from (w for w, _ in tree.words or [] if w not in ATOMIC)
    if isinstance(tree, Clause):
        plain = not (tree.inner or tree.comp or tree.verb in ("be", "exist", "have", None) or tree.obj is not None and tree.obj.pron == "each-other")
        if plain and not (tree.verb == "make" and tree.passive):
            yield tree.verb
        yield from (w for w, *_ in tree.advs or [] if w not in ("once", "finally", "now"))
    if isinstance(tree, (Np, Clause, Group, Join)):
        for name, one in vars(tree).items():
            if isinstance(one, (Np, Clause, Group, Join, list)) and name not in ("words", "lost") or name == "inner" and one:
                yield from content(one)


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


def report(it, lines):
    for english, words, rows in lines:
        if english:
            print(english)
        print(f"  {' '.join(words)}\n    {'  '.join(' '.join(row) for row in rows)}")
    if made := [f"{word} = {it.english.derived[word][1]}" for word in it.english.derived if it.english.derived[word] and any(re.search(rf"\b{word}\b", w) for _, words, _ in lines for w in words)]:
        print(f"Made by rule: {', '.join(made)}")
    for english, said in it.sums:
        print(f"{english} {said}")
    if named := [f"{name} is {it.order[n]}" + (f", called “{it.idea(name)}”" if name in it.titled else "") for name, n in it.people.items() if isinstance(name, str) and name[0].isupper() and n in it.order]:
        print(f"Names: {'; '.join(named)}")
    if it.unknown:
        print(f"Words it doesn't know, left out: {', '.join(dict.fromkeys(it.unknown))}")
    it.loose = [some for some in it.loose if some]
    if it.loose:
        print(f"Didn't fit in: {', '.join(dict.fromkeys(it.loose))}")
    if it.light:
        print(f"Left out, because it says little: {', '.join(dict.fromkeys(it.light))}")
    if it.doubts:
        print("Not sure about:")
        for english, why in it.doubts:
            print(f"  {english}\n    {'; '.join(why)}")
    for _, wrong, should in dict.fromkeys(it.mistakes):
        print(f"Grammar: “{wrong}” should be “{should}”.")
    for error, _ in contradictions.find(it, lines):
        print(f"Contradiction: {error}")


def main(args):
    if not args:
        print(__doc__.strip())
        return 1
    it = Translator()
    if args == ["arrange"]:
        return arrange(it)
    if args == ["test"]:
        return test(it)
    draw = args[0] == "draw" and len(args) > 1
    text = " ".join(args[draw:])
    path = Path(text)
    lines = it.text(path.read_text() if len(text) < 200 and path.is_file() else text)
    report(it, lines)
    if draw:
        picture(it, lines)
    return 0


def picture(it, lines):
    """The page of grids, and the same sentences with English beside them."""
    out, step, y = [], 12, 48
    put, text = grids.pen(out)
    wide = 48 + grids.WIDTH * 36
    for english, words, _ in lines:
        page = grids.set_out(it.latis, [words], grids.WIDTH)
        text(wide + 36, y + 14, english, 17, grids.INK)
        text(wide + 36, y + 34, " ".join(words), 12)
        for i, line in enumerate(page):
            for j, shape in enumerate(line):
                if shape:
                    put(48 + j * 36, y + i * 36, step, shape)
        y += (len(page) - 1) * 36 + 72
    grids.page("translation.svg", out, wide + 36 + max(640, max(len(" ".join(w)) for _, w, _ in lines) * 7), y)


def compare(line):
    """What a test line gives, when that isn't what it should give."""
    global tester
    if tester is None:
        tester = Translator()
    english, _, want = line.partition(" = ")
    got = " / ".join(" ".join(words) for _, words, _ in tester.text(english))
    if got == want and not tester.unknown:
        return ""
    return f"WRONG: {english}\n  expected {want}\n  got      {got}{'  unknown: ' + ', '.join(tester.unknown) if tester.unknown else ''}"


tester = None


def words_in(line):
    """The words of a test sentence."""
    global tester
    tester = tester or Translator()
    tester.draws = False  # there may be no lines yet
    return [sign[0] for _, words, _ in tester.text(line.partition(" = ")[0]) for sign in grids.signs_of(tester.latis, words)[0] if type(sign) is tuple]


def unlike(shape, some):
    """How little a shape looks like a word with these ideas: lines that none of them has, and lines of them that it hasn't."""
    every, missing = 0, []
    for one, long in some:
        every |= one
        missing.append(bin(one & ~shape).count("1") / long)
    return 2 * bin(shape & ~every).count("1") / bin(shape).count("1") + sum(missing) / len(missing) + max(missing) / 2


def compared(job):
    """For one shape, the words that could have it, and what each costs: less if the shape looks like fewer other words."""
    shape, words = job
    far = [unlike(shape, some) for some in words]
    order = sorted(far)
    out = []
    for place, some in enumerate(words):
        every = 0
        for one, _ in some:
            every |= one
        if not shape & ~every and all(one & shape for one, _ in some):
            out.append((place, log(1 + bisect_left(order, far[place]), 2) + far[place]))
    return shape, out


def arrange(it):
    """Choose which words are one glyph, give them their lines, and write them into spelling.txt.

    These are the words of the test sentences and of common.txt. A word can only have lines that its ideas have, with some from every idea. No two
    words can have the same shape, also not upside down. Whoever compares a shape with the ideas of all these words should find the
    right one first, so a shape costs more if it looks more like other words. Of all ways to share out the shapes, this finds the
    cheapest. A word that no shape fits is written as a row of ideas."""
    made, usual, _ = grids.spellings()
    lines = [line for line in (line.split("#")[0].strip() for line in TESTS.read_text().splitlines()) if line]
    idea, used = grids.signs().idea, Counter()
    bit = {line: 1 << i for i, line in enumerate(grids.LINES)}
    mask = lambda shape: sum(bit[line] for line in shape)
    turned = {mask(shape): mask(grids.upside_down(shape)) for shape in grids.shapes()}
    taken = {mask(way) for shape in idea.values() for way in (shape, grids.upside_down(shape))}
    free = sorted(shape for shape, other in turned.items() if shape != other and shape not in taken)
    with Pool() as pool:
        for some in pool.imap(words_in, lines, 8):
            used.update(some)
        common = re.sub(r"#.*", "", (HERE / "common.txt").read_text()).split()
        if unknown := [name for name in common if name not in made]:
            raise grids.Problem(f"common.txt: no word is called {', '.join(unknown)}")
        often = sorted(name for name in {*used, *common} if name in made and made[name] != (name,))
        words = [sorted({(mask(idea[one]), len(idea[one])) for one in made[name]}) for name in often]
        ways = {name: {} for name in often}
        for shape, some in pool.imap(compared, [(shape, words) for shape in free], 64):
            place = min(shape, turned[shape])
            for n, price in some:
                if place not in ways[often[n]] or price < ways[often[n]][place][0]:
                    ways[often[n]][place] = price, shape
    owner = matched({name: dict(sorted(some.items(), key=lambda way: way[1])[:300]) for name, some in ways.items()})
    back = {mask(shape): shape for shape in grids.shapes()}
    text = [line for line in grids.SPELLING.read_text().splitlines() if line.startswith("#")]
    for name in sorted(made, key=lambda name: (name.lower(), name)):
        shape = f" : {grids.code_of(back[ways[name][owner[name]][1]])}" if name in owner else ""
        text.append(f"{name}{' ' + usual[name] if name in usual else ''} = {' '.join(made[name])}{shape}")
    first = next(i for i, line in enumerate(text) if line[0] != "#")
    grids.SPELLING.write_text("\n".join([*text[:first], "", *text[first:]]) + "\n")
    clear = sum(ways[name][owner[name]][0] < 1 + unlike(ways[name][owner[name]][1], words[often.index(name)]) for name in owner)
    print(f"{len(owner)} words got lines. For {clear} of them, no other of these words fits the lines better. Rows of ideas instead: {', '.join(name for name in often if name not in owner) or 'none'}")
    return 0


def matched(ways):
    """The cheapest way to give every name a place of its own. "ways" has the price of each place that a name can have."""
    owner, place, worth, paid = {}, {}, Counter(), {name: 0.0 for name in ways}
    for name in ways:
        far, came, heap, done = {}, {}, [(0.0, 0, name)], set()  # the cheapest row of trades that ends at a free place
        order, end, base = 0, None, {name: 0.0}
        while heap:
            long, _, spot = heappop(heap)
            if spot in base and spot in ways and long <= base[spot] + 1e-9:
                for one, (price, _) in ways[spot].items():
                    cost = long + price - paid[spot] - worth[one]
                    if one not in done and cost < far.get(one, 9e9) - 1e-12:
                        far[one], came[one], order = cost, spot, order + 1
                        heappush(heap, (cost, order, one))
                continue
            if spot in done or long > far.get(spot, 9e9) + 1e-9:
                continue
            done.add(spot)
            if spot not in place:
                end = spot
                break
            base[place[spot]], order = long, order + 1
            heappush(heap, (long, order, place[spot]))
        if end is None:
            continue
        last = far[end]
        for spot in done:
            worth[spot] += far[spot] - last
        for one, long in base.items():
            paid[one] += last - long
        while end is not None:
            one = came[end]
            before = owner.get(one)
            owner[one], place[end], end = end, one, before
    return owner


def test(it):
    lines = [line for line in (line.split("#")[0].strip() for line in TESTS.read_text().splitlines()) if line]
    with Pool() as pool:
        wrong = [said for said in pool.imap(compare, lines, 8) if said]
    print(*wrong, sep="\n", end="\n" if wrong else "")
    print(f"{len(lines) - len(wrong)} of {len(lines)} sentences come out as they should")
    return 1 if wrong else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Problem as problem:
        sys.exit(f"Problem: {problem}")
