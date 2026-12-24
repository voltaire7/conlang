# How a glyph can compute its own meaning: lines that change points

Marks used below: **[measured]** = counted by code over all legal shapes. **[argued]** = reasoning. **[guess]** = no evidence. **No reader, human or model, has tested any of this yet.** Whether an example "fits" is the judgement of the one who made it.

Scripts, all in `/tmp/claude-0/s/127178390579/scratchpad/rethink1/`: `procs.py` (the six procedures), `measure.py` (the numbers, 26 s), `states.py`, `examples.py` (the search), `readings.json` (38 readings, ready for a blind test). Drawings of all examples: `01 examples.svg` in this folder.

## What could "a line changes the value of the other points on it" mean exactly?

### Takeaway
Six fixed procedures were worked out and coded. The one to take is **path**: the nine points are moments × places, and a line carries what is at one point to the other. Its whole table is six words, it needs no reading order, and opposites fall out as mirror images.

### Cited Findings
- People read a line in a diagram as a path that links two points and so as a relation between them; the same simple figure takes its exact sense from context — [Tversky, Semantics, syntax and pragmatics of graphics](https://www.tc.columbia.edu/faculty/bt2158/faculty-profile/files/ersky_Semanticssyntaxandpragmaticsofgraphics.PDF) (from a search excerpt; the paper itself wasn't opened)
- Formal semantics for pictures by their spatial relations exist since the 1980s: geometric symbols and relations are read as first-order relations — [Pineda 1988](https://doi.org/10.2312/egtp.19881013); a spatial logic does the same for visual languages — [Haarslev 1995](https://doi.org/10.1109/vl.1995.520804) (abstracts only)

### Inferences

**The table that five of the procedures share.** So that only the procedure differs, all but the compass use the same nine points: column × row.

| | before | now | after |
|---|---|---|---|
| **outside** | before outside | now outside | after outside |
| **edge** | before edge | now edge | after edge |
| **inside** | before inside | now inside | after inside |

Inside is the idea itself and what it holds. Outside is everything else. The edge is where the two meet. The nine meanings aren't picked one by one: they're the product of two rows of three words.

**The six procedures.** S is a shape: a set of lines {p, q}. A point p has a column x and a row y, each 0 to 2. deg(p) is the number of lines at p.

| | Procedure | Definition | What a line does to a point |
|---|---|---|---|
| 0 | **Compass** (today) | Root the tree at the centre. The meaning is the set of all direction paths from the root. Table: 8 directions | Nothing. Points mean nothing |
| 1 | **Count** | value(p) = deg(p), 0 to 3, read as none, little, some, much | Raises both its ends by one |
| 2 | **Flip** | on(p) = deg(p) mod 2. The meaning is the set of points that are on | Switches both its ends |
| 3 | **Narrow** | Take off all ends again and again until one or two points are left: the head (of two, the higher, then the more left). Every line points towards the head, and its outer end narrows its inner end | The outer point changes the inner one, like *telescope* = far see tool |
| 4 | **Spread** | Each point starts as (x − 1, y − 1), and adds the pairs of its neighbours to its own, once | Its ends add each other's numbers |
| 5 | **Path** | The meaning is the set of statements {(when, where) of p → (when, where) of q}, with the earlier end first. Level: it stays there. Slanted: it moves. Upright: at that one moment both places are one | Says how what is at the point got there, or where it goes |

**What path does to the value of a point.** No line has a hand-picked meaning; it follows from the two words that change between its ends. The value of a point then follows from its lines. *After outside* on its own is only a place. With a level line it's "**still** outside", with a slanted line "**got** outside", with an upright line "**reaches** outside", and with no line at all nothing is said about it. In general:

| Lines to earlier points | Lines to later points | The point is where something |
|---|---|---|
| 0 | 1 | starts |
| 1 | 0 | ends up |
| 1 | 1 | passes |
| 0 or 1 | 2 or more | splits |
| 2 or more | 0 or more | meets |
| any | any, plus an upright line | also is joined to another place at that moment |

So "end, corner, crossing of three" mean something without being given a meaning. [measured] The centre can get 16 such values, the middle of the top and bottom side 13, the middle of the left and right side 8, and each corner 5.

**Looked at and dropped.** (a) Nine free meanings with one hand-picked operator per direction: it's the same set of statements as path, but the table grows from 6 entries to 13 (9 points and 4 operators), against rule 4. (b) Letting values spread until nothing changes: a glyph is joined up, so every point ends up holding everything. (c) Only the total of spread: [measured] 149 meanings for 12,098 shapes.

### Gaps
- Whether *inside / edge / outside* beats other rows of three, such as *less / same / more*, wasn't tested with readers. Both would work with the same procedure.

## What did the code measure for each procedure?

### Takeaway
Path and narrow give every shape its own meaning. Of these two, only path keeps every old statement when you add a line, and needs no tie-breaker. It pays with length: its readings are over twice as long as the compass's.

### Cited Findings
All from `measure.py`; there's no outside source. 12,098 shapes, 11,278 of them through the centre. 32,316 pairs differ by one added line, 131,716 by one moved line.

| [measured] | Compass | Count | Flip | Narrow | Spread | **Path** |
|---|---|---|---|---|---|---|
| Shapes it can read | 11,278 | 12,098 | 12,098 | 12,098 | 12,098 | **12,098** |
| Different meanings | 11,278 | 8,032 | 254 | 12,098 | 11,438 | **12,098** |
| Shapes that share their meaning | 0% | 53.5% | 100% | 0% | 10.7% | **0%** |
| Most shapes with one meaning | 1 | 10 | 106 | 1 | 3 | **1** |
| Bits held | 13.46 | 12.74 | 7.87 | 13.56 | 13.45 | **13.56** |
| Meaning changed by one added line (0 to 1) | 0.16 | 0.16 | 0.42 | 0.23 | 0.34 | **0.16** |
| Meaning changed by one moved line | 0.48 | 0.22 | 0.56 | 0.49 | 0.54 | **0.28** |
| Difference between two random shapes | 0.91 | 0.50 | 0.70 | 0.89 | 0.92 | **0.79** |
| An added line leaves all old statements true | 100% | 100% | 45% | 76% | 7% | **100%** |
| Words in the English reading, middle case / longest | 8 / 20 | 21 / 27 | 8 / 16 | 14 / 18 | 28 / 36 | **21 / 35** |
| The same for shapes of 3 or 4 lines | 5 | 15 | 8 | 10 | 20 | **16** |

How it's counted: a meaning is a set of statements (for count, amounts), and the difference is 1 − shared / all. Bits are the entropy when all shapes are equally likely. The word counts depend on how the program words things ("before joined inside to outside" is five words).

- [measured] **Two readings for one shape.** Narrow has two possible heads in 5,956 of 12,098 shapes (49%), so it needs an arbitrary tie-breaker, and an added line moves the head in 24% of cases. The compass has to be read from the centre outwards: 11,258 of its 11,278 shapes have a path that turns, where "less of what's after" and "after, then less" are different things. Path has one set of statements for each shape, and their order doesn't matter.
- [measured] **Path, read carelessly.** If a reader only notes which places are one at each moment and what becomes what, and not where exactly a line is attached, 4,540 meanings are left (11.7 bits), with at most 28 shapes for one meaning. That's the realistic amount for a quick look [argued].
- [measured] **Straight runs.** Read as straight strokes, a glyph has 5 in the middle case, 8 at most.
- [measured] **More exact by adding.** The 60 shapes with three lines each sit inside 30 to 538 bigger legal shapes (middle case 114). 3,348 shapes are full: no line can be added.

**Turning and mirroring** [measured]. All 12,098 shapes stay legal under every turn and mirror.

| | Path | Compass |
|---|---|---|
| Mirror left–right | Exactly *before* ↔ *after*: the same thing undone. Checked for all shapes | Also swaps *more* with *really is*: nonsense |
| Mirror up–down | Exactly *inside* ↔ *outside*: the same thing from the other side. Checked for all shapes | Swaps *more* with *could be*: nonsense |
| Half turn | Both at once: undone, and from the other side | The opposite |
| Quarter turn | Swaps time and place: no useful meaning | Shuffles the directions: no useful meaning |
| Shapes that are their own mirror image | 48 left–right, 48 up–down, 2 of them both | – |

Count, flip and narrow have the same mirrors if they use the same nine points, since the mirrors come from the table.

### Inferences
- **An opposite falls out without being listed, and there are two kinds** [argued]. *Know* undone is *forget*; *know* with the sides swapped is *tell*. Ordinary languages have both kinds as well: *open / close* undoes, *give / take* swaps sides. Half a turn is no longer the opposite. The straight slanted line stays the same after half a turn: "I give to you", undone and seen from you, is still giving.
- **The 48 shapes that look the same left–right say the same forwards and backwards**, such as *big*, *house* and *hit*, so there's nothing to undo. All but two of them still have the up–down opposite, such as *big* and *small*.
- **Rule 3 holds exactly**: leaving out a line only says less, never something else. That's true for path, compass and count, and false for flip, narrow and spread.
- **A checker gets less than it might hope for** [argued]. Lines only claim, and never deny. Two glyphs can't contradict each other by their lines alone. The smallest fixed rule that would give contradictions: a glyph and its left–right or up–down mirror can't both be so of the same thing.

### Gaps
- Word counts say how long a reading is, not how hard it is.
- The difference measure treats all statements as equally far apart: *edge* and *inside* count as no closer than *outside* and *inside*.

## Can a person do it in their head, and in what order?

### Takeaway
Path probably can be read in a few seconds, left to right, because it's like following a line in a graph. That's argued, not tested. The real risk is confusing mirror images.

### Cited Findings
- About 1,200 children and adults drew time in the direction of their writing: left to right in English, right to left in Arabic, Hebrew in between. *More* and *better* went upwards everywhere — [Tversky, Kugelmass & Winter 1991](https://doi.org/10.1016/0010-0285(91)90005-9)
- Left–right mirror images are harder to tell apart than up–down ones, also for adults — [Sekuler & Houlihan 1968](https://doi.org/10.1080/14640746808400151). 4- to 6-year-olds confuse both kinds, left–right ones more often — [Uehara 2013](https://doi.org/10.4236/psych.2013.410104)
- Infants' first concepts are proposed to be built from a small set of spatial ideas such as containment and path — [Mandler & Pagán Cánovas 2014](https://www.cambridge.org/core/journals/language-and-cognition/article/on-defining-image-schemas/DB4507D1AABC18DA966FB807B3D21A8A), [Mandler 2012](https://pages.ucsd.edu/~jmandler/abstract/SpatialFoundationsPublished.pdf) (abstract and search excerpts only; it's a theory, not a settled fact)

### Inferences
What a reader has to do [argued]:

| Procedure | Work in the head | Verdict |
|---|---|---|
| Compass | Find the centre, walk each branch, remember where it split | Possible. 820 shapes can't be read |
| Count | Look at up to nine points, count lines up to 3 | Easy, but it yields a list of amounts that no one can picture |
| Flip | The same, odd or even | Easy, but every meaning is shared, by 48 shapes on average |
| Narrow | Take the ends off in rounds to find the head, then read inwards | Slow, and half of the shapes have two candidates |
| Spread | Add pairs of numbers for up to nine points | Not in the head |
| Path | Go from left to right; for each stroke say where it is and where it goes | Six words to know, 5 strokes in the middle case. A few seconds after practice [guess] |

- The order doesn't matter for path, but left to right is the natural one, since the columns are time. The match with English writing direction is a convention; an Arabic reader might expect the reverse.
- *Outside* on top and *inside* at the bottom is arbitrary. A mild reason for it: something that comes out and grows goes up, and people put *more* upwards.
- Path makes left–right mirrors carry the opposite in time, so it leans on just the difference that people find hardest. *Give* read as *receive* is a real danger. The compass has a milder form of it.

### Gaps
- No timing data and no human or model readers. `readings.json` can go straight into a "which of five" test like the earlier ones.

## What do the nine points mean in the best version, and does it work for ordinary ideas?

### Takeaway
It works well for what happens and badly for things. Of the twelve ideas that the research question named, 4 fit, 7 fit loosely and 1 fails.

### Cited Findings
From `examples.py`. For each idea its wanted lines were written down first, coldly: what goes from where to where. The program then took the smallest legal shape that has them and differs by at least two lines from all others, or mirrored an earlier sign. Of the 38, 19 were searched and 19 are mirrors. Only two searched shapes needed lines that nobody asked for: *life* one, *stone* two.

```
give     take     receive  lose     know     forget   tell     learn
· · o    o-o ·    o · ·    · o-o    o · ·    · · o    o-o-o    o-o-o
   /      \        \          /     |            |    |            |
· o ·    · o ·    · o ·    · o ·    o · ·    · · o    o · ·    · · o
 /          \        \      /       |            |    |            |
o-o ·    · · o    · o-o    o · ·    o-o-o    o-o-o    o · ·    · · o

fire     eat      see      speak    meet     split    make     destroy
o · o    o · ·    o · o    · · o    o · ·    · · o    o · o    o · o
 \ /      \        \ /        /      \          /      \  |    |  /
· o ·    · o ·    · o ·    · o ·    · o-o    o-o ·    · o-o    o-o ·
 /        / \        \      / \      /          \      /  |    |  \
o · ·    o · o    · · o    o · o    o · ·    · · o    o · o    o · o

life     sun      death    birth    grow     shrink   big      small
o · ·    · · o    · · o    o · ·    · · o    o-o ·    o-o-o    · o ·
 \          /         |    |            |      |        |        |
o o ·    · o o    · · o    o · ·    · o-o    · o-o    · o ·    · o ·
|  \      /  |       /      \         |          |      |        |
o-o-o    o-o-o    o-o ·    · o-o    o-o ·    · · o    · o ·    o-o-o

water    burst    time     tool     house    visit    trip     war
o-o ·    · o-o    o · ·    · · o    o-o-o    o · o    o-o-o    o o ·
  |        |      |            |      |      |   |    |   |     \|\
· o ·    · o ·    o-o-o    o-o-o    · o ·    o · o    o · o    · o o
  |        |          |    |          |      |   |    |   |     / /
· o-o    o-o ·    · · o    o · ·    o-o-o    o-o-o    o · o    o o ·

want     hit      think    stone    wave     dog
· o ·    o · o    · o ·    o · ·    · o ·    · o ·
  |\      \ /       |      |         / \      / \
· o o    · o ·    · o ·    o-o-o    o · o    o · o
  | |      |       / \     |           /     |
o-o o    · o ·    o · o    o-o-o    · o ·    o-o-o

```
(`o` is a point with a line, `·` one without. Columns: before, now, after. Rows: outside, edge, inside.)

**LR** = mirrored left–right (undone), **UD** = mirrored up–down (other side), **both** = half a turn. *Program's reading* is made by code from the shape alone. *In short* was written by hand.

| Idea | Program's reading | In short | Value of each point | Fit | From |
|---|---|---|---|---|---|
| give | inside until now, inside to outside | part stays inside, part goes out | before inside: start, split; now edge: pass; now inside: end; after outside: end | fits | search |
| take | outside until now, outside to inside | something outside goes in | before outside: start, split; now outside: end; now edge: pass; after inside: end | fits | give UD |
| receive | outside to inside, inside from now on | from outside it comes to what is inside | before outside: start; now edge: pass; now inside: start; after inside: meet | fits | give LR |
| lose | inside to outside, outside from now on | from inside it goes to what is outside | before inside: start; now outside: start; now edge: pass; after outside: meet | fits | give both |
| know | before joined inside to outside, always inside | it came in before, and is inside always | before outside: joined; before edge: joined; before inside: start, joined; now inside: pass; after inside: end | fits | search |
| forget | always inside, after joined inside to outside | inside always, and after that it's out | before inside: start; now inside: pass; after outside: joined; after edge: joined; after inside: end, joined | fits | know LR |
| tell | before joined inside to outside, always outside | it came from inside, and is outside always | before outside: start, joined; before edge: joined; before inside: joined; now outside: pass; after outside: end | fits | know UD |
| learn | always outside, after joined inside to outside | outside always, and after that it's in | before outside: start; now outside: pass; after outside: end, joined; after edge: joined; after inside: joined | fits | know both |
| fire | first outside to edge, inside to outside | outside and inside meet at the edge, and go out | before outside: start; before inside: start; now edge: meet, go on; after outside: end | fits | search |
| eat | first inside to edge, outside to inside | outside and inside meet, and it ends up inside | before outside: start; before inside: start; now edge: meet, go on; after inside: end | fits | fire UD |
| see | outside to inside, then edge to outside | what comes from outside goes back out, and in | before outside: start; now edge: split; after outside: end; after inside: end | loose | fire LR |
| speak | inside to outside, then edge to inside | what comes from inside goes out, and stays in | before inside: start; now edge: split; after outside: end; after inside: end | loose | fire both |
| meet | first inside to edge, first outside to edge, edge from now on | two become one edge | before outside: start; before inside: start; now edge: meet, go on; after edge: end | fits | search |
| split | edge until now, then edge to outside, then edge to inside | one edge becomes two | before edge: start; now edge: split; after outside: end; after inside: end | fits | meet LR |
| make | first inside to edge, first outside to edge, edge from now on, after joined inside to outside | two meet, and then there's one whole | before outside: start; before inside: start; now edge: meet, go on; after outside: joined; after edge: end, joined; after inside: joined | fits | search |
| destroy | before joined inside to outside, edge until now, then edge to outside, then edge to inside | a whole falls into two | before outside: joined; before edge: start, joined; before inside: joined; now edge: split; after outside: end; after inside: end | fits | make LR |
| life | before joined inside to edge, always inside, outside to inside | it stays, and takes in | before outside: start; before edge: joined; before inside: start, joined; now edge: pass; now inside: pass; after inside: meet | fits | searched, 1 line added: be-bi |
| sun | inside to outside, always inside, after joined inside to edge | it stays, and gives off | before inside: start, split; now edge: pass; now inside: pass; after outside: end; after edge: joined; after inside: end, joined | fits | life LR |
| death | inside until now, then inside to edge, after joined edge to outside | inside until now, then out | before inside: start; now inside: pass; after outside: joined; after edge: end, joined | fits | search |
| birth | before joined edge to outside, first edge to inside, inside from now on | from outside to the edge, inside from now on | before outside: joined; before edge: start, joined; now inside: pass; after inside: end | fits | death LR |
| grow | inside until now, now joined inside to edge, edge from now on, after joined edge to outside | further out at every step | before inside: start; now edge: start, joined; now inside: end, joined; after outside: joined; after edge: end, joined | fits | search |
| shrink | outside until now, now joined edge to outside, edge from now on, after joined inside to edge | further in at every step | before outside: start; now outside: end, joined; now edge: start, joined; after edge: end, joined; after inside: joined | fits | grow UD |
| big | always outside, now joined inside to outside | reaches from inside to outside, always out there | before outside: start; now outside: pass, joined; now edge: joined; now inside: joined; after outside: end | loose | search |
| small | always inside, now joined inside to outside | reaches out, but always in there | before inside: start; now outside: joined; now edge: joined; now inside: pass, joined; after inside: end | loose | big UD |
| water | outside until now, now joined inside to outside, inside from now on | outside, falls through, inside | before outside: start; now outside: end, joined; now edge: joined; now inside: start, joined; after inside: end | loose | search |
| burst | inside until now, now joined inside to outside, outside from now on | inside, breaks through, outside | before inside: start; now outside: start, joined; now edge: joined; now inside: end, joined; after outside: end | fits | water UD |
| time | before joined edge to outside, always edge, after joined inside to edge | always at the edge; open before, settled after | before outside: joined; before edge: start, joined; now edge: pass; after edge: end, joined; after inside: joined | loose | search |
| tool | before joined inside to edge, always edge, after joined edge to outside | from inside, along the edge, to outside | before edge: start, joined; before inside: joined; now edge: pass; after outside: joined; after edge: end, joined | loose | time UD |
| house | always inside, always outside, now joined inside to outside | always an outside, always an inside, one way between | before outside: start; before inside: start; now outside: pass, joined; now edge: joined; now inside: pass, joined; after outside: end; after inside: end | loose | search |
| visit | before joined inside to outside, always inside, after joined inside to outside | in, stay, out | before outside: joined; before edge: joined; before inside: start, joined; now inside: pass; after outside: joined; after edge: joined; after inside: end, joined | fits | search |
| trip | before joined inside to outside, always outside, after joined inside to outside | out, stay, in | before outside: start, joined; before edge: joined; before inside: joined; now outside: pass; after outside: end, joined; after edge: joined; after inside: joined | fits | visit UD |
| war | first inside to edge, first outside to edge, now joined edge to outside, then inside to edge, then outside to edge | they meet, part, and meet again | before outside: start; before inside: start; now outside: start, joined; now edge: meet, joined; now inside: start; after edge: meet | loose | search |
| want | inside until now, now joined inside to outside, then outside to edge, after joined inside to edge | from inside it reaches out, and it's to come in | before inside: start; now outside: start, joined; now edge: joined; now inside: end, joined; after edge: end, joined; after inside: joined | loose | search |
| hit | first outside to edge, now joined inside to edge, then edge to outside | comes to the edge, bounces back, and is felt inside | before outside: start; now edge: pass, joined; now inside: joined; after outside: end | fits | search |
| think | first inside to edge, now joined edge to outside, then edge to inside | goes from inside to the edge and back in | before inside: start; now outside: joined; now edge: pass, joined; after inside: end | loose | hit UD |
| stone | before joined inside to outside, always inside, always edge | the edge stays, the inside stays | before outside: joined; before edge: start, joined; before inside: start, joined; now edge: pass; now inside: pass; after edge: end; after inside: end | loose | searched, 2 lines added: bo-be be-bi |
| wave | first edge to outside, then inside to edge, then outside to edge | out and in around the edge | before edge: start; now outside: pass; now inside: start; after edge: meet | loose | search |
| dog | before joined inside to edge, first edge to outside, always inside, then outside to edge | stays, goes out, comes back | before edge: start, joined; before inside: start, joined; now outside: pass; now inside: pass; after edge: end; after inside: end | poor | search |

[measured] These readings have 11.5 words in the middle case and at most 21, for 4 lines in the middle case.

**The same shape in all six procedures** (`give`):

| Procedure | Reading |
|---|---|
| Compass | more, less, after |
| Count | some before inside and now edge, little now inside and after outside |
| Flip | now inside, after outside |
| Narrow | now inside, before inside, after outside: now edge |
| Spread | before inside −1 2, now edge 0 0, now inside −1 2, after outside 1 −1 |
| Path | inside until now, inside to outside |

### Inferences
- **An unbiased look.** The full list was partly picked because it works. The list in the research question wasn't. Fits: *fire, death, give, know*. Loose: *water, house, big, want, time, war, tool*. Fails: *dog*. By my own judgement the full list has 24 fits, 13 loose and 1 failure, but 19 of the 38 are mirrors and come almost for free.
- **Things are the weak spot.** Nine points of time and place can say what a thing does, not what kind of thing it is. No procedure over nine points can: a dog and a cat do the same with their inside and outside. Such words need several glyphs (*life* plus what narrows it).
- **One reading fits many ideas.** The L-shape for *know* is just as well *have*, *remember* or *move in*. Rule 3 allows that. Which one it is has to come from the glyphs around it. That's a real loss if single glyphs should be words.
- **It's cold.** *Know*, *have* and *swallow* are one figure: something came in and stays. Nobody is needed for it.
- **Time and place aren't enough for what isn't so.** There's no *could be*, *more* or *not*. [measured] Of the 911 signs today, only 125 get by with before, after, around and inside; 27% of all their steps are more, less, could be or really is. *Want* is the clearest loss: the best that path can say is "it reaches out, and it's to come in".
- **Touching all four sides now means something**: every glyph has a before and an after, an outside and an inside. The shape rule was only about looks until now.

**Recommendation: path.** Six words, one sentence: *a line carries what is at one point to the other*. Read left to right. Mirror it to undo it or to swap the sides. Use single glyphs for happenings and changes, and rows of glyphs for things.

**What speaks against it:** left–right mirrors are easy to confuse; amounts and possibilities are gone; things are loose; lines can't deny; readings are longer than the compass's. If a blind test shows that it reads worse than the compass, the mirrors and the six-word table are still worth keeping, and I'd next try *less / same / more* as the rows.

### Gaps
- The wanted lines of each idea are still one person's (model's) description. The procedure is fixed; choosing which statement stands for *water* is not. Two describers may well choose differently, and that wasn't measured.
- Whether *war* or *time* is recognisable at all is open.

## What precedents exist, and what do they teach?

### Takeaway
Position and direction can carry meaning, and small sets of basic movements have been tried before. None of the precedents shows that people can infer a word from such parts without being taught.

### Cited Findings
- **Blissymbols**: size, orientation and the relation to a "skyline" and "earthline" change a symbol's meaning. The signs had no systematic definitions, and trained users read some of them differently from what Bliss meant — [Wikipedia, Blissymbols](https://en.wikipedia.org/wiki/Blissymbols) (secondary; the official rules PDF couldn't be opened)
- **Geomancy**: a figure is four rows of one or two points. Adding two figures compares them row by row, odd or even, so a new figure is computed from old ones. Turning all rows into their opposite gives a figure of opposite meaning; swapping the rows gives another kind of opposite — [Wikipedia, Geomantic figures](https://en.wikipedia.org/wiki/Geomantic_figures)
- **I Ching**: meaning comes from the place of each line in a stack of six, and changing or swapping lines turns one hexagram into another. The many methods gave commentators "the liberty to inject a broad range of alternatives" — [Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/archives/spr2022/entries/chinese-change/)
- **Peirce's existential graphs**: whether they can be read in several ways is disputed. Shin says so; her argument is called circular by [Bellucci & Pietarinen 2016](https://doi.org/10.1017/s1755020315000362). [Schlimm & Waszek 2020](https://openalex.org/W7011823777) show that they can be parsed in only one way although they aren't written in a row, and that several translations are possible in any such notation
- **Conceptual dependency**: verbs are broken down into 11 or so basic acts, such as moving something, passing it on, taking it in and pushing it out — [Schank 1975](https://aclanthology.org/T75-2008/), [course notes](https://www.cs.utexas.edu/~novak/cs381k314.html)
- **Hangul**: an added stroke marks a sound with a puff of air, and similar letters do have similar sounds, measurably — [Jee, Tamariz & Shillcock 2023](https://doi.org/10.5539/ach.v15n1p25). But learners who weren't told the system did no better with the real letters than with shuffled ones — [Jee, Tamariz & Shillcock 2025](https://doi.org/10.36824/2022-graf-jeeh)

### Inferences
- **Geomancy is procedure 2** (odd and even), and it has the same two kinds of opposites that path has. It works with 16 figures. Over 12,098 shapes, flip shows its limit: 254 meanings.
- **I Ching**: several ways to derive a meaning means that anything can be read into a sign. So there should be one procedure, without tie-breakers. That speaks against narrow, and against adding a second way to read a glyph.
- **Peirce**: a drawing without a reading order can still have exactly one meaning, if it's a fixed set of parts. Path is built that way.
- **Schank**: taking in, pushing out and passing on are the same movements as *eat*, *speak* and *give* here. It was made for verbs, which matches where path works and where it doesn't [argued].
- **Hangul is the warning**: a system in the shapes doesn't help by itself. It has to be taught, so the six words and the one sentence must stand in front.
- **Bliss**: a sign needs its place in a frame. Glyphs that touch all four sides always show their frame.

### Gaps
- Heptapod-like writing: nothing was searched, and no claim is made.
- Cellular automata and visual programming weren't searched either. Spread stands in for the first in the measurements.
- I found no study of a writing system in which lines on a fixed grid carry time and place.
- Several sources were read as abstracts or search excerpts only, as noted.
