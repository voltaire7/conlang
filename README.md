# Latis

Latis is a constructed language where the meaning of a word is inside the word itself. Every word is built from eight tiny ideas and their opposites, and you can read them straight off its lines.

This is a whole story, *Rex and the snow*:

![Rex and the snow, written in Latis](grids-story.svg)

It's cold on purpose. No atom stands for anything human, like *good* or *feeling*. Those have to be described as what they are: things that change, come apart or become one. It's an experiment, and everything here can still change.

## The atoms

There are eight, each with an opposite:

| Atom | Opposite | Takes | It says |
|---|---|---|---|
| it | that | nothing | the thing in question / the other thing |
| same | different | two things | one is the other / isn't the other |
| joined | apart | two things | they are one / not one |
| both | either | two things | both are so / at least one is |
| more | less | one thing | more of it than usual / less |
| after | before | one thing | what comes after it / came before it |
| inside | outside | one thing | what is within it / around it |
| possible | actual | one thing | the ways it could be / the way it is |

You can think of them as **points** (*it*, *that*), **lines** between two things, and **vectors** that lead away from one.

## Words

An atom comes before what it takes, and always takes the same number of things. So a row of atoms can only be read one way, without brackets.

| Word | Atoms | It says |
|---|---|---|
| old | more before it | a lot came before it |
| change | different it before it | it isn't what it was |
| hear | same inside it outside that | what is in here is what the other gives off |
| fear | same inside it possible apart inside it inside it | what is in here is that its insides could come apart |
| because | same possible after it actual that | everything that could come after it is that |

There are no nouns or verbs. Turn the first atom around and you often get the opposite word: *old* and *young*, *joy* and *pain*, *because* and *although*.

**Numbers** need no atoms of their own. *Nothing* is 0, *after* adds one and *more* doubles, so 5 is "after more more after nothing". Numbers name people, and they say what things are made of. Water is an 8, a 1 and a 1, joined. A person has 23 kinds of chromosome and a chimp has 24, so *person* is *chimp* with one *before* added.

## Sentences

A sentence is a few words side by side, all about the same *it* and *that*. `old slow` says that it's old and slow.

- **Brackets** make a word about something else: `cold(outside it)` means it's cold around it, and `because(leave, fear)` means the leaving led to the fear. You only need them when you type. In the script, the atoms are simply put in.
- **A number says who** *it* or *that* is, until a new number comes.
- **Each sentence comes after the one before.** `find(before it, before that)` goes back in time.

## The script

![Every word and atom](grids.svg)

A glyph is a few lines on a grid of 3 by 3 points, and holds three atoms, one in each direction:

1. the first is in its **level** lines
2. the second is in its **upright** lines
3. the third is in its **slanted** lines

No glyph is drawn by hand. A program finds all 50,091 shapes that are joined up, never cross, fill the grid, have 3 to 8 lines and no small triangles. Then it picks one for each of the 4,096 rows of three atoms. The exact rules for reading them are in [`grids.py`](grids.py).

Those five shape rules come from [accelerando-8192](https://github.com/gillverd/accelerando-8192), an alien alphabet for ordinary text. Latis follows its rules, but doesn't use its glyphs or its code. Now and then both land on the same shape.

A text is one big grid. A space is an empty 3 by 3 cell, and an empty row ends a sentence.

## Try it

You need Python 3.9 or newer, and nothing else.

```bash
./grids.py                      # check every word, every glyph and the story
./grids.py show fear            # take a word apart
./grids.py read more before it  # find out what a row of atoms says
./grids.py count 2026           # a number as atoms
./grids.py draw                 # draw the words and the story again
```

To add a word, put a line in `grids.txt`, such as `old = more before it : a lot came before it`. To write a text, change `grids-story.txt`. Then run `./grids.py`.

## What it can't do yet

- **A third of the words fit too much.** *Alive* also fits a crystal, and *love* fits two rooms with a door between them. [`grids-check.md`](grids-check.md) goes through all of them.
- **It doesn't look for contradictions.** The first version did.
- **It can't say what is being counted.** Eight of something inside is oxygen, but also a box of eight eggs.
- **It has no word for light, night, a house or "me".** *You* is number 0, because you aren't in the story.
- **There's no room for more atoms.** The script holds eight and their opposites.
- **It has no sound.**

## Files

| File | What's in it |
|---|---|
| `grids.txt` | the atoms and all the words |
| `grids-story.txt` | the story, with English |
| `grids.py` | the tool |
| `grids.svg`, `grids-story.svg` | the drawings |
| `grids-check.md` | what else each word could mean |
| `AGENTS.md`, `CLAUDE.md` | the rules that anything working on Latis has to follow |

## The first version

Before this, Latis was an array of integers. A word was a product of primes, one symbol joined the words, and a program could check a text for contradictions. It has 124 words and still works, with Python 3.10 or newer:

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
| `compare.md`, `ideas.md`, `old/` | notes, and an even older version |
