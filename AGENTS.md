# Rules for Latis

## Glyphs follow accelerando's rules

This is a hard constraint. Every glyph is one 3×3 grid of points, and:

1. It is joined up: one shape, no loose pieces.
2. No two lines cross. They only meet at points.
3. It fills the grid: it touches all four sides.
4. It has 3 to 8 lines, each between two neighbouring points.
5. It has no closed loops, so it is always open, like a twig.
6. At most 3 lines meet at a point.
7. It has at most 2 sharp corners, narrower than a right angle.
8. It goes through the centre. This one is ours, and accelerando doesn't have it.

11,278 shapes follow these rules. It's fine if accelerando has the same glyph. No signs made of dots, points or diamonds: they were tried, and they leave too much empty space.

## A glyph is a compass

Its centre is the thing itself, and every line is one step. Only the direction counts, and it always means the same: around, inside, before, after, more, less, could be, really is. So the lines of any glyph can be read, also of the 10,000 that aren't a sign.

`words/glyphs.txt` has the paths of all signs. They are described by hand, by asking what a thing is, coldly and without putting humans in the middle. `tools/glyphs.py try "B>O I>A"` says whether a shape is free. Two rules keep signs apart, and `tools/glyphs.py` checks them:

- Two signs differ in at least two lines.
- Half a turn is the opposite. Two signs may only be each other's half turn if they are opposites, and then it's written as `cold = turned hot`.

## Few signs, many words

Only common words have a sign. All others are a phrase of two to four signs in `words/phrases.txt`, and no two words have the same phrase. Each sign narrows the ones after it, and the last one is what it is: `telescope = far see tool`. A name for a sign must be a word that people understand.

What a word means exactly is written in atoms, in `words/grids.txt` and `words/dictionary/`. The atoms and the lines are two layers, and `guide/grammar.md` and `guide/exact.md` explain them.

## Opposites are never listed

What contradicts what follows from the definitions, or from half a turn. If the checker misses a pair, make the definition say it. Don't write the pair down.

## No word classes

Every sign names a thing or a happening, and nothing asks which. If English has two words for one idea, Latis has one sign: *move* and *movement*, *happy* and *happiness*, *sun* and *sunny*. Such pairs are in `words/dictionary/28-one-idea.txt`, or under "The same thing" in `words/phrases.txt`. Only different things get different words, such as *teach* and *teacher*.

## A sentence is a chain

Every sign holds on to its neighbours. What happens stands between who does it and what it's done to, and a thing in the middle belongs to both sides: *woman fear dog bite man*. What stands before a thing narrows it, and what stands after it says something about it. No sign may only hold a sentence together, so there are no brackets and no claim sign. Repeat as few signs as you can.

## Vague by default

The less you write, the vaguer it is, and the more you write, the more exact it is. What isn't said stays open. Leave out what nobody could misread. Order only has to decide where a sentence could be misread, but the translator always writes the same order. Latis has to stay denser than English: fewer signs than English has words.

## Text is a grid too

Every glyph sits in its own 3×3 cell, and all cells lie on one big grid. There is no space between words. An empty 3×3 cell ends a sentence, and it's never used for anything else. All glyphs have the same colour, grammar as well.

Anything that draws glyphs must check these rules for every glyph it makes.

## Keep the root folder empty

Only `README.md`, `AGENTS.md` and `run-website.command` are in `/`. Programs go in `tools/`, the language in `words/`, English in `english/`, drawings in `pictures/`. `docs/` is the website, and GitHub needs that name.

## Commit and push yourself, as you see fit

Commit and push when you think it makes sense, without asking first. Commit directly to `master`: no other branches, and no pull requests. Run `tools/glyphs.py`, `tools/grids.py`, `tools/dictionary.py`, `tools/translate.py test`, `tools/proofs.py` and `tools/tests.py` before that. If the translator says something else on purpose, run `tools/translate.py learn` and read what changed. After any change to words or signs, run `tools/glyphs.py draw`, `tools/proofs.py draw` and `tools/website.py`.
