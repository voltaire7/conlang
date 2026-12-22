# Latis

Latis is a constructed language where every word contains its own definition, and a text can be checked for contradictions like a program.

It's written as an array of integers. There are no nouns or verbs, and only one grammar rule. It's an experiment, and everything here can still change.

## How it works

**A word is a product of primes.** Each prime is a *particle*, a basic idea. A number has only one prime factorisation, so it can only be read one way:

| Word | Number | Made of |
|---|---|---|
| person | 82~3 | matter × mind × usually alive |
| dog | 110~3621 | matter × change × place × usually alive × usually good × usually near |
| night | 37/23 | time × not energy |

A word has up to three parts: what it is, `/` what it isn't, and `~` what it usually is. A bad dog is surprising, not impossible.

**One symbol joins them.** `0` joins the next two things, and the first describes the second. So order matters:

| You write | Array | It means |
|---|---|---|
| `big mountain` | `[0, 79, 5626, -1, -79]` | a big mountain |
| `mountain big` | `[0, 5626, -1, -79, 79]` | big like a mountain |
| `maybe tired me` | `[0, 89, -83, 0, 73, -23, 110618, -1, -3]` | maybe I'm tired |

In an array, a negative number says what the word before it isn't, and a second one says what it usually is. A `-1` between them fills an empty spot. Right after a `0`, `-1` means "not".

**When you write**

- The last word is what it's about. Everything before it describes it.
- Brackets make a group: `(big mountain) dog` is a dog of a big mountain.
- `*` multiplies into one word. `man*doer` is the one acting, and `fish*receiver` is the one acted on.
- `dog` is any dog, `the 1 dog` is one certain dog, `count 3 dog` is three dogs and `all dog` is every dog.
- `Marie` is a name. It's short for `the 1 something`, and `names.txt` says who number 1 is. `Marie me` is "I'm Marie".
- `((me than) more big) you` is you, bigger than me.
- `((tired me) if) ...` is "if I'm tired, ...", and `((hungry or) tired) me` is me, hungry or tired.
- `past`, `future`, `still` and `no-longer` say when: `no-longer hungry me`.
- `then` goes on to the next moment, and `((X) before) Y` or `((X) after) Y` puts two things in order.
- `.` starts a new statement.

So "the man eats the fish" is `(the 1 man*doer) (the 1 fish*receiver) eat`.

## Under the particles

The particles aren't the bottom layer. Each one is built by joining eight atoms: *from, to, change, same, many, more, edge* and *feel*.

- **circle** is `(same from) same to`: a way that ends where it began
- **want** is `to feel`: a feeling towards
- **flow** is `change edge`, and **firm** is `-change edge`

Opposites come from swapping *from* and *to* (give, receive) or from flipping a minus (firm, flow).

## The script

This is the whole of [`story.txt`](story.txt):

![Rex and the snow, written in the script](story.svg)

Every particle is one line on a grid of 4 by 4 points. A word is all its lines on top of each other, so **its shape is its definition**. A dog visibly has an animal in it.

- A solid line says what it is, a dotted one what it isn't, and a thin one what it usually is.
- A line underneath holds a group together, like brackets.
- A name is a number in a red frame. Numbers are beads, counted 1, 2, 4, 8 from the bottom up.
- Opposites that clash would make an X, so a contradiction shows.

![Every particle and its line](lines.svg)

## Try it

You need Python 3.10 or newer, and nothing else.

```bash
./lang.py                                 # check every word and test sentence
./lang.py show dog                        # take a word apart
./lang.py is night day                    # yes, usually, never, or not always
./lang.py write "big mountain"            # words to an array
./lang.py read "[0, 79, 5626, -1, -79]"  # and back
./lang.py compile sentences.txt           # look for mistakes and contradictions
./atoms.py circle                         # take an idea down to its atoms
./atoms.py pairs                          # find opposites
./lang.py draw "big mountain"             # write it in the script (words.svg)
./lang.py draw story.txt                  # or a whole text (story.svg)
./tests.py                                # check that nothing broke
```

If a text says "I'm tired" and later "I'm not tired", `compile` tells you. It also points out surprises, like a bad dog. It can follow a chain: if A is bigger than B and B is bigger than C, then C can't be bigger than A. If a text says "if I'm tired, I'm hungry" and "I'm tired", it knows I'm hungry.

It follows a story moment by moment. What's said in one moment has to fit together, and `then` lets things change. So "Rex was small, then Rex was big" is fine, but "the child was no longer cold" and later "the child is still cold" isn't.

## Files

| File | What's in it |
|---|---|
| `atoms.txt` | ideas built from the eight atoms |
| `particles.txt` | the 30 particles and their primes |
| `words.txt` | 124 words |
| `names.txt` | who each number is |
| `sentences.txt` | test sentences, with English |
| `hard.txt` | sentences meant to break it |
| `story.txt` | a short story, the first real text |
| `lines.txt` | the line of each particle |
| `lang.py`, `atoms.py`, `script.py` | the tools |
| `tests.py` | texts with the verdict they should get, and random checks |
| `compare.md` | this grammar next to an earlier one |
| `ideas.md` | loose notes |
| `old/` | the first version, based on bytes |

To add a word, put a line in `words.txt`, such as `night = time -energy`, then run `./lang.py`. After changing words or rules, run `./tests.py`.

## What it can't do yet

- **It checks a text against itself, not against the world.** It believes whatever the definitions say.
- **Describing is looser than being.** `fish me` could mean I'm fishy or I'm a fish, and the checker assumes the second.
- **Some claims are still wrong.** It thinks seeing is a kind of light.
- **It has no word for what's allowed.** `hard.txt` shows how far it gets without one.
- **It can't compare amounts.** "I have three dogs" and "I have two dogs" don't clash.
- **It has no sound yet.**
