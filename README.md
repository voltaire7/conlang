# conlang

A constructed language where every word contains its own definition, and a text can be checked for contradictions like a program.

It's written as an array of integers. There are no nouns or verbs, and only one grammar rule. It's an experiment, and everything here can still change.

## How it works

**A word is a product of primes.** Each prime is a *particle*, a basic idea. A number has only one prime factorisation, so it can only be read one way:

| Word | Number | Made of |
|---|---|---|
| person | 246 | matter × alive × mind |
| dog | 398310 | matter × alive × change × place × good × near |
| night | 37/23 | time × not energy |

Night is a pair: what it is, over what it isn't.

**One symbol joins them.** `0` joins the next two things, and the first describes the second. So order matters:

| You write | Array | It means |
|---|---|---|
| `big mountain` | `[0, 79, 444454]` | a big mountain |
| `mountain big` | `[0, 444454, 79]` | big like a mountain |
| `maybe tired me` | `[0, 89, -83, 0, 19, -23, 331854]` | maybe I'm tired |

In an array, a negative number says what the word before it isn't, and `-1` means "not".

**When you write**

- The last word is what it's about. Everything before it describes it.
- Brackets make a group: `(big mountain) dog` is a dog of a big mountain.
- `*` multiplies into one word. `man*doer` is the one acting, and `fish*receiver` is the one acted on.
- `dog` is any dog, `the 1 dog` is one certain dog, `count 3 dog` is three dogs and `all dog` is every dog.
- `.` starts a new statement.

So "the man eats the fish" is `(the 1 man*doer) (the 1 fish*receiver) eat`.

## Under the particles

The particles aren't the bottom layer. Each one is built by joining eight atoms: *from, to, change, same, many, more, edge* and *feel*.

- **circle** is `(same from) same to`: a way that ends where it began
- **want** is `to feel`: a feeling towards
- **flow** is `change edge`, and **firm** is `-change edge`

Opposites come from swapping *from* and *to* (give, receive) or from flipping a minus (firm, flow).

## Try it

You need Python 3.10 or newer, and nothing else.

```bash
./lang.py                                 # check every word and test sentence
./lang.py show dog                        # take a word apart
./lang.py is night day                    # yes, never, or not always
./lang.py write "big mountain"            # words to an array
./lang.py read "[0, 79, 444454]"          # and back
./lang.py compile sentences.txt           # look for mistakes and contradictions
./atoms.py circle                         # take an idea down to its atoms
./atoms.py pairs                          # find opposites
```

If a text says "I'm tired" and later "I'm not tired", `compile` tells you.

## Files

| File | What's in it |
|---|---|
| `atoms.txt` | ideas built from the eight atoms |
| `particles.txt` | the 29 particles and their primes |
| `words.txt` | 113 words |
| `sentences.txt` | test sentences, with English |
| `lang.py`, `atoms.py` | the tools |
| `compare.md` | this grammar next to an earlier one |
| `ideas.md` | loose notes |
| `old/` | the first version, based on bytes |

To add a word, put a line in `words.txt`, such as `night = time -energy`, then run `./lang.py`.

## What it can't do yet

- **It checks a text against itself, not against the world.** It believes whatever the definitions say.
- **Describing is looser than being.** `fish me` could mean I'm fishy or I'm a fish, and the checker assumes the second.
- **Some claims are still wrong.** It thinks seeing is a kind of light.
- **It has no sound or script yet.**
