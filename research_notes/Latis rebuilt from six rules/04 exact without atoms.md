# Exact without a hidden layer: meaning, sentences and contradictions from the glyphs alone

*Every claim below is marked **[measured]** (a script in `/tmp/claude-0/s/127178390579/scratchpad/rethink4/`), **[proved]**, **[argued]** or **[guess]**. Papers were read as abstracts, except de Marneffe et al., Kearsley and the UNLWS grammar, which were read directly in part. No people or model readers were tested. Signs are written as names here: `man/old eat bread` means a column with* man *above* old*, then* eat*, then* bread*.*

**The proposal in five lines**

1. **Down is the same thing, more exactly.** Signs in one column all describe one thing.
2. **Right is what it leads to.** Each column belongs to the one before it: *dog bite man* is the dog's bite's man.
3. **Each sign shows a few marks (this side, that side) and leaves the rest open.** That is its whole meaning. There is nothing else to look up.
4. **Two signs contradict if one thing would need both sides of the same mark at the same moment.**
5. ***None* and *all* are nouns like the others, but they speak about the row before them.** They're the only signs that do.

This is the same rule at two sizes. The parallel notes `01 lines that change points.md` and `02 multimodal glyphs.md` arrived independently at "across is before and after, down is inward" for the lines *inside* a glyph.

## Which model makes "the more you write, the more exact" true?

### Takeaway
Treat a sign as a set of things that fit it, and write signs together as overlap. Then it's provably true for everything that says what there is. It can't be true everywhere, in any language that can say *none*. The exception can be shrunk to one visible place: left of *none* and *all*.

### Cited Findings
- **Overlap is the mainstream starting point, and it fits "everything is a noun".** Pietroski argues that joining two expressions always means that both are true of one thing. "Fido chased Garfield yesterday" says that something was a chase, by Fido, of Garfield, yesterday — [Pietroski 2004](https://doi.org/10.1093/acprof:oso/9780199244300.001.0001); [2018](https://doi.org/10.1093/oso/9780198812722.001.0001).
- **Regions:** conceptual spaces treat a concept as a convex region in a space of qualities — [Bechberger & Kühnberger 2017](https://doi.org/10.1007/978-3-319-67190-1_5). The same authors later report a problem with demanding convexity and switch to star-shaped regions — [2019](https://doi.org/10.1007/978-3-030-12800-5_3). Combining concepts by overlap alone misses some human judgements, such as attributes that get lost or appear — [Lewis & Lawry 2016](https://doi.org/10.1016/j.artint.2016.04.008).
- **Partly filled descriptions:** feature structures can be read as formulas, each standing for all structures that satisfy it. With *or* inside them, checking consistency is NP-complete — [Kasper & Rounds 1986](https://doi.org/10.3115/981131.981166). *Not* needed a third value, "unknown" — [Dawar & Vijay-Shanker 1990](https://openalex.org/W1560560785). Defaults need a separate operation that isn't monotone — [Bouma 1992](https://openalex.org/W2111170199).
- **Fake gun:** a yellow flower is a flower, but a fake gun isn't a gun. Judgements on nearly 800 adjective–noun pairs show that this depends on the adjective, the noun *and* the context — [Ross, Kim & Davidson 2025](https://doi.org/10.3765/elm.3.5813). One analysis: a fake P is meant to look like a P and isn't one — [Guerrini 2024](https://doi.org/10.1093/jos/ffae010).
- **Not** can be read as excluding: we deny in order to express that two things can't go together — [Berto & Restall 2019](https://doi.org/10.1007/s10992-019-09510-2). Opposites (*tall–short*) can both be false, while *X* and *not X* can't — [Horn 2020](https://doi.org/10.1093/oxfordhb/9780198830528.013.1).
- **Reversal is normal:** natural language is full of positions that turn "more specific" into "says less" — [Icard, Moss & Tune 2017](https://doi.org/10.18653/v1/w17-3408); such reversals are predicted to cost readers effort — [Geurts & van der Slik 2005](https://doi.org/10.1093/jos/ffh018).
- **If** may add nothing of its own and only narrow the cases that another word counts — [von Fintel 1994](https://openalex.org/W1573378450); disputed, see [Khoo 2011](https://doi.org/10.3765/sp.4.4).

### Inferences

**The model.** A *thing* is anything: a dog, a bite, an oldness, an absence. It has a value, one side or the other, for each of a few opposites, and at each moment. A sign fixes a few of these and leaves the others open. So:

| Written | Means |
|---|---|
| one sign | all things with those marks |
| a column | the things that fit *every* sign in it (overlap) |
| a row | things x₁, x₂, … where each fits its column and each leads to the next |
| a sentence | there is such a row |

**[proved]** Adding a sign to a column adds a condition. Adding a column at either end adds a thing and a condition. Both can only shrink the set of worlds in which the sentence is true. A chain with nothing but "and" and "there is" can't get weaker by adding to it.

**[measured, `monotone.py`]** Checked in all 10,240 worlds with three things, two opposites and any links (250 random sentences per case):

| Sentence | Sign under a column | Column at an end | Column in the middle |
|---|---|---|---|
| plain | says more: 100% | 100% | 64% |
| ends in *none* | says **less**: 100% | 100% less | 67% less |
| left of *all* | says **less**: 100% | left end 100% less; right end mixed | mixed |

So the honest form of rule 3 is: *put more under a thing, or go on at the end, and you always say more. Pushing something into the middle of a row changes who leads to whom.*

**No design can avoid the exception [proved].** Suppose narrowing K always made "none of K" say more. Narrow K until nothing can fit it. That claim is true everywhere, so "none of K" would have to be true everywhere too. Then *none* says nothing. "No dog sleeps" simply covers more than "no old dog sleeps".

**How the hard words fit [argued]:**

| Idea | In the model | Does it still narrow? |
|---|---|---|
| opposite (*cold*) | the other side of the mark, in the glyph itself | yes |
| **none** | a thing too: an absence, of the row before it | reverses what's left of it, not what's right of it |
| **all** | the whole of what's before it; what follows is so of each | the same |
| *some … not* | `dog part sleep none` | the same |
| **or** | no sign. Write the vaguer thing (*animal*), or "one of them": `bread with rice one` | yes |
| **maybe** | a mark on the thing: `rain/could`. The row talks about possible things too | yes |
| **if** | `rain all …`, "with every rain, …" | like *all* |
| **past, future** | a mark for the moment, open if not written: `man/alive/before` | yes |
| **fake, former** | *a row, not a column.* `gun likeness` is a gun's likeness, so it isn't a gun. `king/before` is a king, earlier | yes |

The last row is the best argument for two directions. The old split between adjectives that keep the noun and those that cancel it becomes visible: **down keeps it, right leaves it.**

**Big ant.** *More* and *less* must be measured against the sign above them. If *big* and *ant* each fixed size, `ant/big` would contradict itself. So a mark for size may only clash with the opposite mark for the same thing written *without* its kind's usual size. In practice: never draw "small" into *ant*.

**What "multimodal" does here.** If a mark is open between several fields (more *in size*, *in age*, *in heat*), a sign is the union of those readings, and the signs around it remove some. That still narrows. It also prevents accidents (next section).

### Gaps
- "Leads to" is one vague link for doer, part, property, place and cause. Whether readers fill it in the same way is untested. The earlier notes found that people agree only moderately on unstated links (κ .57–.80).
- The proof covers what is *claimed*. What readers *assume* by default ("a dog has four legs") can always be withdrawn.
- *Want*, *say* and *know* put what follows in someone's head. `man want dog sleep` doesn't say that the dog sleeps. So the right side of *want* must show "could be". That is a demand on the glyph, not something solved here.

## Who does what to whom, when everything is a noun?

### Takeaway
Use two directions between cells: right for "leads to", down for "the same thing, more exactly". It needs no verbs, brackets, link signs or claim sign. The price is holes under short columns: 16% and 30% of the area in two samples.

### Cited Findings
- Languages mark who does what by endings on nouns, marks on verbs or fixed order (1,705 languages) — [Shcherbakova et al. 2024](https://doi.org/10.1038/s41598-024-51542-5). A language of uninflected nouns has only order, or place on the page.
- **Order as cause:** Croft works with the hypothesis that a simple verb describes a "directed, acyclic, nonbranching causal chain" — [Croft 2012](https://doi.org/10.1093/acprof:oso/9780199248582.003.0006). That is a row.
- **"Of" is enough of a link:** *John's teacher*, *team of John's*. What relation holds is partly in the noun and partly in the context, and how much is debated — [Partee & Borschev 2000](https://doi.org/10.21248/zaspil.17.2000.46).
- **Closest natural case:** Riau Indonesian has been described with one open word class and free interpretation — [Gil 1994](https://doi.org/10.1017/s0332586500003000); [2013](https://doi.org/10.1093/acprof:oso/9780199668441.003.0004). This is contested.
- **All-noun conlangs hid their grammar elsewhere.** AllNoun needs meaningful punctuation, and it's "often unclear" whether a phrase names something or claims something. Kēlen keeps four relation words that may be verbs. Davin claims nothing: it narrows a set down to the idea meant. Fith treats words as combinators and is the only design the author calls fully unambiguous with one word class, though "almost certainly" not speakable — [Kearsley 2019](https://fiatlingua.org/wp-content/uploads/2020/02/fl-000067-00.pdf).
- **2D precedents:** in UNLWS a line between two glyphs means "the same one". A gap in the line means that it isn't so, and a hook says whether only this link or everything beyond is denied. The author warns that this reach can be ambiguous — [UNLWS grammar](https://000024.org/conlang/relay19/grammar.pdf). U2D, with circles and counted lines, admits trouble with crossings and with layout rules that aren't written down — [U2D](https://platonia.net/2d/grammar.html).

### Inferences

**The four options:**

| Option | For | Against |
|---|---|---|
| Order alone | no holes, already familiar | Any neighbours may be the *same* thing (*old man*) or the *next* one (*man eat*), so n signs can be cut in 2ⁿ⁻¹ ways. The end of a long word is invisible too |
| Relation signs | precise | a second class of words; about 15 signs |
| **Down and right** | both problems solved by where a cell stands | holes; three or more links to one thing need a second sentence |
| Lines that touch across the border | would be free | **Doesn't work [measured, `touch.py`]:** 84% of all ordered pairs of today's signs touch side by side (95% for all allowed shapes). Whether two words touch is an accident of their shapes, and is the same each time |

**Recommendation: down and right.** One change to a habit follows. The owner likes that an empty cell only ends a sentence. Here an empty cell always means *nothing more is said*: under a column that the thing is as exact as it gets, and as a whole empty column that the sentence is over. That's one meaning, and it lets the reader *see* how vague something is. But it isn't today's rule, and the owner has complained about empty space.

*Fallback without holes:* write everything in one row. All of it stays true, but vaguer: `man old eat bread` no longer says who is old.

**25 worked sentences [mine, untested]:**

| English | Latis |
|---|---|
| The dog bites the man. | dog bite man |
| The man bites the dog. | man bite dog |
| The dog that the woman fears bites the man. | woman fear dog bite man |
| The old man eats warm bread. | man/old eat bread/warm |
| The man was bitten. | bite/before man |
| Three dogs bite two men. | dog/three bite man/two |
| Every dog sleeps. | dog all sleep |
| No dog sleeps. | dog all sleep none |
| Not every dog sleeps. | dog part sleep none |
| Most dogs fear a cat. | dog part/more fear cat |
| This man isn't old. | man/this old none |
| Is the dog asleep? | dog sleep/unknown |
| Who broke the window? | unknown break window |
| Why did the man laugh? | unknown man laugh |
| The man in the house is old. | man/old place/house |
| The dog is older than the cat. | dog old/more cat |
| The dog is as old as the cat. | dog old/same cat |
| It could rain tomorrow. | rain/could/tomorrow |
| If it rains, I stay in the house. | rain all I stay house |
| The machine knows that the man must die. | machine know man dead/must |
| The man wants the dog to sleep. | man want dog sleep |
| The woman gives the man a book. | woman give book man |
| I eat the bread that you made. | you make bread I eat |
| The man is called Wolf. | man name wolf |
| Don't open the door. | open door none/must |

**[measured, `layout.py`]**

| | English words | Signs, new | Signs, today | Holes |
|---|---|---|---|---|
| these 25 | 140 | 98 | 104 | 18 cells, 16% of the area |
| "The machine in the house", 20 sentences | 132 | 85 | 101 | 36 cells, 30% |

I wrote the new versions and a program wrote today's, so the small saving proves nothing. What counts is that length doesn't suffer. 81 of the columns in the first set are one or two signs high, and only one has three.

**What it does badly [argued]:**
- **"The old man" and "the man is old" are the same**: `man/old`. What's news and what's known isn't marked. That's the AllNoun problem. It's harmless if every sentence only says "there is this".
- **Two arrows into one thing** can't be drawn in a row. *I eat the bread that you made* works only by going through the bread. *She lost another woman's key* needs two sentences.
- **Reach of *none*:** `man old none` can mean that he isn't old, or that there's no such old man. *This* or *all* settles it.
- **"Dog leads to bite" and "bite leads to man"** need the convention doer → deed → done-to. It's one rule, but still a convention, not visible in the glyph *dog*.
- **Digits** depend on order, so a number of several digits is a row (`year 1 9 4 5`), never a column.

### Gaps
- No reader has seen this. The first test to run: are `man/old eat` and `man old eat` told apart, and does *right = leads to* need explaining?
- Only 45 sentences were written, by the one who designed the rule.
- I found no reading study of a script in which down and right mean different things.

## How can contradictions be found from glyphs alone?

### Takeaway
It can work, because today's clashes need very few opposites: four hold 94% of them. But **today's lines can't do it at all**. They find real clashes no better than chance. New glyphs would need about four broad opposites drawn into every sign, and pairs like *horse* and *cow* would then go undetected unless their descriptions differ.

### Cited Findings
- In a corpus of 131 real contradictions, 9.2% rested on opposites, 17.6% on *not* and 29.0% on numbers: **56% are visible on the surface**. The rest needed "could/did" words (6.9%), structure (3.1%), word knowledge (21.4%) or world knowledge (13.0%) — [de Marneffe, Rafferty & Manning 2008](https://aclanthology.org/P08-1118.pdf).
- Their system found 25–43% of the opposites and 60–71% of the *nots*, but 0–13% of the ones from word knowledge. They call it central to know whether two sentences are about the same event — [same](https://aclanthology.org/P08-1118.pdf).
- Logics for ontologies only find a clash if someone states that two classes don't overlap. Such statements are often missing, and learning them automatically is a research topic of its own — [Rizzo et al. 2020](https://doi.org/10.3233/sw-200391).

### Inferences

**Today's glyphs know nothing about contradictions [measured, `today_lines.py`, 851 signs].** If the lines are taken at their word (*before* against *after*, *more* against *less*):

| | Pairs that would exclude each other |
|---|---|
| any two signs | 73% |
| pairs that really clash, by the atoms | 77% |
| neighbours inside a phrase, which surely fit together | 73% |
| signs that contradict *themselves* | 52% |

If only whole paths count, it's 24%, 26% and 25%. So all of today's checking comes from the hidden atoms, apart from the half-turn pairs. Of the 35 such pairs, the atoms' main test alone recognises only 9.

**But the hidden layer is far bigger than the job needs [measured, `clash.py`, `axes.py`].** Today 20,910 pairs of signs (5.8%) can't both be true of one thing. A greedy search for opposites that explain these, with no false alarm allowed, gives:

| Opposites | Clashes explained | Marks per sign | Roughly what it is |
|---|---|---|---|
| 1 | 69% | 0.3 | feels / doesn't |
| 2 | 88% | 0.5 | alive / never alive |
| 3 | 91% | 0.6 | winged or running / not |
| 4 | 94% | 0.7 | active / at rest |
| 12 | 98% | 1.0 | |
| 40 | 100% | 1.3 | |

315 of 851 signs clash with nothing. **Caveats:** the names are my reading of machine-found groups. The count is by pairs, and the many pairs of animals against objects dominate it. If every word counts more evenly, four opposites explain 63% and twelve 72%. The rest are private opposites such as *full–empty* and *fast–slow*. Half a turn could cover those, but today it doesn't: *open–closed, full–empty, fast–slow, safe–danger, black–white* and *alive–dead* are all unrelated shapes.

**Which of today's 40 test contradictions could stay? [sorted by hand]**

| What it rests on | Tests | Without atoms |
|---|---|---|
| the same row with *none* or *all*, or *more* both ways | 6 | yes, always |
| two opposite signs (*open–closed*, *fast–slow*) | 11 | yes, if the glyphs are opposites |
| a broad opposite (*the stone thinks*, *the dead man wants bread*, *the dog is a tree*) | 17 | yes, if every glyph shows it |
| kinds and materials (*the horse is a cow*, *the bird is a fish*, *the gas is solid*) | 6 | only if their descriptions disagree |

So 17 of 40 (43%) are safe, 34 (85%) are possible, and 6 depend on how the words are written. A toy checker with visible marks for some 60 signs (`checker.py`) **found 36 of 40 and wrongly flagged 1 of 23 harmless texts [measured, but I chose the marks knowing the tests, so it's a ceiling and not a forecast]**. It missed *horse–cow*, *bird–fish*, *bat–bird* and *an unmarried husband*. The false alarm was "The dead man worked here".

**The three examples:**
- *Fast is slow*: opposite marks in one column. Found.
- *The dead man wants bread*: *want* must show on its **left side** that it comes out of something that feels *now*, and *dead* that this is over. A glyph's left, middle and right could be "what it comes from", "itself" and "what it leads to". Then neighbours check each other, and that's visible. Found.
- *The dog is a tree*: only if *tree* shows "doesn't feel". Found under that condition.

**Three rules that a checker needs [argued]:**
1. **Moments.** A plus without a moment means *at some time*, a minus means *at no time*. So *a dead man* is fine: a man feels at some time. *A thinking stone* isn't: a stone never does. Without this, every dead person would be a contradiction.
2. **The same one?** Two sentences about a *king* may be about two kings, or two days. A checker should say "these can't both be true *of one king at one moment*". That is less than today's verdict, and more honest under "vague by default".
3. **Open means open.** Something unmarked never clashes.

**The basic tension [calculated, `accident.py`].** The same marks must tell words apart *and* be true of them. With 9 opposites and 3 marks per glyph there are 672 different glyphs, but two unrelated ones exclude each other 44% of the time. With 4 marks it's 2,016 and 66%. A normal language needs almost no accidental clashes. Three ways out, which work together:
- **few marks per glyph**, and more glyphs per word;
- **leave a mark open between several fields** unless the glyph says which. With 8 opposites, 4 marks, 4 fields and only a quarter of the marks pinned down, accidental clashes fall from 71% to 1.6%;
- **let most lines say how something goes**, and only a few places on the glyph say what it can't be.

This is also the best use for the owner's "multimodal" idea. The price is that vague statements are never contradictory, only pinned-down ones.

**What it can no longer know:** that horses aren't cows, that snow is white, that a husband is married, that circles have no corners, how many atoms water has. **Is that right?** Mostly. If the page doesn't say it, the machine shouldn't claim it. A writer who wants it can write it as an ordinary sentence, `horse all cow none`, and then it's on the page for all to see. That's the only legitimate home for such facts.

**Mistakes it would make:** missing most clashes between kinds; false alarms with past deeds of the dead, with metaphor ("the machine thinks") and with parts ("a black and white dog", unless written `dog black with white`); treating a half-turn as a full denial although *neither hot nor cold* is possible.

### Gaps
- Whether four opposites can really be *drawn* in every glyph, next to everything else the lines must say, is open. It's the hardest demand that this places on the glyph work.
- How often words fail to show what they need was only tested in a toy.
- The number of opposites is an upper bound from a greedy search, and rests on today's hidden definitions being right.

## What happens to the 8,500 words?

### Takeaway
A word is just a group of glyphs that people often write. There's no dictionary that decides what's true, only an index from English. Judging from a sample of 80, about two thirds of the phrases survive, a sixth merge into a broader word, and a sixth can't be told from their neighbours without more signs.

### Cited Findings
- About 10% of a dictionary is a kernel from which all the rest can be defined, and a minimal starting set is about half of that — [Picard et al. 2013](https://doi.org/10.48550/arxiv.1308.2428). These starting words are learned earlier, are more concrete and more frequent — [Vincent-Lamarre et al. 2014](https://openalex.org/W629388154). So a minimum of undefined signs exists for any vocabulary. It isn't zero.
- Even semantic metalanguage doesn't get from its basic ideas to *dog* in one step. It needs "molecules", non-basic words used inside explanations — [Goddard 2012](https://doi.org/10.1515/ling-2012-0022).

### Inferences
- **[measured]** Today there are 7,574 phrases: 2,104 of two signs, 4,173 of three, 1,297 of four. 101 of them use the same signs as another phrase in a different order. Those would be the same word if written as one column.
- **[judged by me, 80 random phrases]**

| Fate | Share | Examples |
|---|---|---|
| stay as they are, cut into columns and steps | 54 (68%) | *zoology* = animal science, *ferry* = river cross boat |
| merge into a broader word | 14 (17%) | *modern* = new, *jolly* = happy, *disdain* = hate |
| not recognisable: they need more signs, a number or a name | 12 (15%) | *samarium* = hot iron pull metal, *tsar* = big cold country king, *poker* |

  Applied to 7,574 phrases, that's very roughly 5,100, 1,300 and 1,100. With 80 cases, each share is uncertain by about 8 to 10 points, before counting that one judge isn't many.
- **Most phrases are steps, not columns [judged, rough].** Only about one in seven of the sample is true of the thing sign by sign (*shortcut*: short, and a road). In the others one thing leads to the next: *zoology* isn't an animal. So today's "each sign narrows the next" hides two different relations, and rewriting has to separate them.
- **Longer, but better:** elements get a number: *samarium* is `metal 62`. That's procedural, exact and shorter. Kinds of animals and plants need two or three real properties, or they stay as vague as *animal*. Proper names stay names.
- **Disappear:** words that only sort people by custom or courtesy, near-synonyms, and all 16 atoms.
- **The index can't be a second layer.** If it says "telescope = far see tool" and the glyphs don't suggest it, the glyphs win and the entry is wrong.

### Gaps
- The 911 single signs weren't judged here. Whether *dog* can be read from *any* glyph is doubtful, and the grounding results suggest that a few hundred signs will always have to be learned.
- Nobody counted what share of ordinary text the merged words make up.

## What is the smallest set of grammar signs?

### Takeaway
As a separate class: none. As ordinary nouns that carry what grammar used to: one can't be avoided (*none*), three more are practical (*all*, *unknown*, *could*). Everything else is an ordinary word or a place on the page.

### Cited Findings
- All of 1,157 languages checked have a word or ending for *not* — [WALS 112](https://wals.info/chapter/112). 88 of 222 have no past tense — [WALS 66](https://wals.info/chapter/66).
- UNLWS shows yes/no questions with a mark on a link and *what* with a glyph; the answer completes the line — [UNLWS grammar](https://000024.org/conlang/relay19/grammar.pdf).

### Inferences
- **Why not zero [proved above, plus argument]:** overlap and "leads to" can only say what there is. No amount of it says that something is missing. So at least one sign must reach back over a row.
- **Why *all* could go, but shouldn't:** "every dog sleeps" is "no dog is awake", `dog awake none`. That only works where a perfect opposite exists.
- **Today's 48 grammar signs [argued]:**

| Today | Becomes |
|---|---|
| *in, to, from, with, about, near* … and their turned forms | nouns in the row: `place`, `side`, `top`, or simply the step to the right |
| *because, if, to, by* | order. What leads comes first; *if* is `all` |
| *is, was, will be* | a mark under a thing, `before`, `now`, `after`, or nothing |
| *not, none* | `none`, one sign |
| *who, unknown, is it so* | `unknown`, one sign: in place of a thing, "what?"; under a thing, "is it?" |
| *can, must, want* | `could`, `must`, `want`: ordinary nouns |
| *than, same* | `more`, `same`: ordinary nouns |
| *and, or* | `with`, `one` |
| *this, self, called* | `this`, `same`, `name` |

- **Do they come from the same procedure as words?** They can: *none*, *all*, *unknown* and *could* name something (an absence, a whole, a gap, a possibility). Their only privilege is what a noun like *lid* or *end* has too: it belongs to what's before it.

### Gaps
- Whether *none* and *all* can be read off their lines, and whether readers notice that they reverse the direction, is untested. This is where I'd expect most mistakes.
- For the two languages this most resembles in spirit, Lojban and Toki Pona, no controlled study of misreadings was found, here or in the earlier notes.

## What is lost, in short

| Lost | Is it a pity? |
|---|---|
| proofs from definitions (`tools/proofs.py`) | Yes, unless the facts are written out as sentences |
| clashes between kinds | Little. One can write them |
| verdicts without "if it's the same one at the same moment" | No. They claimed too much |
| the exact sense of a word | It was never on the page. No reader had it |
| 45 atoms per word that nobody could see | No |

**What would prove this wrong:** if readers can't tell a column from a row without being taught, if four broad opposites can't be drawn into most glyphs, or if holes in the page bother the owner more than ambiguity does.
