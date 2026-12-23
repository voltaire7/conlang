# Latis

Latis is a constructed language where the meaning of a word is inside the word itself. A glyph holds up to two building blocks, one above the other: *house* over *light* is a window. So it's dense, about nine glyphs for a sentence, and you can still read what's in them.

This is a whole story, *Rex and the snow*:

![Rex and the snow, written in Latis](grids-story.svg)

It has two layers. The **blocks** are what you read and write: 153 ideas and bits of grammar. The **atoms** are underneath: eight tiny ideas and their opposites, which say exactly what each word means, so that a program can reason with it. It's an experiment, and everything here can still change.

## The script

![Every building block](grids.svg)

A glyph is a few lines on a grid of 3 by 3 points. The lines that touch the top row are one block. The lines that touch the bottom row are another, upside down. Partners are mirror images: turn *good* around and it's *bad*, and the same goes for *hot* and *cold* or *give* and *take*.

| Word | Blocks |
|---|---|
| window | house, light |
| night | dark, day |
| cry | pain, water |
| telescope | far, see, tool |
| hospital | pain, house |

The last block often says what kind of thing it is. Between two halves there can be up to two lines along the middle that hold them together. If there are more than needed, they add *by* or *around* to the end of the word, which are explained below.

A word of one or two blocks usually fits into one glyph. In a longer word, each block before the last two gets a glyph of its own, with one of two shapes that mean nothing at the top. A few pairs of halves don't fit together, and then the last glyph holds only one block. A dictionary word takes 2.1 glyphs on average.

No glyph is drawn by hand. A program finds every shape that follows these rules, 12,098 in all:

- it's joined up, fills the grid and has 3 to 8 lines
- no lines cross, and there are no closed loops
- at most three lines meet at a point, and at most two corners are sharp

They have 155 different halves. The program puts those in a fixed order, and [`blocks.txt`](blocks.txt) says which block has which place. The places were chosen by a program too, so that blocks that often stand together fit into one glyph. 11,807 of the shapes mean something. The other 291 have one of the two silent halves where it isn't needed.

Every glyph is drawn to fill a square. Its outer lines lie flat along the sides, and slanted lines are cut off flat where they reach one.

The rules come from [accelerando-8192](https://github.com/gillverd/accelerando-8192), an alien alphabet for ordinary text. It doesn't state them, so they are worked out from its shapes: all 8,192 follow these rules, and none of the simpler shapes that the rules allow is missing. In accelerando they stand for pieces of English text.

### Grammar in the lines

A text is one big grid, filled from side to side. Words have no space between them, and an empty cell ends a sentence. There's nothing else on the page: grammar is written in blocks too, joined to the word it belongs to.

You can still see where a word ends. Its last glyph has a block at the top, and in all the glyphs before it, the top is empty:

| Word | Blocks | Glyphs |
|---|---|---|
| window | house, light | *house* over *light* |
| telescope | far, see, tool | nothing over *far*, then *see* over *tool* |

Many words need none, because every word has a usual shape. *Man* is about one thing, *see* is about two, *want* is about someone and a clause, and *because* is about two clauses. Only what differs from that is written:

| In front of the word | It says |
|---|---|
| one pointer, such as *-3* or *x-around* | the word is about that |
| two pointers | that's the first one, and that's the other one |
| *clause*, *nobody* | the other one is the next claim, or nobody said who |
| *not*, *potential*, *predecessor* … | this holds for the whole claim: not, can, before |
| *and* | the next two claims belong together |
| *is-it-so*, *do-this* | a question, a command |

| After the word | It says |
|---|---|
| *by* | the word is about the other one: *old by* says that the other one is old, and *see by* is "is seen by" |
| *around* | it's about something around the first one, often a third thing |

A word with only pointers says who is who: the glyph *-2* over *-3* starts a sentence about the first and the second one in the text.

A sentence takes about nine glyphs and the empty cell after it, so ten cells. Before, when a glyph held atoms, it took 20 glyphs and 23 cells.

**Can you guess the words?** A language model that had never seen Latis got the list of blocks and the spelling of 100 words, and three guesses for each. It named 32 of 50 common words and 24 of 50 rare ones. Others were close, such as *buy* for *sell* or *mirror* for *reflection*. I compared the guesses with the words myself.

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

**Given names** can be any idea. Parents could call their child *Brave* or *Old Wolf*. The block *called* marks a name. Underneath it's four atoms that no word starts with, *equal x successor predecessor*: the last two undo each other, so they claim nothing.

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

- **Brackets** make a word about something else: `cold(exterior x)` means it's cold around it, and `because(leave, fear)` means the leaving led to the fear. You only need them when you type. In the script, blocks do that.
- **A number below zero says who** *x* or *y* is, until a new one comes.
- **Each sentence comes after the one before.** `find(predecessor x, predecessor y)` goes back in time.

How that compares with other languages, and with Sanskrit most of all, is in [`grammar.md`](grammar.md).

## The dictionary

The story needs 76 words. [`dictionary/`](dictionary) adds about 5,000 more, and 1,700 other names for them. They're made from each other, but never in a circle, so every one of them unfolds into atoms:

| Word | Made of | So it says |
|---|---|---|
| plant | absorb(x, light) | light is what will be inside it |
| seed | successor plant | it will be a plant |
| fruit | seed(interior x) | what's inside it is a seed |
| money | tool trade | it's what you trade with |
| bat | animal potential(fly dark hear) | it can fly in the dark, by hearing |
| gene | equal x interior interior alive | it is the core of something alive |

No two words mean the same, none contradicts itself, and none has more than 60 atoms.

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

Every block is one syllable, and the shape says which. Mirror images sound alike: one has a voice where the other has none, like *p* and *b*. So *good* is *si* and *bad* is *zi*, *hot* is *doi* and *cold* is *toi*. A window, *house* and *light*, is *sakoi*.

The consonant pairs are *p* / *b*, *t* / *d*, *k* / *g*, *s* / *z*, *f* / *v*, *ch* / *j*, *l* / *r* and *w* / *y*. The vowels are as in Italian, *ai* is as in *Thai* and *au* as in *Audi*. The nine blocks that have no partner end in a weak vowel, *ë*, like the *a* in *sofa*. Halves that mean nothing are silent.

The first block of a word is stressed. A dictionary word has 2.7 syllables on average, and 5 at most.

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
./grids.py draw                 # draw the blocks and the story again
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

To add a word, put a line in one of the files in `dictionary/`, such as `seed = successor plant`, give it blocks in `spelling.txt`, such as `seed = begin plant`, and run `./dictionary.py`. To change the core, put a line in `grids.txt`, such as `old = excess predecessor x : a lot came before it`. To write a text, change `grids-story.txt`. Then run `./grids.py`.

## What it can't do yet

- **Many words fit a little too much.** *Hear* also fits seeing, and *pain* fits an alarm that says something is broken. [`grids-check.md`](grids-check.md) goes through all of them.
- **It only finds some contradictions.** It knows what's the opposite of what, but it doesn't know that a cat isn't a stone.
- **It has no senses.** *Red* can only be measured. What red looks like has no atoms.
- **It can't say what is being counted.** *Dog* is 39 kinds of something in the core of its cells, but a chicken has 39 too.
- **The big dictionary is coarse.** About one definition in four isn't enough to guess the word, even in three tries. Longer ones would help, but a basic word such as *sea* or *hand* is inside so many others that making it longer takes some of them past 60 atoms. *Art* is something beautiful that was imagined and made, and so is a garden.
- **The translator gets lost** in long sentences, with four people at once, and in words with two meanings. It says what it left out, and often where it could have misread something, but not always.
- **"Neither true nor false" is a contradiction.** *True* and *false* leave no room between them.
- **There's no room for more blocks.** 153 of the 155 halves are taken, and the other two have to stay silent.
- **You have to learn the blocks.** They're simple shapes, but a hand and a head don't look like one. And a spelling is a hint: *fire* and *light* could be many things.
- **Nobody has read or heard it yet but a program.** The sounds were chosen to be easy to tell apart, but no one has tried to learn them.

## Files

| File | What's in it |
|---|---|
| `blocks.txt` | the building blocks, and which half of a glyph each one is |
| `spelling.txt` | the blocks of every word |
| `grids.txt` | the atoms and the core words |
| `sounds.py` | how words sound, and the voice for the website |
| `grids-story.txt` | the story, with English |
| `grids-clashes.txt` | short texts and proofs, with the verdict they should get |
| `grids.py` | the tool |
| `dictionary/`, `dictionary.py` | the big dictionary, and the tool for it |
| `ideas.txt`, `ideas.py` | a draft of 60 ideas between the atoms and the words, and a tool that says words with them |
| `translate.py`, `translate-tests.txt` | the translator, and about 2,500 sentences with what they should become |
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
