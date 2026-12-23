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

12,098 shapes follow these rules. 11,807 of them mean something, and the other 291 have a half that means nothing. It's fine if accelerando has the same glyph.

## Glyphs are procedural

A glyph is two building blocks: the lines that touch its top row are one, and the lines that touch its bottom row are another, upside down. Partners such as *good* and *bad* are mirror images. Whoever knows the blocks can read every glyph.

A program makes every glyph from its blocks by rule, and can turn it back into them. No glyph is drawn or picked by hand. `blocks.txt` only says which block has which place in the order of all halves, and `./translate.py arrange` chooses those places. Every word needs a spelling of its own in `spelling.txt`, and what it means exactly is still written in atoms.

Anything that draws glyphs must check these rules for every glyph it makes.

## Text is a grid too

Every glyph sits in its own 3×3 cell, and all cells lie on one big grid. There is no space between words. The last glyph of a word has a block at the top, and in all the glyphs before it the top is empty, so a full top ends a word. An empty 3×3 cell ends a sentence, and it's never used for anything else. There is no punctuation made of points: it was tried, and it didn't look good. Grammar is written in blocks, joined to the word it belongs to.

## Commit and push yourself, as you see fit

Commit and push when you think it makes sense, without asking first. Commit directly to `master`: no other branches, and no pull requests. Run `./grids.py`, `./dictionary.py`, `./translate.py test`, `./proofs.py` and `./tests.py` before that.
