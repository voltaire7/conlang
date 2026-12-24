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

12,098 shapes follow these rules, and every one of them says something. 3,305 have a word or a sign of grammar. The others are events that no word in the dictionary is for. It's fine if accelerando has the same glyph.

## Glyphs are procedural

Every line of a glyph has a meaning, and always the same one. The rows are outside, edge and inside, and the columns are before, now and after. A level line stays, an upright line touches, and a slanted line crosses over. So a glyph is one connected event. Upside down, inside and outside trade places, and in a mirror, time runs backwards.

A common word is one glyph, and no two words share one. All other words are a row of whole ideas, after a sign that says how many. Upside down, it's the same word about the other one. The 48 shapes that are the same upside down are kept for grammar.

`events.txt` has the lines of 126 ideas. Those were chosen by hand, by asking what happens in the idea, coldly and without putting humans in the middle. All other glyphs are made by a program: `./translate.py arrange` gives each common word (those in the test sentences and in `common.txt`) lines that its ideas in `spelling.txt` have, and writes them there. Never change those lines by hand. What a word means exactly is still written in atoms.

Anything that draws glyphs must check these rules for every glyph it makes.

## Text is a grid too

Every glyph sits in its own 3×3 cell, and all cells lie on one big grid. There is no space between words. An empty 3×3 cell ends a sentence, and it's never used for anything else. There is no punctuation made of points: it was tried, and it didn't look good. Grammar is glyphs too, and stands in front of what it's about.

## Commit and push yourself, as you see fit

Commit and push when you think it makes sense, without asking first. Commit directly to `master`: no other branches, and no pull requests. Run `./grids.py`, `./dictionary.py`, `./translate.py test`, `./proofs.py` and `./tests.py` before that.
