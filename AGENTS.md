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

`glyphs.txt` has the paths of all signs. They are described by hand, by asking what a thing is, coldly and without putting humans in the middle. `./glyphs.py try "B>O I>A"` says whether a shape is free. Two rules keep signs apart, and `./glyphs.py` checks them:

- Two signs differ in at least two lines.
- Half a turn is the opposite. Two signs may only be each other's half turn if they are opposites, and then it's written as `cold = turned hot`.

## Few signs, many words

Only common words have a sign. All others are a phrase of two to four signs in `phrases.txt`, and no two words have the same phrase. Each sign narrows the ones after it, and the last one is what it is: `telescope = far see tool`. A name for a sign must be a word that people understand.

What a word means exactly is written in atoms, in `grids.txt` and `dictionary/`. The atoms and the lines are two layers, and `grammar.md` and `exact.md` explain them.

## Vague by default

The order of words always counts. What isn't said stays open, and whoever wants to be exact writes more. Leave out what nobody could misread, above all the claim sign `:`.

## Text is a grid too

Every glyph sits in its own 3×3 cell, and all cells lie on one big grid. There is no space between words. An empty 3×3 cell ends a sentence, and it's never used for anything else. All glyphs have the same colour, grammar as well.

Anything that draws glyphs must check these rules for every glyph it makes.

## Commit and push yourself, as you see fit

Commit and push when you think it makes sense, without asking first. Commit directly to `master`: no other branches, and no pull requests. Run `./glyphs.py`, `./grids.py`, `./dictionary.py`, `./translate.py test`, `./proofs.py` and `./tests.py` before that. If the translator says something else on purpose, run `./translate.py learn` and read what changed. After any change to words or signs, run `./glyphs.py draw`, `./proofs.py draw` and `./website.py`.
