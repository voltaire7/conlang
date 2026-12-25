# The grammar of Latis

Words never change their form, and everything is a noun. So the grammar is order, and a few small signs. In this file the glyphs are written as their names. The website draws them.

## Neighbours are one thing

Most signs go through from the left side to the right side: they follow one thing. Side by side, they are about the same thing, and right is later.

| Latis | It says |
|---|---|
| old man | an old man |
| man old | the man is old |
| dog sleep | the dog sleeps |
| man become king | the man becomes king |
| child man old dead | a child, a man, old, dead: a whole life |
| two one dog | three dogs |

So *I mother* would say that I am a mother. My mother is somebody else, and that needs a sign in between: *I have mother*.

## What stands between two things

Other signs don't go through. They stand between two things, and say what passes from one to the other:

| Latis | It says |
|---|---|
| dog bite man | the dog bites the man |
| man in→ house | the man is in the house |
| house ←in man | the man in the house |
| I have mother | my mother |
| key belong woman | the woman's key |

**A thing in the middle belongs to both sides.** That's how sentences join up, with nothing between them:

| Latis | It says |
|---|---|
| woman fear dog bite man | the dog that the woman fears bites the man |
| king give woman have book | the king gives the woman a book |
| teacher know who break window | the teacher knows who broke the window |
| bite man by→ dog escape | the dog that bit the man ran away |
| dog belong man sleep | the man who has a dog is asleep |

***By→* names the one who does it, at the end.** Its lines say that something in the right one goes into the left one. Whoever stands before the deed and whoever stands after *by→* are the same, so *bite man by→ dog* begins and ends with the dog and fits anywhere. Many words are made that way: a butcher is *cut meat by→ someone*.

If a sentence begins with such a sign, it leaves open who does it: *break window* is "the window was broken".

What happens to only one thing has to be said of that one. "The man moves the stone" is *man make stone movement*: the man does something, and then the stone moves.

**In a word made of several signs, the thing it's done to stands in the same place as in a sentence:**

| Word | In a sentence |
|---|---|
| teach: *make learn* | mother make child learn: the mother teaches her child |
| feed: *give food* | girl give bird have food: the girl feeds the bird |
| bury: *put in→ ground* | we put dog in→ ground: we buried the dog |
| washable: *easy to→ wash* | shirt easy to→ wash: the shirt is washable |

Words such as *end without big*, infinite, turn around when they follow what they describe: *end without big sea* is an infinite sea, and *sea big without→ end* says that the sea is infinite.

## Links

The arrow points at what is linked. *In→*, *to→*, *from→*, *with→*, *without→*, *using→*, *by→*, *about→*, *after→*, *before→*, *because→*, *if→* and *although→* come before it, and *←in* and the others after it:

| Latis | It says |
|---|---|
| man go to→ house | he goes to the house |
| you can take bread if→ you hungry | you can take bread if you're hungry |
| winter ←in man laugh | in winter, the man laughs |

## Quotes

**Nothing marks a quote.** It works as in Cormac McCarthy's novels: after *say*, what follows is what's said, and *I* is whoever says it. If they go on for several sentences, you know who is talking from what they say.

| Latis | It says |
|---|---|
| machine say I not can fear | The machine said: "I can't be afraid." |
| man ask you is it so fear end | The man asked: "Do you fear the end?" |

*Man say man tired* is "he said that he was tired".

## Numbers and sums

Numbers side by side are added, the largest first: *16 4 one* is 21. There are signs for one, two, 4, 8, 16 and so on, up to 1,048,576.

A sum is a law: *two two* above *4*. Multiplying lets a row of one kind pass a row of another, and every meeting leaves a *one* behind. [`tools/axioms.py`](../tools/axioms.py) shows how.

## Comparing

*More* and *less* stand between two things, after what is compared:

| Latis | It says |
|---|---|
| dog old more cat | the dog is older than the cat |
| dog old less cat | the dog is less old than the cat |
| dog old same cat | the dog is as old as the cat |
| tea hotter milk | the tea is hotter than the milk. *Colder*, *as hot*, *faster*, *slower* and *as fast* are signs too |
| dog most old | the dog is the oldest |
| dog many old | the dog is very old |
| again dog | another dog |

## Laws

Two rows that both begin with an empty cell are a law. **What stands below follows from what stands above, always.**

- In the upper row, an empty cell means "and".
- In the lower row, it means "or".
- Nothing below means never.

*Wolf* above *one* is "every wolf takes something in".

## How sure it is

*Not* says that what follows isn't so. *Can*, *must* and *want* stand before what happens, and *is it so* asks. *Not can* is "it's impossible", and *not must* is "doesn't have to".

| Latis | It says |
|---|---|
| you is it so hungry | are you hungry? |
| who break window | who broke the window? |
| you want to→ unknown | what do you want? |
| must make door open | open the door! |

## As vague as you like

What you leave out stays open, and every sign that you add makes it more exact: *man laugh* is a man and laughing, whenever. *Was*, *is* and *will be* say when.

If a sentence starts with what happens to one thing, it's still about the one from the sentence before.

## Who is who

*This* is "it". *Man* and *woman* also do for *he* and *she*. *Self* is whoever does it: *woman lose key belong self* is "she lost her key".

*Called* makes a name: *wolf called* is someone called Wolf. A name that is no word gets a glyph without a word, the one that sounds most like it: Lena is *lada*, and Marie is *buri*. Its lines mean something too, but nothing that people have a word for.

## What it can't do

- **Some rows can be read in two ways.** *Woman song beautiful* is a woman who sings and is beautiful then. Say more if it's the song: *woman have song beautiful*.
- **The end of a phrase isn't marked.** *See far by→ tool* is one word made of four signs, and nothing shows where it stops.
- **What gets a word** still follows English.
