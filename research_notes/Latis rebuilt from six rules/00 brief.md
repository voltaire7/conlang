# Brief: rethink Latis from six rules

Latis is a constructed written language made of glyphs. Its owner wants the whole project rethought from these six rules, which are fixed and may not be bent, reworded or added to:

1. Glyphs follow accelerando's rules (below).
2. The meaning of a word can be inferred from the parts of its glyph.
3. Vague by default, and more exact the more you write.
4. Procedural is better than hand-picked.
5. The language is cold and nihilistic. Nothing puts humans in the middle.
6. Everything is a noun. One idea is one sign (move = movement, happy = happiness).

Accelerando's shape rules: one 3x3 grid of points; joined up; lines never cross; touches all four sides; 3 to 8 lines, each between two neighbouring points (20 possible lines, diagonals included); no closed loops; at most 3 lines meet at a point; at most 2 corners sharper than a right angle. `tools/glyphs.py` in /home/user/conlang has code for them (`LINES`, `broken`, `shapes()`). It adds a ninth-point rule ("goes through the centre") that is NOT one of the six rules and can go: without it there are 12,098 shapes, with it 11,278.

Everything else can be thrown away: the compass, the chain, the dictionary, the phrases, the grammar.

The owner's own words for this request:
> a suggestion to consider: what if a line changes the value of the other points on a line? what if glyphs were multimodal? also, why is 'and equal y exterior equal interior x equal x x equal potential successor equal interior x equal x x y' still a thing? I told you: if it can't be represented by the glyphs, it goes away.

So there may be NO second layer. Today each word also has a hidden definition in 16 "atoms" (45 atoms in the middle case), which the glyph doesn't show; the contradiction checker needs it. That layer is gone in the new design. Whatever a machine can know about a word must be readable from its glyph, or from other Latis glyphs.

What is there now (see README.md, guide/grammar.md, words/glyphs.txt, words/phrases.txt): 8 step directions with fixed meanings (around/inside, before/after, more/less, could be/really is), paths from the centre, 911 signs whose lines were described by hand by language models, 7,574 words that are phrases of 2 to 4 signs, half a turn = opposite, a sentence is a chain (dog bite man). Blind model readers picked a common word from its lines, one of five, 101 times in 200 (chance 40). Earlier research is in `reports/Best form for Latis.md` and `research_notes/Best form for Latis/`.

Style choices that the owner likes (not rules): one grid of cells, no spaces, an empty cell only ends a sentence, one colour, no dots, points or diamonds, few repeated signs, plain names. Denser than English is no longer required, but short is still nice.

Ground rules for everyone working on this:
- Don't change, commit or push anything in the repository. Write only in this folder and in /tmp/claude-0/s/127178390579/scratchpad.
- Don't put the project's name, repository or anything about its owner in web searches or requests. Search for the general topic.
- Be honest about what is measured, what is argued, and what is a guess. Model readers aren't people. Say so.
- Python 3, standard library first. Keep scripts to about a minute each.
- Prefer a definite recommendation with its weaknesses over a survey.
