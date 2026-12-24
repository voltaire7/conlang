# 02 Multimodal glyphs

**How to read these notes.**
- **[measured]** = counted by code over all 12,098 legal shapes. The scripts are in `/tmp/claude-0/s/127178390579/scratchpad/rethink2/` (`m1.py` to `m8.py`, `worked.py`). They use `tools/glyphs.py` for the shape rules.
- **[argued]** = follows from the evidence, but untested here.
- **[guess]** = my judgement.
- The 20 worked glyphs are drawn in `worked.svg` in the same scratch folder.
- Papers were read as abstracts, not full texts. No person and no model reader was tested on this design.

## The answer in short: which modes, and what does each one say?

### Takeaway
Use one rule, *across is time, down is inward*, and read it at three depths: the places touched, then what each place does, then the exact lines. The same rule draws, sounds and plays the glyph. Everything else that could be a "mode" should be dropped.

### The table of modes

Columns are before, now, after. Rows are outside, edge, inside. So the nine points are nine places in time and depth. All 20 lines get their meaning from that and nothing else:
- A flat line says something *stays*.
- A slanted line says it *goes in* or *goes out*.
- An upright line says two depths *touch at that moment*.

| Mode | What it says | Bits [measured] | Verdict |
|---|---|---|---|
| **1. Places**: which points are touched | Roughly where and when. The vague reading | 5.99 (230 patterns) | Use |
| **2. Roles**: whether a point is an end, a pass or a fork | An end on the left is how it starts, an end on the right is the outcome. A fork opening right parts, one opening left joins | +6.76 | Use. It's the biggest mode |
| **3. Lines**: which points are joined | The exact course | +0.82 | Use. It mostly confirms 1 and 2 |
| **4. Pose**: which of the 8 turnings | Nothing extra to learn. Flipped left-right is the same thing backwards in time, and flipped top-bottom is the same with in and out swapped | 3.00, inside the total | Use, as kinship between signs |
| **5. Neighbours** | Which noun belongs to which. They never change what a glyph means | outside the glyph | Use |
| **6. Other senses**: drawn, sounded, played | The same glyph through the same rule. No new meaning | 0 | Use, optional |
| Outline, closed sides | | 0 beyond the lines | Reject |
| Sharp corners | | 1.33, uneven | Reject |
| Number of lines | How exact the sign is, at most | 0 beyond the places | Reject as a meaning |
| Facing sides of neighbours | | accidental | Reject |
| Thing / happening / quality switch | | 0 in the shape | Reject. It's always a noun |
| Number value | | only 230 of 512 patterns | Reject |
| Round or spiky sound | | no curves exist | Reject |

Modes 1 to 3 add up to 13.56 bits, which is everything a glyph can hold. **No mode adds information. Modes only divide up what is there.**

### What this has to do with "a line changes the value of the other points"
- That suggestion is mode 2. A place says one thing as an end (it starts or stops there), another as a pass (on the way) and another as a fork (it splits or joins).
- Measured, this is the largest channel in the glyph, larger than the places themselves. [measured]

### Twenty worked glyphs

Places are written as time + depth: `b n a` = before, now, after; `o e i` = outside, edge, inside. So `bo-ne` is a line from *outside before* to *edge now*.

All 20 pass accelerando's rules in code, and all are different. The names are mine and are **guesses**: I drew the course first and then looked for the word. "Short" is the sound of the places alone. "Full" is the sound of the whole glyph. "Family" is how many legal glyphs touch the same places.

| Sign | Lines | What the lines say | Short / full | Family |
|---|---|---|---|---|
| enter | bo-ne ne-ni ni-ai | from outside to the edge, now in, stays in | tag / tagtamaz | 3 |
| leave | bi-ni ni-ne ne-ao | *enter* backwards in time | dak / dakdamas | 3 |
| passage | bo-be be-ni ni-ae ae-ao | outside, in for a moment, outside again | nim / nimmemo | 1 |
| excursion | bi-be be-no no-ae ae-ai | *passage* with in and out swapped | min / minmome | 1 |
| merge | bo-ne bi-ne ne-ae | outside and inside meet and become one edge | tout / touttata | 1 |
| split | be-ne ne-ao ne-ai | *merge* backwards | deid / deiddada | 1 |
| soak | bo-ne ne-ao ne-ai | only outside before, outside and inside after | nad / nadmida | 1 |
| drain | bo-ne bi-ne ne-ao | *soak* backwards: both before, only outside after | nat / natmita | 1 |
| spread | bi-ne ne-ao ne-ai | *soak* inside out: only inside before, both after | dan / dandami | 1 |
| withdraw | bo-ne bi-ne ne-ai | *spread* backwards: both before, only inside after | tan / tantami | 1 |
| bounce | bo-ne ne-ao ne-ni | reaches the edge, the inside is touched, outside again | nam / nammima | 1 |
| held | bi-ne ne-ai no-ne | *bounce* inside out: reaches the edge, stays in | man / manmami | 1 |
| hole | bo-no no-ao no-ne ne-ni | outside all along, with a way in | lam / lammanma | 7 |
| vent | bi-ni ni-ai ni-ne ne-no | *hole* inside out: inside all along, with a way out | mal / malmaman | 7 |
| doorway | bo-no no-ao no-ne ne-ni bi-ni ni-ai | both all along, joined now. It contains *hole* and *vent* | lal / lalmanman | 33 |
| bottleneck | bo-be be-bi be-ne ne-ae ae-ao ae-ai | everything before, one thread now, everything after | nain / nainmeme | 33 |
| wave | be-no no-ne ne-ni ni-ae | from the edge out, back through, in, and to the edge | maim / maimkege | 44 |
| attach | bo-no no-ne ne-ae ne-ni | comes from outside, stays at the edge, held from inside | koum / koummasma | 20 |
| detach | ao-no no-ne ne-be ne-ni | *attach* backwards | geim / geimmazma | 20 |
| seep | bo-ne ne-ni ni-ai ne-ae | *enter* plus one line: some of it stays at the edge | toug / tougtamaz | 11 |

What these show:
- **Kinship comes for free.** *Soak, drain, spread, withdraw* are one form in four poses. Nobody picked those relations.
- **One more line is one more fact.** *Seep* is *enter* plus one line.
- **Vague against exact inside one sign.** Said short, `tag` covers three glyphs: goes in as time passes (`tagtabe`), goes in now and stays (`tagtamaz`), or goes in as time passes and joins what was there now (`tagtadaz`).

### Weaknesses, stated plainly
1. **Time and depth can't draw everything.** Red, iron, seven, warm or dog have no course through time and depth. They would have to be phrases, or this table must be combined with another. How much of a vocabulary it reaches was not measured. This is the biggest hole.
2. **"Only outside" and "nothing after" can't be drawn.** Every legal glyph touches all three times and all three depths [measured]. So *end* and *split* come out as the same picture.
3. **Two things that don't touch can't be drawn**, because glyphs are joined up. A *wall* has no exact picture.
4. **Opposites are mirror images**, which is where readers slip most (evidence below).
5. **The glance gets weak for big signs.** 1,520 shapes, all those with 8 lines, touch all nine points, so mode 1 says nothing about them [measured].

### Inferences
- Use signs of 3 to 5 lines for common ideas. There are 3,008 of them, and there the places carry 6.57 of 11.55 bits. For 6 to 8 lines it is 4.72 of 13.15. [measured]
- If another table of values for the nine points is chosen, modes 1 to 6 still work. It only has to be made of **two axes with three steps each**. Then flips mean something. Nine unrelated values would lose modes 4 and 6. [argued]

### Gaps
- Whether people or models can guess these signs is untested. The names were chosen by the person who drew them.

## Which channels are truly independent, and how many bits does each hold?

### Takeaway
Only one pair is truly independent: form (the shape however it is turned, 10.59 bits) and pose (which way round, 3.00 bits). All other channels overlap. The best layering is places, then roles, then lines.

### Cited Findings

**All channels, over 12,098 shapes, each shape counted once [measured]**

| Channel | Different values | Bits |
|---|---|---|
| Whole glyph | 12,098 | 13.56 |
| Role of every point (untouched, end, pass, fork) | 8,032 | 12.74 |
| Form, ignoring turns and flips | 1,547 | 10.59 |
| Which of the 8 outer lines are drawn (closed sides) | 255 | 7.77 |
| Where the ends are | 276 | 7.47 |
| How many lines in each of the four directions | 199 | 6.76 |
| Which points are touched | 230 | 5.99 |
| Kind of branching (topology) | 43 | 4.74 |
| Where the forks are | 50 | 3.81 |
| Pose | 8 | 3.00 |
| Which directions occur at all | 11 | 2.24 |
| Number of lines | 6 | 2.14 |
| Number of ends | 4 | 1.49 |
| Number of sharp corners | 3 | 1.33 |

**How much they predict each other [measured]**
- Form and pose share about 1% of pose's bits.
- The places give away 100% of the number of lines. A glyph without loops always has one line fewer than it has points. They also give away 26% of where the ends are and 48% of the closed sides.
- Pose gives away 0% of the number of lines, of ends, of sharp corners and of the branching, as it should.
- The number of ends follows from where the forks are, and the reverse is only 39%.
- Knowing the role of every point leaves 0.82 bits open. 5,626 glyphs are then already settled.

**Symmetry [measured].** 46 shapes look the same after half a turn, 48 after a left-right flip, 48 after a top-bottom flip, and none after a quarter turn. So nearly every form has 8 different poses.

**What survives a bad look [measured, with a perfect calculating reader, not a person].** Glyphs of 24 by 24 pixels were blurred and covered in noise in four mixes. The numbers are the share of each channel's bits that got through.

| Channel | Blurred, some noise | Blurred, more noise | Slight blur, heavy noise | No blur, very heavy noise |
|---|---|---|---|---|
| Places | 73% | 50% | 53% | 43% |
| Closed sides | 65% | 37% | 47% | 42% |
| Pose | 57% | 33% | 40% | 33% |
| Forks | 51% | 29% | 33% | 31% |
| Ends | 53% | 24% | 32% | 30% |
| Branching | 44% | 21% | 22% | 19% |

- So the places are the sturdiest of these channels.
- 22% to 45% of the wrong readings still had the right places: wrong in detail, right in the vague sense.

**Crowding [measured].** Each glyph has on average 5.3 others that differ by adding or removing one line, and 28 more at two changes. A simple search found 1,065 glyphs that all differ by 3 or more lines added or removed, 478 for 4 or more, and 133 for 5 or more. Better searches may find more.

**From the literature**
- More than 100 writing systems use about three strokes per character, and characters are about 50% redundant: half the strokes can go and the character is still known. — [Changizi & Shimojo 2005](https://doi.org/10.1098/rspb.2004.2942)
- Letters of 43 scripts use their possible differences less efficiently than speech sounds do. Two random letters rarely differ in any given feature. — [Kim et al. 2025](https://doi.org/10.1016/j.jml.2025.104620)
- Line ends were the most important feature for recognising Latin letters. — [Fiset et al. 2008](https://doi.org/10.1111/j.1467-9280.2008.02218.x)
- Letters are recognised from about 7 visual features, and efficiency falls as shapes get more complex. New observers matched fluent readers after about 3,000 trials. Memory for strings of the new letters stayed poor. — [Pelli et al. 2006](https://doi.org/10.1016/j.visres.2006.04.023)
- In side vision, errors rise with the complexity of the neighbours (up to a limit) and with how alike the neighbours are. — [Bernard & Chung 2011](https://doi.org/10.1167/11.8.1)
- Vai letters lost complexity over 171 years, the complex ones most. — [Kelly et al. 2020](https://doi.org/10.31235/osf.io/eg489). But over 133 scripts there is little sign of such change. — [Miton & Morin 2021](https://doi.org/10.1016/j.cognition.2021.104771)
- In all 27 scripts tested, frequent characters are simpler. — [Koshevoy et al. 2023](https://doi.org/10.1016/j.cognition.2023.105527)

### Inferences
- A language that used all 12,098 shapes would have no redundancy, while real scripts have about 50%. So most shapes should stay unused as signs, though each can still be read by rule. [argued]
- Fiset's result supports mode 2: ends are what eyes use, so ends should mean something. The noise test shows the price, because ends are lost before places are. [argued]
- The current average of about 6 lines is twice the usual three strokes. Short signs for common ideas follow both rule 3 and the scripts of the world. [argued]

### Gaps
- The perfect reader compares pixels. It doesn't confuse mirror images the way people do, so its numbers are too kind to pose.
- Real crowding in a grid without spaces was not tested.

## Can a glance give a vague meaning and a closer look a more exact one?

### Takeaway
Yes as a rule of *reading* (places, then roles, then lines). No as a claim that the eye works from blurry to sharp. The evidence on reading points partly the other way.

### Cited Findings
- **Against a simple "blurry first":** when people read words, fine detail dominated early and coarse detail came later. — [Bertrand Pilon & Arguin 2024](https://doi.org/10.1038/s41598-024-57219-3)
- **But large before small holds:** a follow-up separated blur from size. Large parts came first and small parts after, though sharp detail still led. — [Bertrand Pilon & Arguin 2025](https://doi.org/10.1167/jov.25.9.1756)
- **Chinese parts, place matters:** effects of a part in its usual place appeared earlier and lasted longer than effects of the part in general. — [Wu et al. 2012](https://doi.org/10.1016/j.neulet.2012.02.080). Simple parts are activated on their own during recognition. — [Taft & Zhu 1997](https://doi.org/10.1037/0278-7393.23.3.761)
- **Meaning parts help and hurt:** a fitting meaning part helped 34 learners early on. — [Zhang et al. 2015](https://doi.org/10.1017/s0142716415000090). Readers also used such parts for unknown characters in running text, and the help faded with exposure. — [Liang et al. 2026](https://doi.org/10.1016/j.cogpsych.2026.101819). But for 30 beginners, sharing a meaning part across characters hindered the *exact* meanings. — [Takashima & Verhoeven 2018](https://doi.org/10.1016/j.jneuroling.2018.03.001)
- **Egyptian, Sumerian and Chinese** all had silent class signs that add information about the meaning to signs that carry the sound. — [Goldwasser & Handel 2024](https://doi.org/10.1177/25138502241234025)
- **Hangul:** letters grow by adding strokes, which makes a pool of look-alikes, and readers seem unsure at first which letter it is. — [Bae et al. 2024](https://doi.org/10.1177/17470218241278600)
- **Cree syllabics separate form and pose:** the shape is the consonant and the direction it points is the vowel. Literacy is said to have been among the highest in the world by the late 19th century. — [Wikipedia](https://en.wikipedia.org/wiki/Canadian_Aboriginal_syllabics). That is a historical claim, not a measurement of the script.
- **Bertin's visual variables** (secondary source): size can show amounts. Shape can't show order. Direction shows only a circular order. Neither shape nor direction jumps out in a search, unless the differences are large. — [Wikipedia](https://en.wikipedia.org/wiki/Visual_variable)
- **Redundant channels:** marking groups by colour *and* shape gave a large benefit for picking out groups fast. — [Nothelfer et al. 2017](https://doi.org/10.1037/xhp0000314). For reading off values, saying the same thing twice neither helped nor harmed. — [Chun 2017](https://doi.org/10.1080/15551393.2017.1343153)
- **Mixed-up dimensions:** showing two values as the length and height of one mark was among the worst of five designs. — [Zhao & Chen 2017](https://doi.org/10.48550/arxiv.1712.02333)

### Inferences
- The layers nest inside one shape, so nothing has to be stored apart. Egyptian and Chinese needed two separate parts for this. [argued]
- Unlike a determinative, the vague layer here has 230 values and no names. It is a rough picture and not a category such as "animal". [argued]
- Rule 3 then works in three steps: fewer lines, then more lines, then more signs. Of the 12,098 glyphs, 11,830 hold at least one legal glyph with one line fewer, so nearly every sign has vaguer relatives inside it. [measured] That inclusion is something a machine can check without any second layer: whatever is true of *seep* includes *enter*. [argued]
- Don't claim that people will *see* the vague layer first. Claim that it can be *read* first. [argued]

### Gaps
- No study was found on signs whose vague and exact meanings nest in this way.

## What does research say about likeness, sound symbolism, two codes and learning?

### Takeaway
Likeness helps people learn what a sign means, and a rule helps about as much. Sound symbolism is real but gives this script nothing. "Two codes are better than one" is now contested.

### Cited Findings
- Signs that resemble their meaning were learned and kept better by beginners in sign language. — [Beykirch et al. 1990](https://doi.org/10.1353/aad.2012.0563), [Lieberth & Gamble 1991](https://doi.org/10.1016/0021-9924(91)90013-9)
- Likeness helped people learn the pairing with the meaning. It made no difference to how exactly they reproduced the form. — [Sato et al. 2019](https://doi.org/10.1017/langcog.2019.37)
- Likeness helped learners while similarity between signs got in the way, in the same experiment. — [Griffith & Robinson 1980](https://openalex.org/W163905511)
- Purely conventional systems were as learnable as systems with likeness. Likeness only gave an early lead, and likeness on one dimension could disturb learning on another. — [Nielsen et al. 2017](https://openalex.org/W2785713519)
- Bouba/kiki held across speakers of 25 languages and 10 writing systems. — [Ćwiek et al. 2021](https://doi.org/10.1098/rstb.2020.0390). Others find that for literate people the curves of the *letters* do most of the work. — [Cuskley et al. 2015](https://doi.org/10.1007/s00426-015-0709-2). Angular katakana were matched with spiky figures. — [Oe et al. 2026](https://doi.org/10.3758/s13423-026-02969-6)
- Symbols such as $ are remembered better than their words, which was first explained by two codes. — [Roberts et al. 2023](https://doi.org/10.1167/jov.23.9.4575). Later work puts it down to distinct looks and calls the two-code account no longer viable. — [Higdon et al. 2024](https://doi.org/10.1177/17470218241235520). The benefit also appears in people who can't picture things. — [Yan et al. 2026](https://doi.org/10.1016/j.neuropsychologia.2026.109391)
- **Mirror images:** children confused left-right flips more than top-bottom flips, and both occurred. — [Uehara 2013](https://doi.org/10.4236/psych.2013.410104). In Korean readers, reversed letters disturbed word recognition more than letters with a stroke added or removed. — [Bae et al. 2026](https://doi.org/10.1016/j.jml.2026.104812). Such mistakes fade in primary school. — [Patro et al. 2024](https://doi.org/10.1007/s11145-024-10529-4)
- **Left to right as time is a habit of reading:** Hebrew readers show the reverse of English readers. — [Fuhrman & Boroditsky 2007](https://openalex.org/W2766580467). A short time with mirrored text flipped it in Dutch readers. — [Casasanto & Bottini 2013](https://doi.org/10.1037/a0033297)

### Inferences
- "Across is time" isn't natural, but it is learnt with any script written left to right. It fits this one and has nothing to do with faces, bodies or feelings. [argued]
- "Down is inward" has no evidence behind it. It is a convention like the depth of a hole. [guess]
- Every glyph is made of straight lines, and 0 to 2 sharp corners is all the "spikiness" there is. Bouba/kiki has nothing to hold on to. [argued]
- Nielsen's result supports a rule over pictures: a strict rule is as learnable, and rule 4 asks for one.
- Mirror opposites stay the main risk. *Enter* and *leave* are the pair one least wants to confuse. On average the two flips change 3.7 lines, and a half turn changes 4.3 [measured], but people don't see it by counting lines.

### Gaps
- No study was found on scripts where opposite meanings are mirror images.
- Fading of mirror mistakes was shown for letters a child sees daily, not for a thousand signs.

## Can one glyph be thing, happening and quality at once?

### Takeaway
Yes, if nothing ever switches. The glyph always names the whole course of something, as a noun. Position says only which noun belongs to which. Languages with weak word classes exist, but the strong claim about them is disputed, and in each case the *rule for what changes* is where it breaks.

### Cited Findings
- **Mundari, against:** it does have nouns and verbs. A language without the difference would need meanings that follow strictly from position, flexibility both ways, and this for the whole vocabulary. — [Evans & Osada 2005](https://doi.org/10.1515/lity.2005.9.3.351). **For:** its basic words are flexible. — [Hengeveld & Rijkhoff 2005](https://openalex.org/W1509732913)
- **Salish:** the difference vanishes in the predicate, but not for the things a sentence is about. — [Beck 2013](https://doi.org/10.1093/acprof:oso/9780199668441.003.0007). Nouns and verbs do differ. — [Koch & Matthewson 2009](https://doi.org/10.1515/thli.2009.007)
- **Tongan:** called flexible, but not all words go everywhere. — [Völkel 2017](https://doi.org/10.1075/sl.41.2.06vol). Across 36 Oceanic languages, flexibility is widespread, yet the usual tendencies hold. — [van Lier 2016](https://doi.org/10.1515/lingty-2016-0005)
- **Classical Chinese:** *whip* is also *to whip*, and *friend* is also *to treat as a friend*. The position decides, with help from guesses about the world. — [Sun 2020](https://doi.org/10.1515/9783110660791)

### Inferences
- Evans and Osada's three tests make a good checklist for rule 6. A constructed language can pass all three by decree, which no natural language has been shown to do. [argued]
- **The rule:** a sign names the course and all that is in it. *Soak* is the soaking, the soaked thing and the wetness, unsaid which. *Whip* must not silently turn into *to whip* in one place. [argued]
- **More exact by writing more:** when it matters, add a noun, as in *soak thing* or *soak time*. These are ordinary signs, not markers. [argued]
- **Why not a switch by position:** if each gap in a row can mean "narrows" or "does", a row of n signs has 2^(n−1) readings before any grouping, so 8 for four signs. One relation, "belongs to", has none of that. [argued, by counting]
- The shape can't show the difference either. All 13.56 bits are already spent on the meaning, and marking one of three kinds would cost log2(3) = 1.58 of them. [measured, argued]
- *Dog bite man* still needs an order rule for who does it. That is a matter for the sentence, not the glyph.

### Gaps
- No reading experiment was found on a text without word classes.

## Can sound, touch, gesture, tune and number be read off the glyph?

### Takeaway
Yes for sound, drawing and tune, all lossless or nearly so and by the same rule. The new sound has a short, vague form of one syllable and a long, exact form of three. Numbers don't work.

### Cited Findings

**Sound [measured]**
- *Short form:* each row of three points is one sound. The top row gives the first consonant (t d k g m n l), the middle row the vowel, and the bottom row the last consonant. The result is one syllable, and there are exactly 230 of them, one for each pattern of places.
- *Full form:* two more syllables say the lines above and below the middle row. An extra vowel is added in the few cases where the middle row is still open. All 12,098 full words are different, with 3.1 syllables on average. The current `tools/sounds.py` needs 2.15 but has no short form.
- *Flips can be heard:* a left-right flip swaps voiced and voiceless sounds (*tag* enter, *dak* leave). A top-bottom flip swaps the first and last consonant (*nad* soak, *dan* spread).
- *Similar shapes sound more similar than now:* the difference in lines and in sounds correlates at 0.43. With the current scheme it is 0.11 (20,000 random pairs, only shapes through the centre).
- *Slips:* in the full form a word has 5.4 others that differ by one sound. In the current scheme it has 27.4, because its words are shorter. These counts are for all shapes. A real vocabulary would use far fewer.

**Wilkins's problem**
- Wilkins himself wrote the word for barley where he meant tulip. Eco's reason: members of the same species are easy to muddle by ear and by eye. — [Eco, excerpt](https://therealsamizdat.com/2016/07/07/eco-an-open-classification/)
- Systematic forms help with learning categories, and arbitrary forms help with telling single meanings apart. The best vocabulary in simulations and experiments divided the work. — [Monaghan et al. 2011](https://doi.org/10.1037/a0022924), [Dingemanse et al. 2015](https://doi.org/10.1016/j.tics.2015.07.013)
- English is slightly more systematic than chance, mostly in early words. — [Monaghan et al. 2014](https://doi.org/10.1098/rstb.2013.0299)
- Over 1,900 languages, reuse of forms balances ease against mix-ups. Sharing *part* of a word is the compromise where sharing the whole word would be risky. — [Brochhagen et al. 2026](https://doi.org/10.1038/s41562-026-02488-3)
- Counter-evidence: words whose sound-alikes also mean similar things are learned earlier. — [Cassani & Limacher 2021](https://doi.org/10.1177/17470218211053472)

**Drawn as a movement**
- 2,408 glyphs (20%) can be drawn in one stroke. The others need 2 (6,868), 3 (2,650) or 4 (172). [measured]
- EdgeWrite reads letters only from the order in which the corners of a square are hit. Beginners were 18% more accurate with it than with Graffiti, at no significant difference in speed. — [Wobbrock et al. 2003](https://doi.org/10.1145/964696.964703). The abstract circulates with both "p > .05" and "p < .05", so the size of the effect is uncertain.

**Touched**
- 100 blindfolded people over 65 read raised Roman letters and a purpose-made line font faster and more accurately than Braille after 30 hours. The Braille was smaller, though. — [Chepaitis et al. 2004](https://doi.org/10.1080/13882350490886645)
- In raised pictures, oblique features were misread more often, especially at low resolution. — [Heldoorn et al. 2026](https://doi.org/10.1109/toh.2026.3711420)

**Played as a tune**
- Pitch goes with height: a contour seen going the other way slowed people down when judging a melody. — [Lacey et al. 2020](https://doi.org/10.1163/22134808-bja10034). People match melodies with line drawings of them. — [Prince et al. 2009](https://openalex.org/W2139776370)
- So a glyph is already a small score: three beats, three pitches, outside high and inside low. Backwards in time is the tune backwards, and inside out is the tune upside down. The notes alone give the 230 vague families, and slides between them give the lines. [argued]

**Number**
- Only 230 of the 512 patterns of nine points are legal, so they can't count in binary. The number of lines only runs from 3 to 8. [measured]

### Inferences
- Similar sound for similar meaning is good here **only with the short and long form together**. The short form groups and the long form separates, which is the division of work that Monaghan describes. [argued]
- The voiced and voiceless pairs are weak. *Tag* and *dak* sit close together, and they are opposites. Many languages also lose the difference at the end of a word. Sound is therefore a second channel and not a rescue for confused mirror images. [argued]
- Say the full form by default, and the short form when the vague one is meant. [guess]
- Read as a gesture, forks have no natural drawing order. A fixed rule is needed: left to right, then top to bottom. [argued]

### Gaps
- Nobody has listened to these syllables. The assignment of sounds to rows is arbitrary beyond the flips.

## What does "multimodal" mean elsewhere, and what should be rejected?

### Takeaway
In social semiotics a mode earns its place by doing something the others can't. By that test only places, roles, lines and pose qualify inside a glyph.

### Cited Findings
- Kress describes what a mode is good for as the "potentials and limitations of specific modes". The same review doubts that the term explains much, and asks instead what about a form makes it fit what it should express. — [Bezemer 2023](https://doi.org/10.1515/text-2022-0055)
- Opposite meanings in 27 sign languages partly follow directions in space, but the main prediction failed: negative signs were generally made *higher*. — [Börstell & Lepic 2020](https://doi.org/10.1075/sll.00046.bor)

### Inferences: what to reject, and why
- **Facing sides of neighbours.** Two random glyphs share a row where they meet 95% of the time [measured], so it says almost nothing. It would also change a meaning by accident.
- **Outline and closed sides.** Fully determined by the lines. A meaning of its own would say something twice or contradict it.
- **Sharp corners, number of ends, branching type as separate codes.** Too few values or too uneven, and they would need a list to learn. That is hand-picking.
- **Thing/happening/quality by position.** It breaks "one idea, one sign", because the same sign would mean three things.
- **Good and bad as up and down.** It rests on feelings, and the evidence from signing doesn't support it either.
- **Numbers read from any glyph.** There is no visible sign of when to read it so. That would be a hidden layer.
- **Quarter turns as a meaning.** They would swap time with depth, which says nothing. *Doorway* and *bottleneck* are each other's quarter turn, and nothing connects them.
- **"Half a turn is the opposite".** With two axes there are two kinds of opposite, *undone* and *inside out*, and half a turn does both at once. Half a turn of *enter* is another way of entering: `bo-no no-ne ne-ai`, outside until now and then in. So the old rule should go. [argued, checked in code]

### Gaps
- "Multimodal" was the owner's only word. If they meant one particular reading, such as sound only, the table above still holds row by row.
- I read little of the social-semiotic literature, and only abstracts. It offers a vocabulary more than evidence.
