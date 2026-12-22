# The grammar of Latis, next to other languages

What each part of grammar does in Latis, where the idea is also found, and where Latis still copies English. The translator follows these rules. There are no sounds and no names of people here.

| Feature | In Latis | Compare |
|---|---|---|
| **Kinds of words** | There's one kind. Every word is a claim, and can stand for a thing, a quality or an event. | Straits Salish and Mundari were said to be like this, but [that is disputed](https://doi.org/10.1515/lity.2005.9.3.351) |
| **Order in a word** | An atom comes before what it takes. | verb-first languages, and Polish notation |
| **Order in a sentence** | Free. All words of a sentence are true at once. | Sanskrit, where endings and not order say who does what |
| **Who does what** | Two pointers, *x* and *y*. | |
| **Everyone else** | An atom on a pointer: `exterior x` is where, `predecessor exterior x` is from where, `successor exterior x` is to where, `interior y` is what someone gets. | Pāṇini's six *kārakas*: doer, goal, means, receiver, source and place |
| **Voice** | Swap the pointers: `find` is "it found the other" and `find(y, x)` is "it was found". `hear(x, x)` is "hears itself". | Sanskrit's active, passive and middle |
| **He, she and it** | A number says who a pointer is, until a new number comes. The one being talked about keeps its pointer, even when the other one acts. | the [near and far "he"](https://wikipedia.com/wiki/Obviative) of Algonquian languages, [places in the air](https://doi.org/10.1017/s0332586500002596) in sign languages, and *anuvṛtti*, where a word in one of Pāṇini's rules carries over to the next |
| **Tense** | `predecessor(…)` and `successor(…)`, on any claim. In a story the past goes without saying, and only what came before that is marked. | [Chinese has no tense](https://doi.org/10.1093/jos/ffh033) |
| **Can, may** | `potential(…)` | |
| **Will, should** | `successor(…)`, and `want(x, …)` for what someone is after | |
| **Not** | Turn the first atom into its opposite. "Not both" becomes "not one, or not the other". | |
| **Questions** | All the answers: `or(old, not(old))` is "is it old?". For *who*, a pointer is `unknown`. | [questions as sets of answers](https://doi.org/10.1093/oso/9780198814788.003.0009) |
| **Very, hardly** | `excess(…)` and `deficit(…)`, on any claim: `excess(fly)` is "flies a lot" | |
| **Bigger than** | "This one is big, that one is small." | [one of the most common ways](https://doi.org/10.1111/lnc3.70016) in the world's languages |
| **One, two, many** | Only if it matters: `many`, or a number | Sanskrit has one, two and many, and always has to choose |
| **A, the** | None. A new number is someone new, and an old number is someone known. | Sanskrit and Latin have none either |
| **He or she** | None. *Woman* is a word like any other. | |
| **Thinks, says** | `have(x, …)` is "in it is that …", and `declare(x, …)` is "what it gives off is that …" | |
| **How you know** | Optional: put `see`, `hear` or `believe` around a claim. | [a quarter of all languages](https://openalex.org/W1786932231) make you say it. Pāṇini has a past tense for [what you didn't see yourself](https://doi.org/10.1075/sl.18031.gre) |
| **Whose** | `friend(y, x)` if the word is about two, and `have` if it isn't | |

## Sanskrit

Sanskrit is the closest relative that Latis has, for four reasons.

**Its grammar is a program.** Pāṇini's rules build words from roots, and [try to say everything as briefly as possible](https://doi.org/10.1093/oso/9780198796800.003.0003). A specific rule beats a general one.

**Its compounds are the dictionary.** Sanskrit has names for the ways to put two words together, and `dictionary/` uses the same four:

| Sanskrit | Means | In the dictionary |
|---|---|---|
| *karmadhāraya* | it's both | words side by side: `whale = animal in(x, sea) excess(big)` |
| *tatpuruṣa* | one depends on the other | brackets: `burn = make(x, hot(y)) light(y)`, "makes *something* hot and light" |
| *bahuvrīhi* | it has something that is so | `interior x`: `fruit = seed(interior x)`, "whose inside is a seed" |
| *dvandva* | both together | `union x y`, as in `merging` and `we` |

**It argued about Latis' main idea.** Does meaning sit in the smallest pieces, in words or in sentences? [Pāṇini started from the pieces, Patañjali from words and Bhartṛhari from the whole sentence](https://doi.org/10.3406/hel.1998.2690). For Bhartṛhari, words are only cut out of it afterwards. The Buddhist Dignāga said that a word only means [what it excludes](https://doi.org/10.34275/kibs.2023.59.077). Latis starts from the pieces like Pāṇini, and its atoms come in opposites, which is close to Dignāga.

**It was used as a formal language.** Its logicians wrote in a [technical Sanskrit](https://openalex.org/W2414328715) made to be unambiguous, and [Rick Briggs compared the grammarians' paraphrases](https://doi.org/10.1609/aimag.v6i1.466) with the networks that AI used in 1985.

What Latis doesn't take over: endings that must agree, three genders, eight cases, and words that melt together at the edges.

## The order of atoms

People prefer words that belong together to [stand close together](https://doi.org/10.1073/pnas.1502134112). For *equal*, *union* and the like, order says nothing, so the shorter part could always come first. This is how far apart an atom and what it takes are, on average, in the whole dictionary:

| Order | Atoms apart |
|---|---|
| as it is | 2.18 |
| shorter part first | 2.02 |
| at random | 2.77 |
| longer part first | 3.52 |

The words are already close to the best order. Changing it would win 8%, but the same word would then be written in two ways, so it stays.

## Where it still copies English

- **What gets a word.** The dictionary cuts up the world where English does. It has *finger* and *toe*, and one word for every kind of *we*.
- **What a sentence is.** One English claim becomes one sentence.
- **Two pointers.** They're subject and object in most sentences, although either one can be the doer.
- **Because, although and if.** They join two claims like in English. Many languages just put the claims side by side.
