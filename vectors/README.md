# Are the atoms the real building blocks?

Short answer: they're *a* set of building blocks, not *the* set. Neural networks find other ones.

## What was measured

This was measured before many definitions were rewritten and more words were added, and `measure.py` only runs on a Mac. So the numbers would come out a little different today.

[`measure.py`](measure.py) takes 2,720 words that are both in Latis and in the word vectors that macOS has for English. It asks for the 10 nearest words of each, and counts how many are the same in both.

| Compared with the English vectors | Same neighbours |
|---|---|
| another English model from macOS | 16.1% |
| Latis, with the core words left closed | 11.7% |
| Latis, with every word taken apart into atoms | 9.9% |
| Latis, with the meanings of the core words mixed up | 9.4% |
| Latis, only counting atoms | 6.1% |
| chance | 0.4% |

So Latis agrees with English far more often than chance, and about two thirds as often as another English model does. But nearly all of that comes from **which words are made of which**. If *fear* gets the atoms of *hot*, and every other core word is mixed up as well, 9.4% are still the same. The atoms themselves add less than one point, and closing the core words works better than opening them.

A network does have directions for the atoms, but better ones for bigger ideas. This is how often one direction tells which of two words has something in it:

| In the word | Right |
|---|---|
| *animal* | 96% |
| *say*, *sign* | 90% |
| *someone* | 85% |
| *interior*, the best atom | 81% |
| *distinct*, the weakest atom | 66% |
| words picked at random | 52% |

## Are they the most fundamental?

No set is. It's like the axes of a map: you need enough of them, but you can turn them. The atoms aren't even the smallest set. With "not", one of each pair would do, and mathematics gets by with "is in" and "not both".

There are two different things to be fundamental *for*:

- **For structure** the atoms do well. Sets, numbers and geometry all came out of them, and so did tense, "can", "very" and "not".
- **For people** the building blocks are bigger. Linguists who compared languages ended up with about 65, such as *someone*, *want*, *say* and *good* ([Goddard and Wierzbicka](https://doi.org/10.1075/slcs.60)). In English dictionaries, [about 1% of the words](https://doi.org/10.1111/tops.12211) are enough to define all others, and there are very many ways to choose them. That fits the numbers above.

A draft of such a middle layer is in [`ideas.txt`](../words/ideas.txt). Its 60 ideas can say 97.4% of the dictionary as it is now. When it was first measured they could say 97.9%, and 60 common words picked at random 61% to 69%. Only knowing which of the 60 are in a word gives 10.1% of the same neighbours, almost as much as all of its atoms. But it doesn't bring Latis closer to English: with the 60 left closed it's still 12.0%, and 60 random words do about as well (11.7% to 12.1%).

## Would they work as vectors?

Not by adding them up. Then *mother* and *child* are almost the same, because they have the same atoms in other places, and 129 words can't be told apart at all. An atom has to act on what it takes, like a matrix and not like an arrow. [Tensor products](https://openalex.org/W2100839956) and [similar methods](https://doi.org/10.1162/neco_a_00467) do that with ordinary vectors, so a network could hold Latis exactly.

## Is it what the Platonic Representation Hypothesis expects?

[That hypothesis](https://doi.org/10.48550/arxiv.2405.07987) says that networks grow towards the same picture of the world, whatever they learn from. It's about **which things are close to each other**, not about which axes are used. So it would never pick out these 16 atoms, or any others. If Latis is on the right track, its neighbours should match, and they do in part.

It's still debated. A [recent check](https://doi.org/10.48550/arxiv.2611.12869) found that the match between text and images holds up, but stays far behind the match between two models of the same kind.

## Don't trust this too much

- A language model wrote the definitions, and it learned from English. So part of the match with English was put in by hand.
- Both English models come from Apple, and may share their training text. That makes 16.1% look better than it should.
- Only English was tried, and only the 10 nearest words.
