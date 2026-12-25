# Latis

Latis is a constructed language in which a glyph is drawn from what its word means. *Take* means "take", and its lines show what taking is: one side loses what the other gains. You can learn the glyphs by heart, as in Chinese, and understand their lines when you know more about the world. The word stays the same, and you only see further into it.

| Latis | It means | How its lines put it |
|---|---|---|
| *dog eat meat* | The dog eats the meat. | What the meat loses, the dog gains. |
| *fire burn wood* | The fire burns the wood. | The fire runs on the wood, and runs down when that's gone. |
| *man dead* | The man is dead. | The man is gone. |
| *snow melt* | The snow melts. | The snow fades: the less there is, the slower it goes. |

These are two stories and some examples:

![The house by the sea, written in Latis](pictures/texts.svg)

It's an experiment, and everything here can still change, except for the seven rules in [`AGENTS.md`](AGENTS.md).

## The glyphs

Every glyph is a few lines on a grid of 3 by 3 points:

- it's joined up and touches all four sides
- it has 3 to 8 lines, none of them cross, and there are no closed loops
- at most three lines meet at a point, and at most two corners are sharp

These are the rules of [accelerando-8192](https://github.com/gillverd/accelerando-8192), an alien alphabet for ordinary text. They allow 12,098 shapes, and 908 of them are signs of Latis. Two signs always differ in at least two lines.

All signs are in [`words/glyphs.txt`](words/glyphs.txt), and [drawn here](pictures/glyphs.svg).

### The lines are laws

Every line carries an amount, and four rules say how the amounts depend on each other:

1. **At a corner or the centre, all lines carry the same amount.**
2. **At the middle of a side, the amounts add to zero.**
3. **Up a slanted line, an amount becomes its change:** how fast it's growing or shrinking.
4. **Between two glyphs it's the same.** At the bottom is how much there is, and at the top is how that is changing. The middle points of two neighbours don't meet.

So a glyph is an equation about what stands on its left and on its right. With *x* on the left, *y* on the right and *dx* for how *x* is changing, these are some of them:

| Sign | Law | It says |
|---|---|---|
| *take* | dx = y, dy = -y | What the right one loses, the left one gains. |
| *hunt* | dx = x + y, dy = -x - y | The more there is of both, the more the left one takes from the right one. |
| *near* | dx = -x + y, dy = x - y | It flows between them until both have the same. |
| *not* | dx = 0, dy = 0 | Nothing gets through, so nothing changes on either side. |
| *grow* | dx = x | The left one grows, faster and faster. |
| *go* | ddx = 0 | The left one keeps moving at the same pace. |
| *dog* | y = 1/(d+1) x | It lives on what comes in, and runs down without it. |
| *house* | y = 1/d x | What comes in piles up. |
| *two* | y = 1/2 x | Half of what goes in comes out, so the left one is twice the right one. |

[`words/laws.txt`](words/laws.txt) says what each law means in words. Which law a glyph has isn't written down by anyone: [`tools/laws.py`](tools/laws.py) works it out from the lines. It can do that for all 12,098 shapes, so the ones without a word say something too. On the website you can draw one and see.

**The laws are true but vague.** A dog and a cat have the same law, and 908 signs share 67 laws. The lines tell you how a thing behaves, but not which thing it is. That you have to learn.

**The lines shouldn't say anything else than the word.** Where they do, that's a mistake in the glyph and not a second meaning. Some glyphs still have that mistake, and they're listed [below](#what-it-cant-do-yet).

### The mirror

**In the mirror, a glyph between two things tells the same from the other side.** It isn't a rule that somebody added. It follows from the four rules above.

| | In the mirror |
|---|---|
| give, buy, borrow | take, sell, lend |
| big, old, fast, hot | small, young, slow, cold |
| parent, teacher, husband | child, know, wife |
| west, summer, above | east, winter, below |
| in→ | ←in |

87 pairs of signs are made that way. Other signs have a mirror image without a name of its own, which is written with an arrow: *man ←bite dog* is a man who was bitten by a dog.

### A page that turns

A quarter turn makes a glyph into another legal glyph. For about 400 signs, that's another word. So a page can say one thing as it is, and something else when you turn it:

| As written | Turned to the right |
|---|---|
| The baby is lower than the bicycle. | The car is full of wheat. |
| The wolf kicks the door. | The family kills the wolf. |
| The tower is higher than the kitchen. | The boat is struck by the mountain. |

Almost all pages turn into nonsense. This one was picked out of a great many, and 16 glyphs were kept as they were so that it works.

### How the signs got their glyphs

[`words/kinds.txt`](words/kinds.txt) says what every sign is, such as an animal, a place or something that happens between two things, and which laws that kind may have. That part was decided by hand, by the AI that made this version. A program then gave every sign the plainest free shape with a fitting law. [`tools/kinds.py`](tools/kinds.py) does the same for a new sign.

## Words

**Common words have a sign of their own.** Those you have to learn.

**The other 7,574 are phrases** of two to four signs. Each one narrows the ones after it, and the last one says what it is:

| Word | Signs |
|---|---|
| telescope | *far see tool* |
| volcano | *fire mountain* |
| defendant | *court maybe guilty someone* |
| triangle | *three corner shape* |

Language models that had never seen Latis worked out 68 of 100 such phrases, with nothing to choose from. 20 more were a close synonym or the second guess. The AI that wrote the phrases judged that.

## A sentence

A sentence is a chain, and every sign holds on to its neighbours:

| Latis | It says |
|---|---|
| dog bite man | the dog bites the man |
| woman fear dog bite man | the dog that the woman fears bites the man |
| man in→ house | a man in a house |
| house ←in man old | the man in the house is old |
| man ←bite dog | the man was bitten by the dog |
| dog old cat | the dog is older than the cat |
| king give woman have book | the king gives the woman a book |

What happens stands between who does it and what it's done to. What stands before a thing narrows it (*old man*), and what stands after it says something about it (*man old*). A thing in the middle belongs to both sides.

**Everything is a noun.** Every sign names a thing or a happening: *movement* is also *to move*, and *sun* is also *sunny*.

Whatever you leave out stays open: when it is, how many there are, who does it. The more you write, the more exact it gets. [`guide/grammar.md`](guide/grammar.md) teaches all of it.

A text is one big grid, filled from side to side. There's no space between glyphs, and an empty cell ends a sentence. Ten English words take about nine glyphs.

## How often the lines are right

On 40 sentences that hadn't been used while it was made, the lines were right about the main event in 25. They said nothing certain in 8, and were wrong or beside the point in 7. The AI that made this version judged that itself, so take it as rough.

`tools/reading.py` shows what the lines of a sentence say:

```
tools/reading.py "wolf hunt sheep"
```

## The translator

[`tools/translate.py`](tools/translate.py) turns English into Latis. It reads the English as a tree, and [`tools/say.py`](tools/say.py) writes that as glyphs. To understand the English, and to find contradictions, it also has a dictionary in a notation of its own. That isn't part of the language, and [`guide/exact.md`](guide/exact.md) describes it.

![A few sentences, translated](pictures/translation.svg)

It works by rules, so it never makes anything up. Words that it doesn't know are left out, and it says so. To see how good it is, three language models that hadn't seen the tests each wrote 100 new sentences and judged the meaning in that notation: 242 of the 300 came out right, about four in five. The four rounds before that gave 241, 236, 226 and 249. Every round had new sentences and new judges, so a few points up or down mean little. Mistakes get fixed after each round, but the next one finds new ones: English has a great many of them.

It also says where it isn't sure, and why: a word with two meanings, an "it" that could be someone else, a word that left no trace. In that same round it noticed 32 of the 58 mistakes. It also doubted or reported 35 of the 242 good sentences. So a sentence without a warning was right about 89% of the time, and one with a warning was wrong nearly half of the time.

[`tools/english.py`](tools/english.py) reads the English. It can handle lists, questions, commands, quotes, and clauses such as "the bridge that the soldiers destroyed".

## Contradictions

A program can check whether a text contradicts itself. There is no list of opposites. It has two ways to find them:

- **From the translator's dictionary.** Nothing can be two words at once if one is made of what the other has none of. *Dark* is little *light*, and *safe* is little of what could be bad. The dead man can't work, because more comes after work, and hardly anything after death.
- **From the lines.** Nothing can fade and grow at once, and there can't be both more and less of it than elsewhere. That also works for shapes without a word:

```
tools/contradictions.py "The invisible man is visible."
tools/contradictions.py read "house old / house young"
tools/contradictions.py read "house [1-4 4-5 4-7 5-6] / house [1-2 2-6 5-6 5-7]"
```

The same dictionary is enough to check proofs about sets, numbers and geometry. That's in [`guide/exact.md`](guide/exact.md) too.

## The sound

Every glyph is two syllables: its upper half, which is the lines that touch the top row, and then its lower half. In the mirror, a consonant that had a voice loses it, or gets one. *Give* is *tëlëka* and *take* is *tëjëga*. So the two sides of the same thing sound related.

The consonant pairs are *p* / *b*, *t* / *d*, *k* / *g*, *s* / *z*, *f* / *v*, *ch* / *j*, *l* / *r* and *w* / *y*. The vowels are as in Italian, *ai* is as in *Thai* and *au* as in *Audi*. Halves that are their own mirror image end in a weak vowel, *ë*, like the *a* in *sofa*. If two halves can be joined in more than one way, a weak syllable between them says which. That happens in 1 of 4 signs.

The first syllable of a glyph is stressed.

[`tools/sounds.py`](tools/sounds.py) turns any sentence into sound, and the sound back into signs. The website says everything aloud.

## The website

[`docs/`](docs) is a website where you can write in Latis, draw a glyph, turn a page and read the stories. The translator runs in the browser, as the same Python code. To open it on your own computer, run `tools/website.py serve`. Run `tools/website.py` after changing any words.

## Try it

You need Python 3.9 or newer, and nothing else.

```bash
tools/glyphs.py                     # check every sign and phrase
tools/glyphs.py show give           # its lines, and what they say
tools/glyphs.py try "1-2 2-5 5-9"   # is this shape free for a new sign?
tools/glyphs.py read "man ←bite dog"   # what each sign does, and what the lines say
tools/glyphs.py draw                # draw the signs and the texts again
tools/laws.py "1-2 1-4 2-3 3-6 4-5 6-9"   # the law of any shape
tools/kinds.py give animal zebra    # find a glyph for a new sign
tools/kinds.py laws                 # all laws, and how many shapes have each
tools/sounds.py say "old man see sea"         # how it sounds
```

```bash
tools/translate.py "She heard the dog."   # translate
tools/translate.py exact "She heard the dog."   # and say when
tools/translate.py text.txt         # translate a file
tools/translate.py draw text.txt    # translate a file and draw it
tools/translate.py test             # try all the test sentences
```

```bash
tools/dictionary.py                 # check the translator's dictionary
tools/dictionary.py show teacher    # take a word apart
tools/grids.py show fear            # take a word of its core apart
tools/grids.py clash "young / stay old"   # look for a contradiction, "/" ends a sentence
tools/compute.py "What is 2 plus 3?"      # work it out
tools/proofs.py                     # check every proof
```

To add a word, put a line in one of the files in `words/dictionary/`, such as `telescope = tool(x, see) far(x, y)`, so that the translator understands it, and one in `words/phrases.txt`, such as `telescope = far see tool`. If it's common enough for a sign of its own, let `tools/kinds.py` find a glyph, and put it into `words/glyphs.txt` and `words/kinds.txt`. Then run `tools/glyphs.py`, `tools/dictionary.py` and `tools/website.py`. To write a text, change `texts/texts.txt`.

## What it can't do yet

- **The lines don't say which thing it is.** They only say what kind of thing, so you have to learn the signs.
- **Some lines miss what the word means.** *Near* says that something flows until both sides are equal, and *good* says that it stays as it is. Those glyphs need better lines.
- **About 70 signs are only names.** Most feelings, the numbers from three up, time words and pronouns have lines that say nothing. *Red* and *blue* only pick out one pace of swinging, and the lines don't say which.
- **Three of the small words are only roughly right.** *If*, *and* and *because* are about amounts that go together. The four rules can't express a strict *if*. Sets aren't in them either.
- **The laws are the simplest ones.** They're linear. A real rabbit runs, and a real child stops growing.
- **It's the grammar that says who a law is about.** `tools/reading.py` finds the two things that a sign stands between. The lines alone don't know that *old* in *fire destroy old house* only narrows the house.
- **The words were sorted into kinds by hand**, and so were most pairs of mirror images.
- **It only finds some contradictions**, those that the translator's dictionary or the lines say. It takes sentences in the present to be about one moment, until something happens in them.
- **The translator gets lost** in long sentences, with four people at once, and in words with two meanings. It says what it left out, and often where it could have misread something, but not always.
- **It's vague.** That's on purpose, but *man sleep* can be a sleeping man or a man's sleep. You can always write more.
- **No person has read or heard it yet.** All readers so far were language models.

## Files

| Folder | What's in it |
|---|---|
| [`words/`](words) | the language: every sign (`glyphs.txt`), what kind of thing it is (`kinds.txt`), what the laws mean (`laws.txt`), and every other word as a few signs (`phrases.txt`). The translator's dictionary is in `grids.txt`, `dictionary/`, `families.txt` and `ideas.txt` |
| [`texts/`](texts) | the stories and the examples (`texts.txt`), a story in atoms, and short texts with the verdict they should get |
| [`guide/`](guide) | the grammar, how text looks, and how the translator reasons |
| [`tools/`](tools) | every program, see below |
| [`english/`](english) | what the translator knows about English: kinds of words, idioms, words with two meanings, usual rewordings, and 2,618 test sentences |
| [`proofs/`](proofs) | the axioms and theorems (`foundations/`), and theorems to prove yourself (`duels/`) |
| [`pictures/`](pictures) | the drawings |
| [`docs/`](docs) | the website. GitHub only shows a website from a folder with this name |
| [`vectors/`](vectors) | a comparison of the translator's dictionary with a neural network's word vectors |
| [`first-version/`](first-version) | the very first Latis |

Only this file and `AGENTS.md`, with the rules that anything working on Latis has to follow, are outside.

| Tool | What it does |
|---|---|
| `glyphs.py` | has the rules for shapes, and draws and checks all signs |
| `laws.py`, `reading.py` | work out what the lines of a glyph say, and those of a sentence |
| `kinds.py` | finds a glyph for a new sign |
| `sounds.py` | says how signs sound, and makes the voice for the website |
| `translate.py`, `english.py`, `say.py` | translate, read the English, and write the signs |
| `grids.py`, `dictionary.py`, `ideas.py` | are for the translator's dictionary |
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
