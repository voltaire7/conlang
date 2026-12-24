# The grammar of Latis, next to other languages

What each part of grammar does in Latis, where the idea is also found, and where Latis still copies English. The translator follows these rules. How it sounds and how people are named is in the README.

| Feature | In Latis | Compare |
|---|---|---|
| **Kinds of words** | There's one kind. Every word is a claim, and can stand for a thing, a quality or an event. | Straits Salish and Mundari were said to be like this, but [that is disputed](https://doi.org/10.1515/lity.2005.9.3.351) |
| **Order in a word** | A common word is one glyph, and a rare one is a row of ideas. They go from the special to the general: *far, see, tool* is a telescope. In its definition, an atom comes before what it takes. | English compounds, and Polish notation |
| **Order in a sentence** | Free. All words of a sentence are true at once. | Sanskrit, where endings and not order say who does what |
| **Who does what** | Two pointers, *x* and *y*. Every word has a usual shape: *man* is about one thing, *see* about two, *want* about someone and a clause. Signs in front of the word say what differs from that. | the valency of verbs, in every language |
| **Names, counts** | Numbers below zero name someone, numbers above it count. | [Lojban](https://lojban.org/publications/cll/) also keeps the two apart |
| **I, you, here, now, this** | All made from −1, "what is being said now". *I* give it off, and it will be in *you*. | semantic metalanguage takes *I*, *you* and *this* as [three of its 65 basic ideas](https://nsm-approach.net/wp-content/uploads/2022/05/Chart-of-NSM-Semantic-Primes_English_v20_May-2022.pdf) |
| **Everyone else** | An atom on a pointer: `exterior x` is where, `predecessor exterior x` is from where, `successor exterior x` is to where, `interior y` is what someone gets. | Pāṇini's six *kārakas*: doer, goal, means, receiver, source and place |
| **Voice** | The script turns the glyph upside down. In captions, the pointers are swapped: `find` is "it found the other" and `find(y, x)` is "it was found". `hear(x, x)` is "hears itself". | Sanskrit's active, passive and middle |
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
| **Punctuation** | An empty cell ends a sentence, and that's all. A question and a command start with a sign of their own, and every word says how many clauses follow it. | Polish notation |
| **Questions** | All the answers: `or(old, not(old))` is "is it old?". The script has a sign for that. For *who*, a pointer is `unknown`. | [questions as sets of answers](https://doi.org/10.1093/oso/9780198814788.003.0009) |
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

[Kēlen](https://terjemar.net/kelen/relats2.php) has no verbs, only four words for how things relate, which is close to `equal` and `union`. [UNLWS](https://s.ai/nlws/) is drawn on a plane and never spoken, so it's the closest relative of the script.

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

Sanskrit makes the doer, the tool and what can be done from a root in a fixed way. Latis does so too. The rules are in [`families.txt`](families.txt), and the dictionary follows them. The translator also uses them for words that the dictionary doesn't have, which gives it thousands more:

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
