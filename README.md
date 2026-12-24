# Latis

Latis is a constructed language where every line of a glyph is something that happens. A common word is one glyph: a few lines between outside and inside, before and after. Take one line away, and it's another event. So it's dense, about seven glyphs for a sentence, and still built from pieces that mean something.

This is a whole story, *Rex and the snow*:

![Rex and the snow, written in Latis](grids-story.svg)

It has two layers. The **lines** are what you read and write. The **atoms** are underneath: eight tiny ideas and their opposites, which say exactly what each word means, so that a program can reason with it. It's an experiment, and everything here can still change.

## The script

![The ideas and the grammar](grids.svg)

A glyph is a few lines on a grid of 3 by 3 points, and each point is a place and a time:

| | before | now | after |
|---|---|---|---|
| **outside** | · | · | · |
| **edge** | · | · | · |
| **inside** | · | · | · |

So every line is an event. A level line **stays**, an upright line **touches**, and a slanted line **crosses over**. This is *house*:

| Line | It says | Without it |
|---|---|---|
| outside before, edge now | something comes from outside | nothing of it is before |
| edge now, inside now | it goes in | it falls apart into two events |
| inside now, inside after | it stays there | *visit*: what comes in goes out again |
| inside now, edge after | it can get out again | *trap*: what comes in stays |

Nothing in it is about people, walls or a roof. A house is what you can stay in and leave.

The rules for shapes are rules for events as well:

- it's joined up, fills the grid and has 3 to 8 lines: it's *one* event, from before to after and from outside to inside
- no lines cross, and there are no closed loops: it never goes around in a circle
- at most three lines meet at a point, and at most two corners are sharp

A program finds every shape that follows them, 12,098 in all, and each says something different. 3,605 of them have a word or a bit of grammar. The other 8,493 are events too, but no word in the dictionary is for them. On the website you can draw lines and see what you get.

**Turn a glyph upside down**, and inside and outside trade places. In a sentence, that means that the word is about the other one: *see* becomes "is seen by". **In a mirror**, time runs backwards: *give* and *take*, *begin* and *end*, *make* and *break*, *hot* and *cold* are mirror images.

### Words from ideas

126 ideas are the beginning. I chose their lines by judgment, by asking what happens in each, and [`events.txt`](events.txt) has them with an explanation. All other words are made of these ideas, and there are two ways to write that.

**About 1,780 common words are one glyph.** It's made only of lines that its ideas have:

| Word | Ideas |
|---|---|
| window | house, light |
| night | dark, day |
| teacher | give, learn, someone |

Two or three ideas mostly have more lines than fit into one glyph, so some are left out. A program chooses which, so that the shape looks more like this word's ideas than like those of any other common word. That works for nine in ten.

**The other 6,800 words are a row of whole ideas**, after a sign that says how many. You can read these without ever having seen the word:

| Word | Glyphs |
|---|---|
| telescope | *joined-3*, *far*, *see*, *tool* |
| nightclub | *joined-3*, *dark*, *play*, *house* |

So the words that are used all the time are short and have to be learned, as in most languages, and the rare ones explain themselves.

What the lines say always follows from where they are. That an event is called *house* was a choice, and another one may fit it just as well.

**Can you guess the words?** Partly. A language model that had never seen Latis got the ideas with their lines, and then 120 words to guess:

| | Named in three tries | Picked from five |
|---|---|---|
| common words, from their one glyph | 9 of 40 | 37 of 40 |
| rare words, from their row of ideas | 16 of 40 | not tried |
| before, when every word was one glyph | 2 of 40 | 22 of 40 |

The numbers aren't quite comparable. The last reader was also told how to go about it: to think of the ideas that would describe each word, and compare their lines with the glyph. An earlier one without that advice got 5 of 40 and 22 of 40 on the common words of a draft. So the lines are enough to recognise a word if you know what it could be, but mostly not to name it out of nothing.

Every glyph is drawn to fill a square. Its outer lines lie flat along the sides, and slanted lines are cut off flat where they reach one.

The rules come from [accelerando-8192](https://github.com/gillverd/accelerando-8192), an alien alphabet for ordinary text. It doesn't state them, so they are worked out from its shapes: all 8,192 follow these rules, and none of the simpler shapes that the rules allow is missing. In accelerando they stand for pieces of English text.

### A sentence

A text is one big grid, filled from side to side. There's no space between glyphs, and an empty cell ends a sentence.

A sentence is always about two things, and at first those are *x* and *y*. Words follow, in almost any order, and each is about the first one, or upside down about the other. So "it sees the other, and the other is old" is two glyphs: *see*, and *old* upside down.

48 shapes are the same upside down. Inside and outside are alike in them, so they can't be about one thing or the other, and they are the grammar. 47 are used:

| Signs | They say |
|---|---|
| *another*, *another-y*, *another-both* | someone new is here |
| *back-to*, *back-to-y*, and a number | it's someone from before |
| *x-third*, *y-third*, *third-fourth* … | from here on, words are about these two. The third is what's around *x* |
| *x*, *y*, *in-x*, *nobody* … | only the next word is about this |
| *clause* | the other one is what the next claim says |
| *not*, *potential*, *predecessor* … | this holds for the next claim: not, can, before |
| *all-2*, *all-3*, *all-4* | the next two, three or four claims belong together |
| *is-it-so*, *do-this* | a question, a command |
| *joined-2*, *joined-3*, *joined-4* | the next two, three or four ideas are one word |

All of these stand in front. Many words need none, because every word has a usual shape: *man* is about one thing, *see* is about two, *want* is about someone and a clause, and *because* is about two clauses.

Digits are ideas after *number-of*: *without* is 0, *single* is 1, *different* is 2. The last digit is upside down, so you can see where the number ends.

A sentence takes 7.2 glyphs on average in the 2,618 test sentences of the translator, and an empty cell. Their words were all picked to be short, though. In 4,351 other sentences it's 8.1. When every word was one glyph, those took 7.7, so words that are easier to read cost about half a glyph.

## The atoms

There are eight, each with an opposite:

| Atom | Opposite | Takes | It says |
|---|---|---|---|
| x | y | nothing | the thing in question / the other thing |
| equal | distinct | two things | one is the other / isn't the other |
| union | disjoint | two things | they are one / not one |
| and | or | two things | both are so / at least one is |
| excess | deficit | one thing | more of it than usual / less |
| successor | predecessor | one thing | what comes after it / came before it |
| interior | exterior | one thing | what is within it / around it |
| potential | actual | one thing | the ways it could be / the way it is |

You can think of them as **points** (*x*, *y*), **lines** between two things, and **vectors** that lead away from one.

## Words

An atom comes before what it takes, and always takes the same number of things. So a row of atoms can only be read one way, without brackets.

| Word | Atoms | It says |
|---|---|---|
| old | excess predecessor x | a lot came before it |
| change | distinct x predecessor x | it isn't what it was |
| hear | equal interior x exterior y | what is in here is what the other gives off |
| fear | equal interior x potential disjoint interior x interior x | what is in here is that its insides could come apart |
| because | equal potential successor x actual y | everything that could come after it is that |

There are no nouns or verbs. In the captions, *x* is "it" and *y* is "the other". Turn the first atom around and you often get the opposite word: *old* and *young*, *learn* and *forget*, *because* and *although*.

**Not** isn't the opposite. *Not old* only says that nothing is so of "a lot came before it", and *young* says that little did. Something can be neither.

**Numbers** need no atoms of their own. *Nothing* is 0, *successor* adds one and *excess* doubles, so 5 is "successor excess excess successor nothing". Numbers count, and they say what things are made of. Water is an 8, a 1 and a 1, joined. A person has 23 kinds of chromosome and a chimp has 24, so *person* is *chimp* with one *predecessor* added.

**Sums** need no atoms of their own either, because on numbers an atom and its opposite undo each other:

| Atoms | On numbers |
|---|---|
| successor, predecessor | one more, one less |
| excess, deficit | twice, half |
| union, disjoint | plus, and how far apart they are |
| and, or | times, and how many times one goes into the other |

So "2 is equal to 1 plus 1" is `equal(2, union(1, 1))`, and [`compute.py`](compute.py) can tell that it's true. It also finds unknown numbers: "If 3 times x minus 4 is 11, what is x?" gives 5.

**Who is who** is told by numbers below zero, so nobody can be mistaken for a count. −2 is the first one in a text, −3 the next. And −1 is what is being said right now. That's all it takes for *I* (what gives it off), *you* (it will be in you), *here*, *now* and *this*.

**Given names** can be any idea. Parents could call their child *Brave* or *Old Wolf*. The sign *called* marks a name. Underneath it's four atoms that no word starts with, *equal x successor predecessor*: the last two undo each other, so they claim nothing.

| You type | It says |
|---|---|
| `old` | it is old |
| `called(x, old)` | someone called Old |
| `called(y, old)` | someone else called Old |

So someone called Old can be young without a contradiction. You only need the name once in a text, together with a number. After that the number is enough.

The translator does this too. *Billy Butcher met Rose* becomes `equal(x, -2) equal(y, -3) called(x, butcher) called(y, rose) meet`. A name that isn't a word, like *Ben*, is only a number. So is *Bill*, since a Bill isn't an invoice.

**Minds** hold that something is so. *Pain* is not that its insides are broken, but that *in here is that* they are. So a broken cup isn't in pain, and someone can be in pain without being broken.

## Sentences

A sentence is a few words side by side, all about the same *x* and *y*. `old slow` says that it's old and slow.

- **Brackets** make a word about something else: `cold(exterior x)` means it's cold around it, and `because(leave, fear)` means the leaving led to the fear. You only need them when you type. In the script, signs of grammar do that.
- **A number below zero says who** *x* or *y* is, until a new one comes.
- **Each sentence comes after the one before.** `find(predecessor x, predecessor y)` goes back in time.

How that compares with other languages, and with Sanskrit most of all, is in [`grammar.md`](grammar.md).

## The dictionary

The story needs 76 words. [`dictionary/`](dictionary) adds about 8,600 more, and 2,700 other names for them. They're made from each other, but never in a circle, so every one of them unfolds into atoms:

| Word | Made of | So it says |
|---|---|---|
| plant | absorb(x, light) | light is what will be inside it |
| seed | successor plant | it will be a plant |
| fruit | seed(interior x) | what's inside it is a seed |
| money | tool trade | it's what you trade with |
| bat | animal potential(fly dark hear) | it can fly in the dark, by hearing |
| gene | equal x interior interior alive | it is the core of something alive |

No two words mean the same, none contradicts itself, and none has more than 250 atoms.

**Can you guess them?** A language model that had never seen the dictionary got 100 definitions, each with the right word and its four closest neighbours. It got 85 right from the words, and 65 when it saw only atoms. After I fixed the words it missed, it got 89 right on 100 other words. On 100 of the 1,350 words that I added after that, it got 92. Luck would give 20.

Picking from five is easy, so later models had to name the word with nothing to choose from. On 800 random words, 47% came first and 65% were among three guesses. I then rewrote 900 of the 4,800 definitions, mostly ones that had been missed. New models, on the same 800 words, got 57% first and 76% in three. Of the misses that are left, many are close: *surplus* for *too much*, or *triumph* for *prevail*.

## The translator

[`translate.py`](translate.py) turns English into Latis:

![A few sentences, translated](translation.svg)

It works by rules, so it never makes anything up. Words that it doesn't know are left out, and it says so. To see how good it is, three language models that hadn't seen the tests each wrote 100 new sentences and judged the results: 242 of the 300 came out right, about four in five. The four rounds before that gave 241, 236, 226 and 249. Every round had new sentences and new judges, so a few points up or down mean little. Mistakes get fixed after each round, but the next one finds new ones: English has a great many of them.

It also says where it isn't sure, and why: a word with two meanings, an "it" that could be someone else, a word that left no trace. In that same round it noticed 32 of the 58 mistakes. It also doubted or reported 35 of the 242 good sentences. So a sentence without a warning was right about 89% of the time, and one with a warning was wrong nearly half of the time.

[`english.py`](english.py) reads the English, and `translate.py` says it in Latis. It can handle lists, questions, commands, quotes, and clauses such as "the bridge that the soldiers destroyed".

## Are the atoms the real building blocks?

They're *a* set, not *the* set. The word vectors of a neural network partly agree with the dictionary about which words belong together, but hardly because of the atoms. The measurements are in [`vectors/`](vectors/README.md).

## Contradictions

A program can check whether a text contradicts itself. No list of opposites is needed, because they're built into the atoms. Each sentence is one moment, so things can change from one to the next:

| Text | Verdict |
|---|---|
| young, then old | fine |
| young, then still the same and old | contradiction |
| because he left, she was cold, and she was hot | contradiction |

More examples are in [`grids-clashes.txt`](grids-clashes.txt).

## Proofs

That's enough to do mathematics. To prove something, say the opposite, and if that contradicts the axioms, it's proved. This is how people wrote proofs before there were symbols: in sentences.

A **foundation** is a file of axioms, and you can swap it. The atoms stay the same.

| Foundation | It says | Proved so far |
|---|---|---|
| [`sets.txt`](foundations/sets.txt) | everything is a set | there is only one empty set, nothing is inside itself, nothing holds everything (Russell) |
| [`peano.txt`](foundations/peano.txt) | everything is a number | 2 and 2 is 4, it and that is that and it, no number is its own next one |
| [`geometry.txt`](foundations/geometry.txt) | everything is a point, or a way from one to another | Pythagoras, Thales, and that the middles of any four sides make a parallelogram |

In set theory, *interior* is what a set holds, and *exterior* is the one thing around that. So "two sets with the same things inside are the same" becomes "it is what is around its insides". In Peano's arithmetic, *nothing* is 0 and *successor* is the next number. His first two axioms are also proved from sets, so one foundation can partly stand on the other. In geometry, *disjoint* is the way from one point to another, *union* is one way and then the other, and *and* multiplies two ways, which gives lengths and right angles.

![The axioms and theorems of geometry](foundations/geometry.svg)

What's missing is the axiom of replacement, Peano's induction proved from sets, and a geometry with lines that go on forever, areas and angles other than right ones. The program only checks proofs. Finding them is up to you. In a drawn theorem, the last word is what's proved, and the words before it are what's given.

### Duels

In the 16th century, mathematicians fought duels with problems, and wrote their methods as sentences and even poems. You can do that here. Read the theorems in [`duels/1/glyphs.svg`](duels/1/glyphs.svg), write your proofs in [`duels/1/proof.txt`](duels/1/proof.txt), and let the program judge:

```bash
./proofs.py duel 1
```

## The sound

Every glyph is two syllables: its upper half, which is the lines that touch the top row, and then its lower half. Turn a glyph over, and the syllables trade places. Mirror images sound alike: one has a voice where the other has none, like *p* and *b*. *House* is *chaboi*.

The consonant pairs are *p* / *b*, *t* / *d*, *k* / *g*, *s* / *z*, *f* / *v*, *ch* / *j*, *l* / *r* and *w* / *y*. The vowels are as in Italian, *ai* is as in *Thai* and *au* as in *Audi*. The 11 halves that are their own mirror image end in a weak vowel, *ë*, like the *a* in *sofa*. If two halves can be joined in more than one way, a weak syllable between them says which.

The first syllable of a glyph is stressed. A common word has two or three syllables, and one that is a row of ideas has more, up to 14.

[`sounds.py`](sounds.py) turns any sentence into sound, and the sound back into words. The website says everything aloud.

## The website

[`docs/`](docs) is a website where you can write in Latis, take any word apart and read the story. The translator runs in the browser, as the same Python code. To open it on your own computer, run `./run-website.command`, or double-click it on a Mac, and run `./website.py` after changing any words.

## Try it

You need Python 3.9 or newer, and nothing else.

```bash
./grids.py                      # check every word, every glyph and the story
./sounds.py say "old wolf"      # how words sound
./grids.py show fear            # take a word apart
./grids.py read excess predecessor x  # find out what a row of atoms says
./grids.py count 2026           # a number as atoms
./grids.py clash "young / stay old"   # look for a contradiction, "/" ends a sentence
./grids.py draw                 # draw the ideas and the story again
./compute.py 2 is equal to 1 plus 1   # is it true?
./compute.py "What is 2 plus 3?"      # work it out
./proofs.py                     # check every proof
./proofs.py peano either-way    # look at one theorem
./proofs.py draw                # draw the foundations
```

```bash
./dictionary.py                 # check the whole dictionary
./dictionary.py show teacher    # take a word apart
./dictionary.py uses light      # find the words that are made from it
./translate.py "She heard the dog."   # translate
./translate.py text.txt         # translate a file
./translate.py draw text.txt    # translate a file and draw it
./translate.py test             # try all the test sentences
```

To add a word, put a line in one of the files in `dictionary/`, such as `seed = successor plant`, give it ideas in `spelling.txt`, such as `seed = begin plant`, and run `./translate.py arrange`, which finds lines for it if it's a common word, and `./dictionary.py`. To change the core, put a line in `grids.txt`, such as `old = excess predecessor x : a lot came before it`. To write a text, change `grids-story.txt`. Then run `./grids.py`.

## What it can't do yet

- **Many words fit a little too much.** *Hear* also fits seeing, and *pain* fits an alarm that says something is broken. [`grids-check.md`](grids-check.md) goes through all of them.
- **It only finds some contradictions.** The atoms show what's the opposite of what. That a cat isn't a stone, and that nothing is empty and full, stands in `contradictions.txt`, and that list is short. The translator takes sentences in the present to be about one moment, until something happens in them.
- **It has no senses.** *Red* can only be measured. What red looks like has no atoms.
- **It can't say what is being counted.** *Dog* is 39 kinds of something in the core of its cells, but a chicken has 39 too.
- **The big dictionary is coarse.** When it was last measured, before 1,500 definitions were rewritten, about one in four wasn't enough to guess the word, even in three tries. Longer ones would help, but a basic word such as *sea* or *hand* is inside so many others that making it longer makes hundreds of others longer too. *Art* is something beautiful that was imagined and made, and so is a garden.
- **The translator gets lost** in long sentences, with four people at once, and in words with two meanings. It says what it left out, and often where it could have misread something, but not always.
- **"Neither true nor false" is a contradiction.** *True* and *false* leave no room between them.
- **You have to learn the glyphs.** The lines say what kind of event a word is, but many events are alike. *Fire* and *light* could both have been something else.
- **There's little room left for grammar.** 47 of the 48 shapes that are the same upside down are taken.
- **Nobody has read or heard it yet but a program.** The sounds were chosen to be easy to tell apart, but no one has tried to learn them.

## Files

| File | What's in it |
|---|---|
| `events.txt` | the ideas and the grammar, and which lines each one has |
| `spelling.txt` | the ideas of every word, and the lines of the common ones |
| `common.txt` | everyday words that are one glyph, besides those in the test sentences |
| `grids.txt` | the atoms and the core words |
| `sounds.py` | how words sound, and the voice for the website |
| `grids-story.txt` | the story, with English |
| `grids-clashes.txt` | short texts and proofs, with the verdict they should get |
| `grids.py` | the tool |
| `dictionary/`, `dictionary.py` | the big dictionary, and the tool for it |
| `ideas.txt`, `ideas.py` | a draft of 60 ideas between the atoms and the words, and a tool that says words with them |
| `translate.py`, `translate-tests.txt` | the translator, and about 2,500 sentences with what they should become |
| `contradictions.py`, `contradictions.txt` | what finds that a text says something and its opposite, and the opposites that the atoms don't show |
| `agreement.py` | what finds English verbs that don't go with who they're about, such as "you am" |
| `doubt.py`, `doubts.txt`, `rewordings.txt` | what says where the translator could be wrong, the words with two meanings, and the usual rewordings |
| `families.txt` | the rules that make *washable* from *wash* |
| `english.py`, `english.txt` | what reads the English, and what kind of word each English word is |
| `idioms.txt` | English phrases that don't mean what their words say, in plain words |
| `grammar.md` | the grammar, next to other languages |
| `vectors/` | the comparison with a neural network's word vectors |
| `docs/`, `website.py`, `run-website.command` | the website, and what fills it with the words |
| `foundations/` | axioms and theorems, one file for each foundation |
| `duels/` | theorems to prove yourself |
| `proofs.py` | the proof checker, and the judge in a duel |
| `grids.svg`, `grids-story.svg`, `translation.svg` | the drawings |
| `grids-check.md` | what else each word could mean |
| `AGENTS.md` | the rules that anything working on Latis has to follow |

## The first version

Before this, Latis was an array of integers. A word was a product of primes, one symbol joined the words, and a program could check a text for contradictions. It has 124 words and still works, with Python 3.10 or newer. `tests.py` checks both versions:

```bash
./lang.py show dog             # take a word apart
./lang.py write "big mountain" # words to an array
./lang.py compile story.txt    # look for mistakes and contradictions
./tests.py                     # check that nothing broke
```

| File | What's in it |
|---|---|
| `particles.txt`, `words.txt`, `names.txt` | its ideas, words and names |
| `sentences.txt`, `hard.txt`, `story.txt` | its texts |
| `atoms.txt`, `lines.txt` | what its ideas are made of, and how they're drawn |
| `lang.py`, `atoms.py`, `script.py`, `tests.py` | its tools |
| `lines.svg`, `story.svg` | its drawings |
| `compare.md` | its two grammars, side by side |
