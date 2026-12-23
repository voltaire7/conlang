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

12,098 shapes follow these rules. Accelerando's 8,192 are the simplest of them, with the fewest lines and sharp corners. Follow the rules, but don't copy its glyphs: use the harder shapes, which it doesn't have.

## Glyphs are procedural

A program makes every glyph from its meaning by rule, and can turn it back into that meaning. No glyph is drawn or picked by hand, and there is no table of shapes to look up.

Anything that draws glyphs must check these rules for every glyph it makes.

## Text is a grid too

Every glyph sits in its own 3×3 cell, and all cells lie on one big grid. A space between words is an empty 3×3 cell, and nothing else. There is an empty row between sentences.

## Commit and push yourself, as you see fit

Commit and push when you think it makes sense, without asking first. Commit directly to `master`: no other branches, and no pull requests. Run `./grids.py`, `./dictionary.py`, `./translate.py test`, `./proofs.py` and `./tests.py` before that.
