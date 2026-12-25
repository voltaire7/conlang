# How the translator reasons

This isn't part of the language. You don't see it in the glyphs, and you don't need it to read or write Latis. The translator has a dictionary of its own, in 16 atoms, and uses it to understand English, to find contradictions and to check proofs. The glyphs have another basis: their [laws](../README.md#the-lines-are-laws).

This file describes the atoms, and then compares them with other languages.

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

So "2 is equal to 1 plus 1" is `equal(2, union(1, 1))`, and [`tools/compute.py`](../tools/compute.py) can tell that it's true. It also finds unknown numbers: "If 3 times x minus 4 is 11, what is x?" gives 5.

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

## The dictionary

The story needs 76 words. [`words/dictionary/`](../words/dictionary) adds about 8,500 more, and 2,800 other names for them. They're made from each other, but never in a circle, so every one of them unfolds into atoms:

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

## Are the atoms the real building blocks?

They're *a* set, not *the* set. The word vectors of a neural network partly agree with the dictionary about which words belong together, but hardly because of the atoms. The measurements are in [`vectors/`](../vectors/README.md).

## Proofs

That's enough to do mathematics. To prove something, say the opposite, and if that contradicts the axioms, it's proved. This is how people wrote proofs before there were symbols: in sentences.

A **foundation** is a file of axioms, and you can swap it. The atoms stay the same.

| Foundation | It says | Proved so far |
|---|---|---|
| [`proofs/foundations/sets.txt`](../proofs/foundations/sets.txt) | everything is a set | there is only one empty set, nothing is inside itself, nothing holds everything (Russell) |
| [`proofs/foundations/peano.txt`](../proofs/foundations/peano.txt) | everything is a number | 2 and 2 is 4, it and that is that and it, no number is its own next one |
| [`proofs/foundations/geometry.txt`](../proofs/foundations/geometry.txt) | everything is a point, or a way from one to another | Pythagoras, Thales, and that the middles of any four sides make a parallelogram |

In set theory, *interior* is what a set holds, and *exterior* is the one thing around that. So "two sets with the same things inside are the same" becomes "it is what is around its insides". In Peano's arithmetic, *nothing* is 0 and *successor* is the next number. His first two axioms are also proved from sets, so one foundation can partly stand on the other. In geometry, *disjoint* is the way from one point to another, *union* is one way and then the other, and *and* multiplies two ways, which gives lengths and right angles.

![The axioms and theorems of geometry](../proofs/foundations/geometry.svg)

What's missing is the axiom of replacement, Peano's induction proved from sets, and a geometry with lines that go on forever, areas and angles other than right ones. The program only checks proofs. Finding them is up to you. In the drawings, each atom is the sign for the word that's closest to it, such as *same* for `equal`. The last claim is what's proved, and the ones before it are what's given.

### Duels

In the 16th century, mathematicians fought duels with problems, and wrote their methods as sentences and even poems. You can do that here. Read the theorems in [`proofs/duels/1/glyphs.svg`](../proofs/duels/1/glyphs.svg), write your proofs in [`proofs/duels/1/proof.txt`](../proofs/duels/1/proof.txt), and let the program judge:

```bash
tools/proofs.py duel 1
```

## Next to other languages

| Feature | In Latis | Compare |
|---|---|---|
| **Kinds of words** | There's one kind. Every word is a claim, and can stand for a thing, a quality or an event. | Straits Salish and Mundari were said to be like this, but [that is disputed](https://doi.org/10.1515/lity.2005.9.3.351) |
| **Order in a word** | An atom comes before what it takes. | Polish notation |
| **Order in a sentence** | Free, unlike in the glyphs. All words of a sentence are true at once. | Sanskrit, where endings and not order say who does what |
| **Who does what** | Two pointers, *x* and *y*. Every word has a usual shape: *man* is about one thing, *see* about two, *want* about someone and a clause. | the valency of verbs, in every language |
| **Names, counts** | Numbers below zero name someone, numbers above it count. | [Lojban](https://lojban.org/publications/cll/) also keeps the two apart |
| **I, you, here, now, this** | All made from −1, "what is being said now". *I* give it off, and it will be in *you*. | semantic metalanguage takes *I*, *you* and *this* as [three of its 65 basic ideas](https://nsm-approach.net/wp-content/uploads/2022/05/Chart-of-NSM-Semantic-Primes_English_v20_May-2022.pdf) |
| **Everyone else** | An atom on a pointer: `exterior x` is where, `predecessor exterior x` is from where, `successor exterior x` is to where, `interior y` is what someone gets. | Pāṇini's six *kārakas*: doer, goal, means, receiver, source and place |
| **Voice** | The pointers are swapped: `find` is "it found the other" and `find(y, x)` is "it was found". `hear(x, x)` is "hears itself". | Sanskrit's active, passive and middle |
| **He, she and it** | A number says who a pointer is, until a new number comes. The one being talked about keeps its pointer, even when the other one acts. | the [near and far "he"](https://wikipedia.com/wiki/Obviative) of Algonquian languages, [places in the air](https://doi.org/10.1017/s0332586500002596) in sign languages, and *anuvṛtti*, where a word in one of Pāṇini's rules carries over to the next |
| **Tense** | `predecessor(…)` and `successor(…)`, on any claim. In a story the past goes without saying, and only what came before that is marked. | [Chinese has no tense](https://doi.org/10.1093/jos/ffh033) |
| **Can, may** | `potential(…)` | |
| **Will** | `successor(…)` | |
| **Should, must, do it!** | Someone else wants it: `want(exterior x, …)`. If there's no way around it, `not(potential(not(…)))`. | |
| **On purpose** | `goal(x, …)` next to the claim, and `not(goal(x, …))` for an accident. A goal doesn't say that it happens. | [Ithkuil](https://ithkuil.net/newithkuil_03_morphology.htm) marks it on every verb |
| **Let, prevent, resist** | Two forces: letting is getting out of the way of what could happen. | [Talmy's force dynamics](https://www.acsu.buffalo.edu/~talmy/talmyweb/Volume1/chap7.pdf) |
| **Not** | "That it is so is nothing." This isn't the opposite: *not old* leaves room for *middle-aged*, and *young* doesn't. "Not both" becomes "not one, or not the other". | Lojban has [separate words](https://lojban.org/publications/cll/) for *not* and *the opposite* |
| **Every, no** | `if(dog, sleep)`: if it's a dog, it sleeps. In `if(dog, cat(exterior x) see(x, exterior x))` each dog can see a different cat. | logic |
| **Begins, goes on, ends** | `begin(…)`, `stay(…)`, `end(…)` and `again(…)`, on any claim | [Ithkuil](https://ithkuil.net/newithkuil_03_morphology.htm) has a long list of phases |
| **Habits** | `potential(…)`: a bat can fly in the dark. A sleeping bat is still a bat. | |
| **Questions** | All the answers: `or(old, not(old))` is "is it old?". For *who*, a pointer is `unknown`. | [questions as sets of answers](https://doi.org/10.1093/oso/9780198814788.003.0009) |
| **Very, hardly** | `excess(…)` and `deficit(…)`, on any claim: `excess(fly)` is "flies a lot" | |
| **Bigger than** | "This one is big, that one is small." | [one of the most common ways](https://doi.org/10.1111/lnc3.70016) in the world's languages |
| **One, two, many** | Only if it matters: `many`, or a number | Sanskrit has one, two and many, and always has to choose |
| **A, the** | None. A new number is someone new, and an old number is someone known. | Sanskrit and Latin have none either |
| **He or she** | None. *Woman* is a word like any other. | |
| **Thinks, says** | `have(x, …)` is "in it is that …", and `declare(x, …)` is "what it gives off is that …" | |
| **How you know** | Optional: put `see`, `hear` or `believe` around a claim. | [a quarter of all languages](https://openalex.org/W1786932231) make you say it. Pāṇini has a past tense for [what you didn't see yourself](https://doi.org/10.1075/sl.18031.gre) |
| **Whose** | `friend(y, x)` if the word is about two, and `have` if it isn't | |

## Other languages built from few pieces

| Language | Pieces | How it compares |
|---|---|---|
| [aUI](https://en.wikipedia.org/wiki/AUI_(constructed_language)) | 31 | The closest in spirit: space, movement, above and inside. But *life*, *feeling* and *good* are pieces too. |
| [Vuyamu](http://tfy.atspace.com/languages/vuyamu/roots.htm) | 99 | roots that are joined in a row |
| [Ygyde](https://orenwatson.be/saved/ygyde.htm) | 180 | Each letter of a word is a piece, and what they add up to is agreed on. |
| [Sona](https://en.wikipedia.org/wiki/Sona_(constructed_language)) | 375 | 360 roots and 15 helpers |
| [Kali-sise](https://arkaia.gitlab.io/www.langmaker.com/kalisiseroots.htm) | about 410 | small everyday roots |
| [Toki Pona](https://en.wikipedia.org/wiki/Toki_Pona) | about 130 | Its words are wide on purpose, and the situation says the rest. |
| [Semantic metalanguage](https://nsm-approach.net/wp-content/uploads/2022/05/Chart-of-NSM-Semantic-Primes_English_v20_May-2022.pdf) | 65 | Not made up, but looked for in real languages. |
| Latis | 16 | eight and their opposites, and all of them abstract |

**More pieces don't cure vagueness.** In all of these a compound makes sense once it's explained, but often can't be guessed. That's why Latis still has 16 atoms, although it could have more.

**What Latis does differently:** an atom always takes the same number of things, so a word is a sentence with exactly one reading, and not a row of hints. Its atoms come in opposites. And its numbers aren't extra.

[Kēlen](https://terjemar.net/kelen/relats2.php) has no verbs, only four words for how things relate, which is close to `equal` and `union`. [UNLWS](https://s.ai/nlws/) is drawn on a plane and never spoken.

**What semantic metalanguage showed:** of its 65 basic ideas, Latis could say 27 well, 23 loosely and 15 badly. The worst were *not*, *make*, *I*, *this*, *do* and *say*, and they've been rewritten since. *Some*, *more*, *word* and the emotions followed: *some* is there but isn't everything, *more* has what was there before as a part, a *word* is said and means something, but its insides don't, and most emotions say what they're about: *sad* is pain because it lost something, and *angry* wants the other to feel the pain that it made.

## Sanskrit

Sanskrit is the closest relative that Latis has, for four reasons.

**Its grammar is a program.** Pāṇini's rules build words from roots, and [try to say everything as briefly as possible](https://doi.org/10.1093/oso/9780198796800.003.0003). A specific rule beats a general one.

**Its compounds are the dictionary.** Sanskrit has names for the ways to put two words together, and `dictionary/` uses the same four:

| Sanskrit | Means | In the dictionary |
|---|---|---|
| *karmadhāraya* | it's both | words side by side: `whale = mammal excess(big) potential(in(x, sea))` |
| *tatpuruṣa* | one depends on the other | brackets: `burn = make(x, hot(y)) light(y)`, "makes *something* hot and light" |
| *bahuvrīhi* | it has something that is so | `interior x`: `fruit = seed(interior x)`, "whose inside is a seed" |
| *dvandva* | both together | `union(x, y)`: `federal = country union(x, y)`, "a country, and it and the other are one" |

**It argued about Latis' main idea.** Does meaning sit in the smallest pieces, in words or in sentences? [Pāṇini started from the pieces, Patañjali from words and Bhartṛhari from the whole sentence](https://doi.org/10.3406/hel.1998.2690). For Bhartṛhari, words are only cut out of it afterwards. The Buddhist Dignāga said that a word only means [what it excludes](https://doi.org/10.34275/kibs.2023.59.077). Latis starts from the pieces like Pāṇini, and its atoms come in opposites, which is close to Dignāga.

**It was used as a formal language.** Its logicians wrote in a [technical Sanskrit](https://openalex.org/W2414328715) made to be unambiguous, and [Rick Briggs compared the grammarians' paraphrases](https://doi.org/10.1609/aimag.v6i1.466) with the networks that AI used in 1985.

What Latis doesn't take over: endings that must agree, three genders, eight cases, and words that melt together at the edges.

## Word families

Sanskrit makes the doer, the tool and what can be done from a root in a fixed way. Latis does so too. The rules are in [`families.txt`](../words/families.txt), and the dictionary follows them. The translator also uses them for words that the dictionary doesn't have, which gives it thousands more:

| Family | It says | For example |
|---|---|---|
| who does it | `someone potential(W)` | *singer* can sing |
| what for | `tool(x, W)`, `place(x, W)` | *kitchen* is a room for cooking |
| can be done | `potential(W(y, x))` | *washable* |
| undone | `not(W(y, x))` | *unpainted* |
| not, without | `not(W)`, `without(x, W)` | *unafraid*, *fearless* |
| making so | `make(x, W(y))` | *harden* |
| again, too much | `W again`, `excess(W) bad` | *rewrite*, *oversleep* |
| undoing, badly | `end(W)`, `W bad` | *unfold*, *miscount* |
| full of it, a little | `excess(W)`, `deficit(W)` | *muddy*, *greenish* |
| the same | `W` | *discovery* is *discover*, and *illustration* is *illustrate* |

The last one is there because Latis has no nouns and verbs. English needs a new word to talk about a deed, and Latis doesn't.

## The order of atoms

People prefer words that belong together to [stand close together](https://doi.org/10.1073/pnas.1502134112). For *equal*, *union* and the like, order says nothing, so the shorter part could always come first. This is how far apart an atom and what it takes are, on average, in the whole dictionary:

| Order | Atoms apart |
|---|---|
| as it is | 2.14 |
| shorter part first | 1.99 |
| at random | 2.78 |
| longer part first | 3.59 |

The words are already close to the best order. Changing it would win 7%, but the same word would then be written in two ways, so it stays.

## Where it still copies English

- **What gets a word.** The dictionary cuts up the world where English does. It has *finger* and *toe*, and one word for every kind of *we*.
- **What a sentence is.** One English claim becomes one sentence.
- **Two pointers.** They're subject and object in most sentences, although either one can be the doer.
- **Because, although and if.** They join two claims like in English. Many languages just put the claims side by side.
