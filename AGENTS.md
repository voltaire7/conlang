# Rules for Latis

## The language

These thirteen rules don't change unless the owner of the project explicitly says so. If one of them gets in the way, say so and ask, but don't bend it, reword it or add to it.

1. **Glyphs follow accelerando's rules.** They're listed below. Every glyph the rules allow gets used.
2. **The meaning of a word can be inferred from the parts of its glyph.**
3. **Vague by default, and more exact the more you write.**
4. **Procedural is better than hand-picked.** Opposites and contradictions, for example, follow from the meanings and are never listed.
5. **Reductionist.** Everything is described as physics and mathematics, built up from the simplest parts. Nothing counts as basic just because humans find it obvious.
6. **Everything is a noun.** *Move* is *movement* and *happy* is *happiness*.
7. **The language is capable of proofs and sums.**
8. **It's oligosynthetic.** It doesn't need a glyph that means exactly *wolf*.
9. **Every line has a reason.** Take one away, and it's clear what changed.
10. **Any shape you draw means something,** whether humans have a word for it or not.
11. **The foundation matters most:** it has to carry the axioms of mathematics and also describe a wolf.
12. **Mathematical elegance is more important than human understanding.**
13. **Rotating glyphs and flipping them along the axes should make sense and be interesting.**

Everything else about the language can change. How it works now is in `README.md` and `guide/`, and how text looks is in `guide/style.md`.

## Accelerando's rules

Every glyph is one 3×3 grid of points, and:

1. It is joined up: one shape, no loose pieces.
2. No two lines cross. They only meet at points.
3. It fills the grid: it touches all four sides.
4. It has 3 to 8 lines, each between two neighbouring points.
5. It has no closed loops, so it is always open, like a twig.
6. At most 3 lines meet at a point.
7. It has at most 2 sharp corners, narrower than a right angle.

It's fine if accelerando has the same glyph. Anything that draws glyphs must check these rules for every glyph it makes.

## Keep the root folder empty

Only `README.md` and `AGENTS.md` are in `/`. Programs go in `tools/`, the language in `words/`, English in `english/`, drawings in `pictures/`. `docs/` is the website, and GitHub needs that name.

## Commit and push yourself, as you see fit

Commit and push when you think it makes sense, without asking first. Commit directly to `master`: no other branches, and no pull requests. Run `tools/glyphs.py`, `tools/axioms.py`, `tools/translate.py test` and `tools/tests.py` before that. If the translator says something else on purpose, run `tools/translate.py learn` and read what changed. After any change to words or signs, run `tools/glyphs.py draw`, `tools/axioms.py draw` and `tools/website.py`.
