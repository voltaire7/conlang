# Procedural words: from meaning to glyph and back

**Labels.** *Measured* = a number from my own scripts or a cited study. *Argued* = follows from the numbers or the rules. *Guess* = neither.

**The recommendation, in short.** Each of the 20 lines is one plain fact about the thing (*large*, *moves*, *has a set shape*). A table gives each word a value for each fact. A program draws the legal shape that fits those values best. Nobody picks a glyph. The reader adds up the facts. A second, third and fourth glyph say what the ones before missed, with the same 20 lines. This reads well for a rough idea and badly for an exact word: exact English words can't be recovered from lines alone.

**What the experiments used.** All were run locally. Scripts are in `/tmp/claude-0/s/127178390579/scratchpad/rethink3/code/`, data in `.../rethink3/data/`. Nothing was put in the repository.

- The network allowed: [ConceptNet Numberbatch vectors](https://conceptnet.s3.amazonaws.com/downloads/2019/numberbatch/numberbatch-en-19.08.txt.gz), [fastText wiki-news vectors](https://dl.fbaipublicfiles.com/fasttext/vectors-english/wiki-news-300d-1M.vec.zip), [WordNet 3.0](https://wordnetcode.princeton.edu/3.0/WordNet-3.0.tar.gz), [a word frequency list from subtitles](https://github.com/hermitdave/FrequencyWords), and [Binder's ratings by people of 535 words on 65 features](https://www.neuro.mcw.edu/index.php/resources/brain-based-semantic-representations/). It refused osf.io (403). A GloVe download came back broken and wasn't used.
- **Vocabulary:** the 8,000 commonest English word families that are in all sources. *Move* and *movement* are merged by a program, following rule 6. The words come from film subtitles, so there are too many names, insults and family words.
- **"Same mind" and "other mind":** the writer places words with Numberbatch. The "same mind" reader uses Numberbatch too, so it only measures what the shape can hold. The "other mind" reader uses fastText and is told only the names of the lines. Neither is a person. The other mind is the honest number.
- **"Far" and "near":** picking the word out of five. Far = the other four are random words. Near = they come from the target's 30 closest words. Chance is 20%.
- **Blind test:** I (a language model) read 253 glyphs as lists of line names and picked one of five before opening the key. One reader, who also built the system. Two items were thrown out because I had seen the answer in a printout.

## 1. What is the best way to spend 13 bits on meaning?

### Takeaway
Spend them on about 20 plain facts, with one line for each, not on axes found in word vectors, opposites from a dictionary, or a tree of kinds. Facts that people had rated gave by far the best blind reading: 42 of 45 with far choices. Thirteen bits hold a rough idea, not a word.

### Cited Findings

**The room** (measured, `room.py`)
- 12,098 shapes = 13.56 bits, but the 20 lines aren't free switches. Shapes by number of lines: 60 with 3, 624 with 4, 2,324 with 5, 3,918 with 6, 3,652 with 7, 1,520 with 8. — own experiment
- If a line and its half-turn partner are "plus" and "minus" of one axis, only 3,552 shapes never contradict themselves. — own experiment
- Shapes that all differ in at least 2 lines: 4,183 found greedily. At least 3 lines: 1,087. At least 4: 395. — own experiment (lower bounds)
- The four pairs of crossing diagonals can never both be drawn. **So four pairs of opposites can sit there, and the shape rules themselves forbid the contradiction.** — own experiment (0 shapes have both)

**The options compared.** One glyph, 1,000 words, other mind told only the names (measured, `bench*.py`, `cold.py`, `cross.py`):

| Lines mean | Right word in the top 10 | Far | Near |
|---|---|---|---|
| 20 common words, picked by program (*courage, meal, water…*) | 35% | 78% | 62% |
| the same, without words about people | 30% | 79% | 61% |
| 20 words that dictionaries use to define others | 26% | 75% | 58% |
| 10 axes from PCA, shown with 5+5 example words | 21% | 72% | 51% |
| 10 axes from ICA, shown with 5+5 example words | 19% | 71% | 46% |
| 10 rated features, no people | 20% | 67% | 52% |
| 20 rated features, cold | 17% | 67% | 49% |
| **16 cold facts, 4 opposites on the crossings** | 15% | 66% | 47% |
| 10 pairs of opposites from WordNet, picked by program | 13% | 61% | 44% |
| any of these with the words shuffled | 1% | 20% | 14–19% |

- With 8,000 words the top-10 rate falls to 2–7% for every option, and far stays at 57–74%. — own experiment
- A reader who has *learned* the PCA axes from 4,000 examples does much better (top 10 in 61%, far 93%, near 74–75%). So those axes carry the most, but only for someone taught them. — own experiment
- **In the blind test the order turned round:**

| Lines mean, and where the values come from | Far | Near |
|---|---|---|
| 20 rated features, values rated by people (nouns) | 23 of 25 | 9 of 25 |
| 20 cold features, values rated by people (nouns) | 19 of 20 | 8 of 20 |
| 20 cold features, values guessed by program (common words) | 15 of 20 | 8 of 20 |
| **16 cold facts with 4 opposites**, values guessed by program | 19 of 25 | 11 of 24 |
| 20 words, values from word vectors | 15 of 25 | 12 of 24 |
| the same, two glyphs | – | 15 of 25 |

  — own experiment. The samples are small: the 95% range of 19 of 25 is 57–89%, of 11 of 24 it's 28–65%.
- Today's hand-described signs scored 101 of 200 with other model readers (brief). The choices were made differently, so this can't be compared directly. — `00 brief.md`

**A tree of kinds, like Wilkins** (measured, `tree.py`)
- A tree that halves what is left at each step, each half named by its three most typical words, needs 7,999 questions for 8,000 words. The other mind agrees with about 80% of the steps, so after 10 steps only 16% of the words are still on the right path. One early mistake loses the word. — own experiment
- Wilkins's own book from 1668 is said to have confused *Gαde* (barley) with *Gαpe* (tulip), and critics said closely related ideas differ "perhaps by their last letter only". — [Wikipedia, citing Eco](https://en.wikipedia.org/wiki/An_Essay_Towards_a_Real_Character,_and_a_Philosophical_Language) (secondary source; Eco's book wasn't read)

**What 13 bits can hold at best** (measured, `tree.py`)
- How many of a word's 10 nearest words survive: 3.6% with 13 random directions, 7.1% with the signs of 13 main directions, 8.0% with 13 learned bits, 20.9% with residual quantization (110 × 110 codes, readable by nobody). The other full mind, with nothing compressed, keeps 51.6%. — own experiment
- Meaning in these vectors is spread out: the first 10 main directions hold 11% of the variance, the first 50 hold 37%. — own experiment
- Few-bit semantic hashing has the same trouble elsewhere: existing methods suffer "severe information loss". — [Ye et al. 2020](https://doi.org/10.18653/v1/2020.findings-emnlp.233)

**Published feature sets**
- 65 features from brain research, rated by people, separate kinds of concepts better than vectors from text did. — [Binder et al. 2016](https://doi.org/10.1080/02643294.2016.1147426)
- 49 dimensions captured most of the explainable variance in people's similarity judgements of 1,854 objects, and people can rate objects on them. — [Hebart et al. 2020](https://doi.org/10.1038/s41562-020-00951-3). So 13 bits are too few even for objects (argued).
- Placing words on a line between two opposites (*small*–*big*) recovers human judgements for many kinds of things. — [Grand et al. 2022](https://doi.org/10.1038/s41562-022-01316-8)
- Scales made from opposites shrink to about 3 dimensions in language models. — [Kozlowski et al. 2025](https://openalex.org/W6979346234). That explains why ten pairs of opposites add so little (argued).

### Inferences
- *Argued:* option 4 (nothing is assigned; a glyph means the sum of its lines, and English words are only the nearest labels) isn't a rival. It's what the other options become if the program is trusted. I recommend it as the principle, with rated facts as the lines.
- *Measured, weak:* every one of the 12,098 shapes has some English word about as close as the words normally are to their own shapes. That is a loose test and doesn't show that every shape reads sensibly.
- *Argued:* the vector reader puts word-lines first and the blind reader puts rated facts first. I trust the blind order more: word vectors only know what appears together, and a person knows that a whale moves.

### Gaps
- No person was tested. No published set of cold, physical features for all common words was found.
- Conceptual primes, Lojban, Ithkuil, aUI and Blissymbols weren't prototyped. The primes were 55 meanings ([Goddard 1997](https://doi.org/10.1080/07268609708599543)), about three times as many as there are lines, and many are about people. Whether a subset would do better is open.

## 2. How readable are axes that a program finds?

### Takeaway
Axes found in word vectors are poorly readable and often about people. The best rule found was: let people or a model name the facts, and let the program choose which ones and where they go.

### Cited Findings
- **PCA:** the ends of the first axis are *absurd, terrible, awful* against *white, jimmy, bunny, chicken*. The third is *pull, squeeze, push* against *uncle, niece, aunt*. No short name fits. — own experiment (`axes.py`)
- **ICA** gives readable *topics*, not facts: *salad, soup, sauce*; *truck, ride, vehicle*; *grandmother, father, mother*. — own experiment. Others found the same in a test with people and models: most ICA components are meaningful features. — [Musil & Mareček 2024](https://doi.org/10.63317/4946k9un5am6)
- Rotated vectors and sparse vectors are more readable than raw ones. — [Park et al. 2017](https://doi.org/10.18653/v1/d17-1041), [Panigrahi et al. 2019](https://doi.org/10.18653/v1/p19-1570)
- **Opposites from WordNet, picked by program, fail.** It chose *still/sparkling*, *fire/hire* and *out/safe*. *Simple/complex* put *building, area, palace* at the complex end. — own experiment
- **Word vectors can't tell opposites apart.** Opposites are as similar as synonyms (cosine 0.41 against 0.35). With word-lines, the glyph for *cold* got the line *warm*. That alone rules word-lines out under rule 2. — own experiment (`anti.py`, `cold.py`)
- **Rated features can be stretched to all words.** From vectors, ratings for unseen nouns are predicted with a median correlation of 0.82 (fastText 0.78). Best: taste 0.93, music 0.90. Worst: dark 0.59, slow 0.62. — own experiment (`binder.py`, 432 nouns, ten-fold). In line with [Utsumi 2018](https://doi.org/10.48550/arxiv.1802.01830) and [Chersoni et al. 2021](https://doi.org/10.1162/coli_a_00412)
- **But the stretched values make mistakes you can see.** Of the lines drawn from guessed values, 83% are true by people's ratings (42% would be by chance). 3.5 of 5.5 lines are the same as in the glyph from people's ratings, and only 8% of glyphs are identical. The worst lines are *number* (62% true), *bright* (64%) and *slow* (66%). — own experiment (`err.py`)

**Examples from the recommended design, with guessed values** (`cross.py`)
- *stone* = has a set shape, set colour, slow, dark, small, hot or cold
- *thunder* = short-lasting, fast, set sound, moves, caused by something, follows a path, hot or cold
- *tree* = has a set shape, set colour, slow, fixed place, dark, large
- *war* = long-lasting, fast, moves, caused by something, large, follows a path
- Bad: *water* = slow, **fixed place**, set sound, moves… *mother* = **small, bright**, slow… *time* = **bright**, caused by something, number… *love* = long-lasting, **bright**, caused by something, **large**

**What collapses together** (one glyph, 20 cold word-lines, 8,000 words)
- Harmless under "vague by default": *remarkable, marvellous, extraordinary, astonishing* share one glyph. So do *scary, terrifying, hideous, sinister*. — own experiment
- Not harmless: *luck, page, angle, ranch, orbit* and *monkey, belt, circus, gene, spider* do too. — own experiment
- Hardest kinds (median rank of the right word, lower is better): change verbs 711, plants 518, substances 505, against feelings 72. So the lines chosen from vocabulary serve feelings best and matter worst. — own experiment

### Inferences
- *Argued:* a crowded glyph is fine if its words share the drawn facts, and wrong if they don't. That can be checked by program, word by word.

### Gaps
- Unknown how a careful language model asked "is a whale large? does it move?" would do as the source of the table. The gap between people's ratings (42 of 45) and guessed values (34 of 45) suggests better values are the cheapest gain (guess).

## 3. How should facts be laid onto lines?

### Takeaway
Give each fact its own line. Then similar things look similar without any further layout, at the price that near neighbours differ in only 3 to 4 lines. Layout still matters for one thing: which facts may appear together.

### Cited Findings

**Similar meaning, similar shape** (measured)
- Lines that differ, recommended design: nearest neighbours 3.6, opposites 4.9, random pairs 7.8. — own experiment
- Swapping facts between lines until the wanted shapes were legal closed 60% of the gap to "no shape rules at all" (fit 9.23 → 10.22, limit 10.87). It raised far from 73% to 76% and the top 10 from 7% to 8% (8,000 words). A small gain. — own experiment (word-lines, `cold.py`)
- The shape rules cost real information: with all 2^20 patterns allowed, the top 10 would be 15% instead of 8% and far 82% instead of 76%. — own experiment

**Readable against distinct** (measured, `last.py`; 20 cold features, other mind):

| Every word gets its own glyph | Lines moved from the best glyph | Far | Near |
|---|---|---|---|
| 1,000 words, sharing allowed | 0 | 67% | 49% |
| 1,000 words, at least 1 line apart | 1.2 | 67% | 49% |
| **1,000 words, at least 2 apart** | 2.0 | 63% | 46% |
| 1,000 words, at least 3 apart | 3.8 | 51% | 37% |
| 4,000 words, at least 2 apart | 3.5 | 57% | 43% |
| 8,000 words, at least 1 apart | 3.0 | 61% | 43% |
| 8,000 words, at least 2 apart | room for only 4,727 | 54% | 41% |

- If one line is misread, the result is another real word 11% of the time with 1,000 glyphs at least 1 apart, 0% at least 2 apart, and 2% with random glyphs. — own experiment
- Distance 3, which would let a reader correct a misread line, costs 16 points of far and only fits 1,108 words. Not worth it. — own experiment

**Half a turn = opposite doesn't fit this.** Opposites share nearly all their facts: hot and cold are both temperatures. They differ in 4.9 lines and random words in 7.8, so opposites are *near* neighbours. Turning a glyph by half swaps every fact at once. — own experiment (measured); that the rule should go is argued. What replaces it: opposites that sit on crossing diagonals.

**Evidence from people**
- Systematic forms help to learn categories, arbitrary forms help to tell single meanings apart. The best vocabulary divides the work. — [Monaghan et al. 2011](https://doi.org/10.1037/a0022924), [Dingemanse et al. 2015](https://doi.org/10.1016/j.tics.2015.07.013)
- In small vocabularies meaningful forms help with single words; in larger ones only with categories. — [Brand et al. 2017](https://doi.org/10.1111/cogs.12565)
- Simulations by Gasser (2004) gave arbitrary forms the advantage in large vocabularies, because systematic ones run out of room. — reported in [Monaghan & Christiansen 2006](https://doi.org/10.1142/9789812774262_0069)
- Words with consistent form and meaning are learned earlier. — [Cassani & Limacher 2021](https://doi.org/10.1177/17470218211053472)
- Handed from learner to learner, artificial languages become more structured and easier to learn. — [Kirby et al. 2008](https://doi.org/10.1073/pnas.0707835105). The trend was repeated with 24 chains, and it levels off. — [Beckner et al. 2017](https://doi.org/10.1093/jole/lzx001)
- With neural agents, more compositional languages are picked up more easily by new learners, but compositionality doesn't correlate with generalization. — [Chaabouni et al. 2020](https://doi.org/10.18653/v1/2020.acl-main.407); non-compositional ones can even be learned as fast. — [Kharitonov & Baroni 2020](https://doi.org/10.18653/v1/2020.blackboxnlp-1.2)

### Inferences
- *Argued:* this evidence is a warning. A fully systematic large vocabulary is easy to guess and hard to keep apart. That supports about 1,000 single glyphs, and longer rows for the rest.
- *Argued:* rule 2 forbids the usual way out, which is arbitrary forms for rare words.

### Gaps
- All those studies used speech or invented words, not line glyphs. No study of systematic glyphs of this kind was found.

## 4. How do exact words arise, and how many glyphs do they take?

### Takeaway
Let each next glyph correct the ones before, with the same 20 lines. Four such glyphs pin down 96% of 8,000 words for a reader who shares the table, but only 10% for one who doesn't (33% in the top 10). That lies between rows of four *known words* out of 100 (17% in the top 10) and out of 300 (45–49%), with only the 20 lines to learn.

### Cited Findings

**Each glyph corrects the last** (measured, recommended design, 8,000 words). The program draws the best shape, subtracts what it said, and draws the best shape for the rest, which counts a bit less each time.

| Glyphs | Same mind: exact | Other mind: exact | Top 10 | Far | Near |
|---|---|---|---|---|---|
| 1 | 10% | 0.7% | 4% | 67% | 44% |
| 2 | 48% | 3% | 13% | 83% | 57% |
| 3 | 85% | 7% | 24% | 90% | 66% |
| 4 | 96% | 10% | 33% | 92% | 70% |

- For 1,000 words, same mind: 25%, 66%, 91%, 98% exact. Other mind: 4%, 10%, 21%, 28% exact, and 60% in the top 10 with four glyphs. — own experiment (`cross.py`)
- **There is a ceiling.** Even with the exact value of all 20 features and no glyphs at all, the other mind finds the exact word in 31% (8,000 words) or 49% (1,000 words). Two minds don't agree better than that about 20 features, however much is written. — own experiment (`last.py`, 20 cold features)

**Twenty questions with known words** (measured, `twenty.py`). At each step the program adds the word that lifts the target most over all 8,000. 250 words were tried.

| Known words | Pinned down after 2 / 3 / 4 / 6, same mind | Other mind, top 10 after 4 |
|---|---|---|
| 100 | 4 / 9 / 15 / 24% | 17% |
| 300 | 10 / 30 / 45 / 65% | 49% |
| 1,000 | 32 / 60 / 78 / 95% | 78% |

- Good rows it found: *spicy* = sauce hot; *mold* = fungus shape; *friction* = pressure between; *published* = book release. Bad ones: *hesitate* = intend contact nervous consider; *legitimate* = legal true illegal established. — own experiment
- With near choices, corrections do better than rows of known words: 70–78% after four glyphs, against 60% with 300 known words and 59% with 1,000 (`narrow.py`, which picks the closest words; other mind). — own experiment
- Dictionaries need only about 1% of their words to define all the others, and there are very many such sets. — [Vincent-Lamarre et al. 2016](https://doi.org/10.1111/tops.12211)

**A negative result on "a line changes the value of the others".** I tried the version where each next glyph is read *relative to what is still possible* (*large* = large for what is left). The same mind reached 54% after four glyphs instead of 95%, and the other mind stayed at 2% exact and 8% in the top 10 instead of 14% and 39%. Once two readers disagree about what is left, every later glyph is read differently. — own experiment (`last.py`). This tests change *between* glyphs, not between the lines of one glyph.

**Unsaid can stay unsaid.** If the reader ignores missing lines completely, the other mind reads as well as before (far 70% against 66%, near 48% against 47%, 1,000 words). So rule 3 costs the reader nothing. — own experiment (`err.py`)

### Inferences
- *Argued:* how much vocabulary it can carry:
  - **About 1,000 words as single glyphs**, each at least 2 lines from the others and still readable as a rough idea.
  - **About 4,700 at the very most** with that distance, with reading clearly worse.
  - **Everything else as 2 to 4 glyphs.** A program can write them for any word that has values. They are exact as *codes*, and only roughly guessable as *meanings*.
- *Argued:* names, relations (*between*, *because*) and logic (*not*, *if*) aren't bundles of facts. This method won't make them. It gave *nothing* the lines "short-lasting, caused by something, number, long-lasting".

### Gaps
- Rows that name a kind first and a difference second (*whale* = animal + large, water) weren't tested. They may suit people better than "corrections", which ask the reader to do sums (guess).

## 5. What stays hand-picked, and is it cold?

### Takeaway
Only the list of candidate facts and a mark on each for "about people" stay hand-picked. Which facts are used, where they go, and every glyph follow by program. Leaving people out costs almost nothing.

### Cited Findings
- **How a program picked the facts** (measured): greedily, taking the fact that adds most to what two different vector models agree on. That removes facts that overlap and facts only one model believes in. — own experiment
- **Is it human-centred?** By my own marks, 29 of Binder's 65 features (45%) are about people: face, speech, pain, social, benefit, harm and so on. (I counted *moves like a living thing* there too, but the design uses it, because it isn't only about people.) Of the axes found in language, 6 of the first 10 from PCA, 11 of 20 from ICA, 57% of WordNet's opposites and 51% of the 1,500 commonest words follow such a feature most closely. The first two PCA axes follow *cognition* and *benefit*. — own experiment. That is only a little above the 45% you'd get by chance, so "language is about people" is weakly shown here.
- Osgood's three axes are evaluation, potency and activity, and they are *affective*. A Brazilian and Hungarian study separated them from the factual features. — [Tzeng & May 1975](https://doi.org/10.1080/00207597508247324). Evaluation (good/bad) breaks rule 5. Potency and activity survive as *large* and *moves* (argued).
- **The price of coldness is small:** 10 rated features with people score 70% far and 53% near. Without people it's 67% and 52%, and without people and senses 69% and 52% (1,000 words, other mind). — own experiment
- **An automatic filter for coldness failed.** Dropping words that follow a people-feature still let through *money, computer, dance, food*. Filtering by WordNet's kinds let through *attractive, food, dance*. — own experiment
- Common words shape the choice too: the program looks for facts that separate *these 8,000 words*, and those come from films. — own experiment

**What is still hand-picked in the best design**

| Part | By hand | Could a program do it? |
|---|---|---|
| Candidate facts (about 26 cold ones) | yes | partly. Programs can propose, but their names came out bad |
| "About people" marks | yes | not reliably, see above |
| Which 16 facts, given 4 opposites | no | shared information |
| Which 4 opposites | yes | probably, not tried |
| Fact → line | no | search for the best legal fit |
| Word → values | no | guessed from ratings by regression (82% correlation) |
| Values → glyph | no | best legal shape |
| Longer rows | no | corrections |

**The recommended 20 lines**, as the program placed them (points are column, row):
- Crossings: *long-lasting* 00–11 × *short-lasting* 01–10; *fast* 02–11 × *slow* 01–12; *dark* 11–20 × *bright* 10–21; *small* 11–22 × *large* 12–21
- Others: *has a set shape* 00–01, *moves like a living thing* 00–10, *complex* 01–02, *set colour* 01–11, *fixed place* 02–12, *set sound* 10–11, *moves* 10–20, *caused by something* 11–12, *number* 11–21, *has its time* 12–22, *follows a path* 20–21, *hot or cold* 21–22

### Inferences
- **Is the table a hidden layer?** *Argued:* no, if it's used only to draw. After that, the glyph means its lines and nothing else, and a contradiction is two opposite lines. But then *mother* really does say "small, bright", and it has to be corrected in the table, not explained away.
- **Biggest weaknesses:**
  1. The ratings are human judgements of how strongly a property comes to mind, so *fast* and *slow* are also given to things that don't move.
  2. One of six drawn lines is wrong with guessed values.
  3. *Bright*, *slow* and *number* are weak and should be replaced.
  4. Colour, brightness and sound are cold as facts about things, but their selection comes from human senses.
  5. No person has read any of this.
- **What I'd do next** (guess at value): fill the table by asking a language model each fact for each word, one fact at a time, compare it with Binder's 432 rated nouns, and only then test with people.

### Gaps
- No open ratings were found of cold physical facts (mass, size in metres, lifetime in seconds) for thousands of words. Real measurements would be colder than ratings.
- The blind test had one reader and 18 to 25 items per condition. It should be repeated with fresh readers who haven't seen the design.
