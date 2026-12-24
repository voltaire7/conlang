# Latis

Latis is a constructed language where a glyph is a compass. In its centre is the thing itself, and every line is a step from there: around it, inside it, before it, after it. It's dense, about nine glyphs for every ten English words, and still built from pieces that mean something.

This is a whole story, *The machine in the house*, and then some examples:

![The machine in the house, written in Latis](pictures/texts.svg)

It has two layers. The **glyphs** are what you read and write. They're vague unless you write more. The **atoms** are underneath: eight tiny ideas and their opposites, which say exactly what each word means, so that a program can reason with it. It's an experiment, and everything here can still change.

## The glyphs

Every glyph is a few lines on a grid of 3 by 3 points. Each line is one step, and only its direction counts:

| | | |
|---|---|---|
| ↖ really is | ↑ around | ↗ more |
| ← before | **it** | → after |
| ↙ less | ↓ inside | ↘ could be |

Every path starts at the centre, and steps add up. This is *house*:

| Path | It says |
|---|---|
| around, before | around it, and before that: where you come from |
| inside, really is | inside it is what really is |
| after, around | after it, you're around it again |

Nothing in it is about people, walls or a roof.

**Half a turn makes the opposite**, because it turns every step around. *Hot* and *cold*, *day* and *night*, *begin* and *end*, *friend* and *stranger* are the same glyph, turned. 50 signs are made that way, and no other two signs are allowed to be each other's half turn.

The other rules for shapes:

- it's joined up, goes through the centre and touches all four sides
- it has 3 to 8 lines, none of them cross, and there are no closed loops
- at most three lines meet at a point, and at most two corners are sharp
- two signs differ in at least two lines

11,278 shapes follow the first three, and 911 of them are signs. The others can be read too, but nothing in the dictionary is called that. On the website you can draw one and see what it says.

All signs are in [`words/glyphs.txt`](words/glyphs.txt), and [drawn here](pictures/glyphs.svg). Language models described each word by hand, mostly a few ways each. A program then chose among those descriptions, or changed one a little, so that no two signs look alike.

The rules come from [accelerando-8192](https://github.com/gillverd/accelerando-8192), an alien alphabet for ordinary text, except that a glyph has to go through the centre. In accelerando the shapes stand for pieces of English text.

### Words

**863 common words have a sign of their own.** Those you have to learn.

**The other 7,574 are phrases** of two to four signs. Each one narrows the ones after it, and the last one says what it is:

| Word | Signs |
|---|---|
| telescope | *far see tool* |
| volcano | *fire mountain* |
| defendant | *court maybe guilty someone* |
| triangle | *three corner shape* |

### A sentence

A sentence is a chain, and every sign holds on to its neighbours:

| Latis | It says |
|---|---|
| dog bite man | the dog bites the man |
| woman fear dog bite man | the dog that the woman fears bites the man |
| machine know man must dead | the machine knows that the man has to die |
| man in→ house | a man in a house |
| house ←in man old | the man in the house is old |
| man bite by | the man was bitten, by whoever |

What happens stands between who does it and what it's done to. What stands before a thing narrows it (*old man*), and what stands after it says something about it (*man old*). A thing in the middle belongs to both sides. So there are no brackets, no colons and nothing else that only holds a sentence together.

**There are no kinds of words.** Every sign names a thing or a happening: *movement* is also *to move*, and *sun* is also *sunny*. So *stone movement* is "the stone moves" or its movement, and *man movement stone* is "the man moves the stone".

Whatever you leave out stays open: when it is, how many there are, who does it. The more you write, the more exact it gets. [`guide/grammar.md`](guide/grammar.md) teaches all of it.

A text is one big grid, filled from side to side. There's no space between glyphs, and an empty cell ends a sentence.

### Can you read it without learning it?

Partly. Language models that had never seen Latis were tested, not people:

| | Right |
|---|---|
| a common word from its lines, one of five | 101 of 200 (luck would be 40) |
| a rare word from its phrase, with nothing to choose from | 68 of 100, and 20 more were a close synonym or the second guess |
| whole sentences, written with the names of the signs, after a short explanation of the grammar | 61 or 62 of 80 kept their whole meaning, depending on the judge |

So the lines are a hint and not a definition. In the version before this one, common words had glyphs whose lines were left over from other words, and only 27% were picked from five.

The phrases were judged by the AI that built this version, so that number is softer than the others. All tests were made before words like *move* and *movement* became one sign.

**The chain is shorter, and a little harder to read.** Before it, Latis had a colon between who and what, and brackets around everything that belongs together. On the same 80 sentences:

| | Signs | Whole meaning kept |
|---|---|---|
| with colons and brackets | 1,298 | 64 or 65 |
| the chain | 1,037 | 61 or 62 |
| no order at all, on 80 other sentences | | 53 to 61, against 67 for the chain |

If it can be read both ways, like *dog bite man*, order is what saves it: the chain got 16 of 16 such sentences, and no order at all got 2 to 4. That's why the order stays.

What readers found hardest is where a rare word made of several signs ends. *I'm sorry about the noise* and *we were about to eat when the phone rang* still go wrong. *More* is too vague for *very* and *too*.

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

### Words in atoms

An atom comes before what it takes, and always takes the same number of things. So a row of atoms can only be read one way, without brackets.

| Word | Atoms | It says |
|---|---|---|
| old | excess predecessor x | a lot came before it |
| change | distinct x predecessor x | it isn't what it was |
| hear | equal interior x exterior y | what is in here is what the other gives off |
| fear | equal interior x potential disjoint interior x interior x | what is in here is that its insides could come apart |
| because | equal potential successor x actual y | everything that could come after it is that |

There are no nouns or verbs here either. *x* is "it" and *y* is "the other". Turn the first atom around and you often get the opposite word: *old* and *young*, *learn* and *forget*, *because* and *although*.

**Not** isn't the opposite. *Not old* only says that nothing is so of "a lot came before it", and *young* says that little did. Something can be neither.

**Numbers** need no atoms of their own. *Nothing* is 0, *successor* adds one and *excess* doubles, so 5 is "successor excess excess successor nothing". Numbers count, and they say what things are made of. Water is an 8, a 1 and a 1, joined. A person has 23 kinds of chromosome and a chimp has 24, so *person* is *chimp* with one *predecessor* added.

**Sums** need no atoms of their own either, because on numbers an atom and its opposite undo each other:

| Atoms | On numbers |
|---|---|
| successor, predecessor | one more, one less |
| excess, deficit | twice, half |
| union, disjoint | plus, and how far apart they are |
| and, or | times, and how many times one goes into the other |

So "2 is equal to 1 plus 1" is `equal(2, union(1, 1))`, and [`tools/compute.py`](tools/compute.py) can tell that it's true. It also finds unknown numbers: "If 3 times x minus 4 is 11, what is x?" gives 5.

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

### Sentences in atoms

Here a sentence is a few words side by side, all about the same *x* and *y*. `old slow` says that it's old and slow.

- **Brackets** make a word about something else: `cold(exterior x)` means it's cold around it, and `because(leave, fear)` means the leaving led to the fear.
- **A number below zero says who** *x* or *y* is, until a new one comes.
- **Each sentence comes after the one before.** `find(predecessor x, predecessor y)` goes back in time.

How that compares with other languages, and with Sanskrit most of all, is in [`guide/exact.md`](guide/exact.md).

## The dictionary

The story needs 76 words. [`words/dictionary/`](words/dictionary) adds about 8,500 more, and 2,800 other names for them. They're made from each other, but never in a circle, so every one of them unfolds into atoms:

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

[`tools/translate.py`](tools/translate.py) turns English into Latis. It reads the English as a tree, and writes that twice: [`tools/say.py`](tools/say.py) as glyphs, and `translate.py` in atoms.

![A few sentences, translated](pictures/translation.svg)

It works by rules, so it never makes anything up. Words that it doesn't know are left out, and it says so. To see how good it is, three language models that hadn't seen the tests each wrote 100 new sentences and judged the exact meaning: 242 of the 300 came out right, about four in five. The four rounds before that gave 241, 236, 226 and 249. Every round had new sentences and new judges, so a few points up or down mean little. Mistakes get fixed after each round, but the next one finds new ones: English has a great many of them.

It also says where it isn't sure, and why: a word with two meanings, an "it" that could be someone else, a word that left no trace. In that same round it noticed 32 of the 58 mistakes. It also doubted or reported 35 of the 242 good sentences. So a sentence without a warning was right about 89% of the time, and one with a warning was wrong nearly half of the time.

[`tools/english.py`](tools/english.py) reads the English. It can handle lists, questions, commands, quotes, and clauses such as "the bridge that the soldiers destroyed".

## Are the atoms the real building blocks?

They're *a* set, not *the* set. The word vectors of a neural network partly agree with the dictionary about which words belong together, but hardly because of the atoms. The measurements are in [`vectors/`](vectors/README.md).

## Contradictions

A program can check whether a text contradicts itself. There is no list of opposites. It has two ways to find them:

- **From the definitions.** Nothing can be two words at once if one is made of what the other has none of. *Dark* is little *light*, *black* is without *light*, and *safe* is little of what could be bad. The dead man can't work, because more comes after work, and hardly anything after death. A bird isn't a dog, because it doesn't drink its mother's milk. In the core of a knife nothing is written, so it isn't alive, and there can't be a self in it, so it wants nothing. A noun only says what's usual, so a slow horse and a brown banana are fine.
- **From the glyphs.** A glyph turned by half is always the opposite, whether it's a word or not. So this also works for the 10,000 shapes without a word:

```
tools/contradictions.py "The invisible man is visible."
tools/contradictions.py read "house old / house young"
tools/contradictions.py read "house [B>O>I I>A] / house [A>I>O O>B]"
```

In the atoms, each sentence is one moment, so things can change from one to the next:

| Text | Verdict |
|---|---|
| young, then old | fine |
| young, then still the same and old | contradiction |
| because he left, she was cold, and she was hot | contradiction |

More examples are in [`texts/grids-clashes.txt`](texts/grids-clashes.txt).

## Proofs

That's enough to do mathematics. To prove something, say the opposite, and if that contradicts the axioms, it's proved. This is how people wrote proofs before there were symbols: in sentences.

A **foundation** is a file of axioms, and you can swap it. The atoms stay the same.

| Foundation | It says | Proved so far |
|---|---|---|
| [`proofs/foundations/sets.txt`](proofs/foundations/sets.txt) | everything is a set | there is only one empty set, nothing is inside itself, nothing holds everything (Russell) |
| [`proofs/foundations/peano.txt`](proofs/foundations/peano.txt) | everything is a number | 2 and 2 is 4, it and that is that and it, no number is its own next one |
| [`proofs/foundations/geometry.txt`](proofs/foundations/geometry.txt) | everything is a point, or a way from one to another | Pythagoras, Thales, and that the middles of any four sides make a parallelogram |

In set theory, *interior* is what a set holds, and *exterior* is the one thing around that. So "two sets with the same things inside are the same" becomes "it is what is around its insides". In Peano's arithmetic, *nothing* is 0 and *successor* is the next number. His first two axioms are also proved from sets, so one foundation can partly stand on the other. In geometry, *disjoint* is the way from one point to another, *union* is one way and then the other, and *and* multiplies two ways, which gives lengths and right angles.

![The axioms and theorems of geometry](proofs/foundations/geometry.svg)

What's missing is the axiom of replacement, Peano's induction proved from sets, and a geometry with lines that go on forever, areas and angles other than right ones. The program only checks proofs. Finding them is up to you. In the drawings, each atom is the sign for the word that's closest to it, such as *same* for `equal`. The last claim is what's proved, and the ones before it are what's given.

### Duels

In the 16th century, mathematicians fought duels with problems, and wrote their methods as sentences and even poems. You can do that here. Read the theorems in [`proofs/duels/1/glyphs.svg`](proofs/duels/1/glyphs.svg), write your proofs in [`proofs/duels/1/proof.txt`](proofs/duels/1/proof.txt), and let the program judge:

```bash
tools/proofs.py duel 1
```

## The sound

Every glyph is two syllables: its upper half, which is the lines that touch the top row, and then its lower half. After half a turn, the syllables trade places, and one that had a voice loses it: *hot* is *gavu* and *cold* is *fuka*. So opposites sound related.

The consonant pairs are *p* / *b*, *t* / *d*, *k* / *g*, *s* / *z*, *f* / *v*, *ch* / *j*, *l* / *r* and *w* / *y*. The vowels are as in Italian, *ai* is as in *Thai* and *au* as in *Audi*. The 11 halves that are their own mirror image end in a weak vowel, *ë*, like the *a* in *sofa*. If two halves can be joined in more than one way, a weak syllable between them says which. That happens in 1 of 9 signs.

The first syllable of a glyph is stressed.

[`tools/sounds.py`](tools/sounds.py) turns any sentence into sound, and the sound back into signs. The website says everything aloud.

## The website

[`docs/`](docs) is a website where you can write in Latis, take any word apart and read the story. The translator runs in the browser, as the same Python code. To open it on your own computer, run `./run-website.command`, or double-click it on a Mac, and run `tools/website.py` after changing any words.

## Try it

You need Python 3.9 or newer, and nothing else.

```bash
tools/glyphs.py                     # check every sign and phrase
tools/glyphs.py show cold           # what its lines say
tools/glyphs.py try "B>O I>A"       # is this shape free for a new sign?
tools/glyphs.py read "man dead in> morning"   # what each sign does
tools/glyphs.py draw                # draw the signs and the texts again
tools/sounds.py say "old man see sea"         # how it sounds
```

```bash
tools/grids.py                      # check the atoms
tools/grids.py show fear            # take a word apart
tools/grids.py read excess predecessor x  # find out what a row of atoms says
tools/grids.py count 2026           # a number as atoms
tools/grids.py clash "young / stay old"   # look for a contradiction, "/" ends a sentence
tools/compute.py 2 is equal to 1 plus 1   # is it true?
tools/compute.py "What is 2 plus 3?"      # work it out
tools/proofs.py                     # check every proof
tools/proofs.py peano either-way    # look at one theorem
tools/proofs.py draw                # draw the foundations
```

```bash
tools/dictionary.py                 # check the whole dictionary
tools/dictionary.py show teacher    # take a word apart
tools/dictionary.py uses light      # find the words that are made from it
tools/translate.py "She heard the dog."   # translate
tools/translate.py exact "She heard the dog."   # and say when
tools/translate.py text.txt         # translate a file
tools/translate.py draw text.txt    # translate a file and draw it
tools/translate.py test             # try all the test sentences
```

To add a word, put a line in one of the files in `words/dictionary/`, such as `telescope = tool(x, see) far(x, y)`, and one in `words/phrases.txt`, such as `telescope = far see tool`, or one in `words/glyphs.txt` if it's common enough for a sign of its own. A bare word in a definition says that it *is* that, so a thing that it's only about gets a `(y)`: `foreign = far country` would make a foreign coin a country. To change the core, put a line in `words/grids.txt`, such as `old = excess predecessor x : a lot came before it`. Then run `tools/glyphs.py`, `tools/dictionary.py` and `tools/website.py`. To write a text, change `texts/texts.txt`.

## What it can't do yet

- **Many words fit a little too much.** *Hear* also fits seeing, and *pain* fits an alarm that says something is broken. [`guide/grids-check.md`](guide/grids-check.md) goes through all of them.
- **It only finds some contradictions**, those that the definitions say. A teacher can still be a horse, because *someone* is whatever has a self, and Latis doesn't say that this takes a human. It also takes everything literally, so it objects to *The car eats money*, *The flower wants sun* and *The friend is a stranger*. In glyphs, it only compares short sentences that are alike. The translator takes sentences in the present to be about one moment, until something happens in them.
- **It has no senses.** *Red* can only be measured. What red looks like has no atoms.
- **It can't say what is being counted.** *Dog* is 39 kinds of something in the core of its cells, but a chicken has 39 too.
- **The big dictionary is coarse.** When it was last measured, before 1,500 definitions were rewritten, about one in four wasn't enough to guess the word, even in three tries. Longer ones would help, but a basic word such as *sea* or *hand* is inside so many others that making it longer makes hundreds of others longer too. *Art* is something beautiful that was imagined and made, and so is a garden.
- **The translator gets lost** in long sentences, with four people at once, and in words with two meanings. It says what it left out, and often where it could have misread something, but not always.
- **"Neither true nor false" is a contradiction.** *True* and *false* leave no room between them.
- **You have to learn the glyphs.** The lines say what kind of thing a word is, but many things are alike. Half of the common words can't be picked from five by their lines.
- **It's vague.** That's on purpose, but *man sleep* can be a sleeping man or a man's sleep, and *in→ two hour* can be within them or after them. You can always write more. The translator doesn't always know when it should.
- **The two layers don't share their pieces.** The eight directions are close to eight of the sixteen atoms, but a glyph is only a hint of what its atoms say. They were too different to draw one with the other.
- **No person has read or heard it yet.** All readers so far were language models.

## Files

| Folder | What's in it |
|---|---|
| [`words/`](words) | the language: every sign (`glyphs.txt`), every other word as a few signs (`phrases.txt`), the atoms and the core words (`grids.txt`), the big dictionary (`dictionary/`), the rules that make *washable* from *wash* (`families.txt`), and a draft of 60 ideas between the atoms and the words (`ideas.txt`) |
| [`texts/`](texts) | the story and the examples (`texts.txt`), a story in atoms, and short texts with the verdict they should get |
| [`guide/`](guide) | the grammar, how text looks, how the exact meaning works next to other languages, and what else each word could mean |
| [`tools/`](tools) | every program, see below |
| [`english/`](english) | what the translator knows about English: kinds of words, idioms, words with two meanings, usual rewordings, and 2,618 test sentences |
| [`proofs/`](proofs) | the axioms and theorems (`foundations/`), and theorems to prove yourself (`duels/`) |
| [`pictures/`](pictures) | the drawings |
| [`docs/`](docs) | the website. GitHub only shows a website from a folder with this name |
| [`vectors/`](vectors) | the comparison with a neural network's word vectors |
| [`first-version/`](first-version) | Latis before this |

Only three files are outside: this one, `AGENTS.md` with the rules that anything working on Latis has to follow, and `run-website.command`, which opens the website when you double-click it.

| Tool | What it does |
|---|---|
| `glyphs.py` | has the rules for shapes and the compass, and draws and checks it all |
| `sounds.py` | says how signs sound, and makes the voice for the website |
| `grids.py`, `dictionary.py`, `ideas.py` | are for atoms, the big dictionary and the draft of ideas |
| `translate.py`, `english.py`, `say.py` | translate, read the English, and write the signs |
| `contradictions.py` | finds that a text says something and its opposite, in English or in glyphs |
| `agreement.py` | finds English verbs that don't go with who they're about, such as "you am" |
| `doubt.py` | says where the translator could be wrong |
| `proofs.py`, `compute.py` | check proofs, judge a duel, and work out sums |
| `website.py` | fills the website with the words |
| `tests.py` | checks that nothing broke |

## The first version

Before this, Latis was an array of integers. A word was a product of primes, one symbol joined the words, and a program could check a text for contradictions. It has 124 words and still works, with Python 3.10 or newer. It's all in [`first-version/`](first-version), and `tools/tests.py` checks both versions:

```bash
first-version/lang.py show dog             # take a word apart
first-version/lang.py write "big mountain" # words to an array
first-version/lang.py compile first-version/story.txt    # look for mistakes and contradictions
tools/tests.py                             # check that nothing broke
```

| File | What's in it |
|---|---|
| `particles.txt`, `words.txt`, `names.txt` | its ideas, words and names |
| `sentences.txt`, `hard.txt`, `story.txt` | its texts |
| `atoms.txt`, `lines.txt` | what its ideas are made of, and how they're drawn |
| `lang.py`, `atoms.py`, `script.py` | its tools |
| `lines.svg`, `story.svg` | its drawings |
| `compare.md` | its two grammars, side by side |
