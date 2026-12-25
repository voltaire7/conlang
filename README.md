# Latis

Latis is a constructed language made of four kinds of line. A line says that something goes on, is in something, goes into something or comes out of something. Words, sums and proofs are all drawn with these four, and there's nothing underneath.

| Latis | It means | What its lines say |
|---|---|---|
| *dog eat meat* | The dog eats the meat. | Something goes into the dog, goes on and is in the meat. |
| *fire burn wood* | The fire burns the wood. | Something goes into the wood and is in the fire. |
| *wolf hunt sheep* | The wolf hunts a sheep. | The wolf goes into something, and the sheep is in it. Something else comes out of the wolf. |
| *child* | a child | It comes out of something that goes on. |
| *prey* | something's prey | It goes into something that goes on. |

You can learn the glyphs by heart, as in Chinese, and see further into them as you know more about the world.

![The house by the sea, written in Latis](pictures/texts.svg)

It's an experiment, and everything here can still change, except for the thirteen rules in [`AGENTS.md`](AGENTS.md).

## The glyphs

Every glyph is a few lines on a grid of 3 by 3 points:

- it's joined up and touches all four sides
- it has 3 to 8 lines, none of them cross, and there are no closed loops
- at most three lines meet at a point, and at most two corners are sharp

These are the rules of [accelerando-8192](https://github.com/gillverd/accelerando-8192), an alien alphabet for ordinary text. They allow 12,098 shapes. **Every one of them means something different, whether people have a word for it or not.**

### The lines

Right is later, and up is what holds something.

| Line | It says |
|---|---|
| level | the left one goes on as the right one: the same thing, later |
| upright | the lower one is in the upper one |
| slanting up, `/` | the left one goes into the right one |
| slanting down, `\` | the right one comes out of the left one |

Points of neighbouring glyphs that face each other are the same thing. So neighbours make one bigger shape, although they don't touch.

That's all there is to reading a glyph. [`tools/lines.py`](tools/lines.py) does it for any shape, and on the website you can draw one.

### Turning a glyph

In the mirror, time runs the other way. Upside down, what was in it is what it's in, and what went into it is what it comes out of. Half a turn is both at once.

| | Mirrored | Upside down | Both |
|---|---|---|---|
| wolf | mother | child | prey |
| big, hot, rich, young | small, cold, poor, old | | |
| alive | dead | | |
| father | | | son |
| near | | | have |
| sell, lend, find, build | | | buy, borrow, lose, destroy |

*Father / son* and *near / have* came out by themselves. The others were chosen so.

**A quarter turn makes time and space change places:** "goes on as" becomes "is in", and "goes into" becomes "comes out of". So one glyph is four words, *give*, *make*, *take* and *break*, one after the other, and half a turn gives the opposite.

**A thing, turned by a quarter, is what it does. Turned again, it's whom it does it to.** So in these sentences, one glyph turns as you read:

| Who does it | A quarter turn: what they do | Half a turn: to whom |
|---|---|---|
| teacher | teach | student |
| doctor | heal | sick |
| king | rule | slave |
| fire | burn | wood |
| soldier | fight | enemy |
| mouth | tell | ear |
| pen | write | paper |

What goes on in time stands upright after a quarter turn, so it can stand between two things. The lines of all seven deeds say that something that is in the first one goes into the second. There's room for only a few of these: in most other glyphs the turned lines would also say *less*, *hotter* or a number.

**The signs of mathematics are words, turned.** What runs through a word from left to right stands upright in them. Turn *less* to the right, and it says *one*: something goes in. What makes a thing more in time makes it less than another in space. The *yardstick* is *still*, turned.

A whole page can be turned too:

| As written | Turned upside down |
|---|---|
| The wolf is near its prey. | The father searches for his son. |
| The mother gives to her child. | The mother takes her child. |
| The father loves his son. | The wolf has its prey. |

Most pages turn into something that no human has a use for.

## Words

**A sign is the fewest lines that say a word.** There are 959 of them, in [`words/glyphs.txt`](words/glyphs.txt), and [drawn here](pictures/glyphs.svg). A glyph that contains the lines of a word says that word too, and something more. That's so for more than 5,000 other glyphs. The rest are things that we don't have a word for, and some of them are used for names: Lena is the glyph that sounds like *lada*.

**The lines are true but vague.** *Wolf* is whatever takes in something that went on by itself, so a spider is one too. Latis is oligosynthetic: it describes, and doesn't have an exact sign for everything.

**The other 7,668 words are phrases** of a few signs. The last sign says what it is: a telescope is *see far by→ tool*, a tool that sees far. A proton is a *positive point*, a photon is an *energy point*, and mass is *still energy*.

**A word can have several definitions.** They mean the same thing, but look at it from different sides, like *eat*, *dine* and *ingest*. A diamond is the *most hard light open stone* (the hardest transparent one), or a *wedding ring stone*. *Light* and *photon* are the same thing too: one is what you see, and the other is what physics counts. All of this is in [`words/phrases.txt`](words/phrases.txt).

**Everything is a noun.** *Move* is *movement*, and *happy* is *happiness*.

**Numbers side by side are added.** *One* is "something goes in" and *two* is "two things go in". The others are *4*, *8*, *16* and so on, always twice as much. So 21 is *16 4 one*, and no sign comes twice.

## Sentences

Some signs go through from one side to the other: they follow one thing. Side by side, they say what becomes of it. *Old man* is an old man, *man old* is a man who is old then, and *child man old dead* is a whole life.

Other signs stand between two things, and say what passes from one to the other: *dog eat meat*, *man in→ house*.

A text is one big grid, filled from side to side. There's no space between glyphs, and an empty cell ends a sentence. Quotes aren't marked. [`guide/grammar.md`](guide/grammar.md) teaches all of it.

## Laws and proofs

**What stands below follows from what stands above, always.** Two rows that both begin with an empty cell are a law. In the upper row, an empty cell means "and", and in the lower one "or". Nothing below means never. So "every", "if" and "never" need no sign:

| Above | Below | It says |
|---|---|---|
| wolf | one | every wolf takes something in |
| less *and* more | | nothing is less and more at once |
| still | zero *or* gain *or* loss | what goes on stays the same, takes something in, or loses something |

For a proof you may do two things: write what is already drawn, and use a law. A program checks every step from the shapes alone.

| Proved | Steps |
|---|---|
| 1 + 1 = 2 | 1 |
| 2 × 3 = 6 | 19 |
| Every number is even or odd | 12 |
| There is no collection of everything that isn't in itself (Russell's paradox) | 14 |
| No machine gives something and is the same afterwards | 2 |
| Heat never reaches anything hotter, not even through something else | 11 |
| Nothing gets past light, not even with something faster on top | 2 |
| A wolf that lives on takes something in, or dies and stays dead | 2 |

**Every program can be written as laws.** A row is a tape, one of its signs is the state that the machine is in, and a law says what that turns into. The run of a machine is then a proof. The *busy beaver* with three states writes six ones in 19 steps, and each step is checked from the shapes. The machines are in [`words/machines.txt`](words/machines.txt), and `tools/axioms.py run "busy beaver"` runs one. It follows that no program can tell in advance everything that follows from a page of laws, since it can't know which machines ever stop.

**The axioms aren't part of the language.** They're texts written in it, in [`words/axioms.txt`](words/axioms.txt), and [drawn here](pictures/axioms.svg). Anyone who prefers another foundation writes another page. There are 113: for counting, multiplying, more and less, any number, collections, matter, heat, forces, light and life. Almost every axiom also holds in the mirror. From "what's lifeless stays lifeless" follows that what's alive was alive before.

## Physics

An amount is energy: what goes in brings some along, and *one* is a portion of it. The physics is a page of axioms on top of the mathematics:

- **Nothing comes from nothing.** What comes out of something was in it before. In the mirror: what goes in is in it afterwards.
- **Nothing changes by itself.** What goes on stays the same, takes something in, or loses something. What has more than before took something in.
- **The whole stays the same** when heat goes from one part of it to another.
- **What is as hot as something else** is as hot as whatever that is as hot as.
- **Heat goes from the hotter one to the colder one**, if they're near each other, and never the other way.

**Forces and light are exchanges.** *Heat*, *push*, *attract* and *illuminate* (one shines on the other) stand between two things, and each is its own mirror image:

- **Whoever pushes is pushed back.** Newton's third law needs no axiom, because you see it in the glyph: a push looks the same from both sides. The same goes for attraction.
- **What is near each other attracts each other.** What is above something is held by it or comes down.
- **Heat goes by touch or by light**, and seeing takes light.
- **Nothing is faster than light**, not even with something faster on top.

*Attract* is *heat*, upside down. One spreads out, and the other pulls together. Only a few shapes can be exchanges, and this one was still free, so it was chosen for that.

**Only heat knows the future from the past.** In the mirror, time runs backwards, and nearly every axiom still holds there. The laws of heat don't. The glyph for *heat* is its own mirror image, but *hotter* turns into *colder*, so in the mirror heat would flow from cold to hot. It's the same in real physics, and Carlo Rovelli's *The Order of Time* is about that. A third axiom only holds forwards as well: what lives on has to take something in, or it dies.

## Contradictions

Nobody lists any opposites. Two sentences contradict each other if one is the other with *not* in it, if they compare things in a circle, if the laws of heat and light don't allow it, or if they say the same change the other way round and the axioms exclude that. *Big* and *small* are mirror images, one takes something in and the other loses it, and nothing can be more and less at once.

```
tools/contradictions.py "The house is big. The house is small."
```

## The translator

[`tools/translate.py`](tools/translate.py) turns English into Latis. It works by rules, so it never makes anything up, and it says which words it doesn't know and where it isn't sure. It only knows about English. What the glyphs mean, it doesn't need to know.

Before this version, language models found that it got about four sentences in five right. The part that reads English is still the same, but nobody has judged the new grammar yet.

## The sound

Every glyph is two syllables: its upper half, which is the lines that touch the top row, and then its lower half. In the mirror, a consonant that had a voice loses it, or gets one. *Wolf* is *bëjëki* and *mother* is *bëjëgi*.

The consonant pairs are *p* / *b*, *t* / *d*, *k* / *g*, *s* / *z*, *f* / *v*, *ch* / *j*, *l* / *r* and *w* / *y*. The vowels are as in Italian, *ai* is as in *Thai* and *au* as in *Audi*. Halves that are their own mirror image end in a weak vowel, *ë*, like the *a* in *sofa*. If two halves can be joined in more than one way, a weak syllable between them says which. That happens in 3 of 10 signs.

The first syllable of a glyph is stressed.

[`tools/sounds.py`](tools/sounds.py) turns any sentence into sound, and the sound back into signs. The website says everything aloud.

## The website

[`docs/`](docs) is a [website](https://voltaire7.github.io/conlang/) where you can draw a glyph, write in Latis, turn a page and look at proofs. The translator runs in the browser, as the same Python code. To open it on your own computer, run `tools/website.py serve`. Run `tools/website.py` after changing any words.

## Try it

You need Python 3.9 or newer, and nothing else.

```bash
tools/lines.py "1-2 2-6 4-5 5-6 5-8"   # what a shape says
tools/lines.py dog eat meat            # what the lines of a sentence say
tools/glyphs.py show wolf              # a word, and what it turns into
tools/glyphs.py                        # check every sign and phrase
tools/axioms.py                        # check every proof
tools/axioms.py sum "2 * 3 = 6"        # prove a sum, step by step
tools/axioms.py show even              # a theorem and its proof
tools/translate.py "She heard the dog."
tools/contradictions.py "The dead man is alive."
tools/sounds.py say "old man see sea"
```

To add a word, put a line into `words/phrases.txt`, or give it lines of its own in `words/glyphs.txt`. The translator needs it in `english/words.txt` too. Then run `tools/glyphs.py` and `tools/website.py`.

## What it can't do

- **The lines don't say which thing it is.** They say what happens to it. About 190 signs, such as *stone*, *hour* and *you*, only say where something is and what's in it.
- **The words were chosen.** Which lines go with which English word was decided by the AI that made this version, and so were the axioms. What the lines say, what turns into what and what follows from the axioms is worked out by programs.
- **The deeper signs of mathematics get their meaning from axioms**, and not from their lines, as in other mathematics.
- **The axioms don't cover all of mathematics.** Peano's induction holds for any collection, but the page only says of one collection that it exists: the even numbers. A full set theory can be written, because laws need no variables (Tarski and Givant showed that). It would take about 75 laws and 20 signs whose lines say nothing, so it's left out.
- **The physics is only a beginning.** Amounts, temperatures and speeds are only compared, and there are no measured numbers. So it can't say how strong a force is, that gravity gets weaker further away, or which way something is pushed.
- **Texts use about 820 of the 12,098 glyphs**, and names use 250 more. The others mean something, but no text needs them yet. Only 1,143 glyphs follow one thing from side to side, and most words need one of those.
- **The translator gets about 5 in 6 simple sentences right.** In a check with 120 sentences that it hadn't seen, 101 came out right. An AI wrote and judged them, not a person.
- **It only finds some contradictions.** It doesn't know that a stone can't sing.
- **Texts repeat some signs**, such as *have* and *belong*, and proofs repeat many.
- **No person has read or heard it yet.**

## Files

| Folder | What's in it |
|---|---|
| [`words/`](words) | the language: the lines of every sign (`glyphs.txt`), the words made from them (`phrases.txt`), the axioms (`axioms.txt`), the proofs (`theorems.txt`) and the machines (`machines.txt`) |
| [`texts/`](texts) | the stories and the examples |
| [`guide/`](guide) | the grammar, and how text looks |
| [`tools/`](tools) | every program, see below |
| [`english/`](english) | what the translator knows about English, about 3,000 test sentences, and `table.txt`: a [table of everything](pictures/table.svg) in plain English, without any Latis |
| [`pictures/`](pictures) | the drawings |
| [`docs/`](docs) | the website. GitHub only shows a website from a folder with this name |
| [`first-version/`](first-version) | the very first Latis |

| Tool | What it does |
|---|---|
| `lines.py` | the foundation: what lines say, and what follows from them |
| `glyphs.py` | has the rules for shapes, and draws and checks all signs |
| `axioms.py` | checks proofs, and proves sums |
| `contradictions.py` | finds contradictions |
| `translate.py`, `english.py`, `say.py` | translate, read the English, and write the signs |
| `structure.py` | checks which words are explained in plain English, down to the foundation (`english/structure.txt`), and updates the [table of all words](https://voltaire7.github.io/conlang/structure.html), where each can be opened to see what it's made of. `english/good.txt` says which are good; the others still need work |
| `table.py` | draws the table of everything, and checks that nothing in it is explained by something that only comes later |
| `vocabulary.py`, `agreement.py`, `doubt.py` | know the English words, notice wrong verbs such as "you am", and say where the translator could be wrong |
| `sounds.py` | says how signs sound, and makes the voice for the website |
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
