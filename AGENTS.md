# Rules for Latis

## Glyphs follow accelerando's rules

This is a hard constraint. Every glyph is one 3×3 grid of points, and:

1. It is joined up: one shape, no loose pieces.
2. No two lines cross. They only meet at points.
3. It fills the grid: it touches all four sides.
4. It has 3 to 8 lines, each between two neighbouring points.
5. It has no small closed triangles (three points, all neighbours, joined by three lines).

All 8,192 accelerando glyphs follow these rules. Follow the rules, but don't copy its glyphs.

## Glyphs are procedural

A program makes every glyph from its meaning by rule, and can turn it back into that meaning. No glyph is drawn or picked by hand, and there is no table of shapes to look up.

Anything that draws glyphs must check these rules for every glyph it makes.

## Text is a grid too

Every glyph sits in its own 3×3 cell, and all cells lie on one big grid. A space between words is an empty 3×3 cell, and nothing else. There is an empty row between sentences.
