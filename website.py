#!/usr/bin/env python3
"""Fills the website in docs/ with the words, glyphs and drawings of Latis.

  website.py          write docs/data.json, docs/latis.zip and the drawings again
  website.py serve    do that, and open the site in the browser
"""
import hashlib
import json
import re
import sys
import webbrowser
import zipfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import grids
import sounds
import translate

DOCS = grids.HERE / "docs"
SOURCES = ["grids.py", "grids.txt", "blocks.txt", "spelling.txt", "dictionary.py", "english.py", "english.txt", "idioms.txt", "families.txt", "compute.py", "doubt.py", "doubts.txt", "rewordings.txt", "sounds.py", "translate.py"]  # what the translator needs in the browser
SAMPLES = [
    "The old man heard a wolf. He was afraid, so he made a fire.",
    "2 is equal to 1 plus 1. If 3 times x minus 4 is 11, what is x? 1 plus 1 is 3.",
    "Billy Butcher met a girl called Rose. Her dog is named Star. Star is young.",
    "Why did the empire fall?",
    "If nobody helps us, we will all die.",
    "The bridge that the soldiers destroyed was very old.",
    "I would rather die than live without you.",
    "The mouse is afraid of the cat, and the cat is afraid of the dog.",
]


GLYPHS = {shape: chr(0x4E00 + i) for i, shape in enumerate(grids.shapes())}
BLOCKS = {name: chr(0x100 + i) for i, name in enumerate(grids.blocks().half)}
VOICE = sounds.Sounds()
SYLLABLES = {sound: chr(0x100 + i) for i, sound in enumerate(VOICE.all())}


def code(latis, texts):
    """A sentence, as one string for each text. Its words have a slash between them, and each is glyphs:blocks:syllables, as letters that stand for places in the data."""
    return ["/".join(map(code_of, words)) for words in grids.in_words(latis, texts)]


def code_of(word):
    """The same for one row of blocks."""
    return ":".join(("".join(map(GLYPHS.get, grids.drawn(word))), "".join(map(BLOCKS.get, word)), "".join(map(SYLLABLES.get, VOICE.word(word)))))


def translated(it, text):
    """What the page shows for a text. It calls this too, inside the browser."""
    lines = it.text(text)
    said = " ".join(w for _, words, _ in lines for w in words)
    return {
        "lines": [[english, words, code(it.latis, words)] for english, words, rows in lines],
        "made": [f"{word} = {how[1]}" for word, how in it.english.derived.items() if how and re.search(rf"\b{word}\b", said)],
        "unknown": list(dict.fromkeys(it.unknown)),
        "lost": list(dict.fromkeys(some for some in it.loose if some)),
        "light": list(dict.fromkeys(it.light)),
        "doubts": [[english, "; ".join(why)] for english, why in it.doubts],
        "sums": [f"{english} {said}" for english, said in it.sums],
        "clash": [[s, w] for s, w in grids.clash(it.latis, [rows for _, _, rows in lines]) or []],
    }


def edge(points, lines):
    return "".join(chr(0x100 + points.setdefault(tuple(round(k, 3) for k in point), len(points))) for point in grids.outline(lines))


def drawings():
    """Every glyph as [upper block, lower block, which bar, its lines, its outline]. A space stands for a half without a meaning."""
    points, out, signs = {}, [], grids.blocks()
    for shape in GLYPHS:
        if wrong := grids.broken(shape):
            raise grids.Problem(f"a glyph {', '.join(wrong)}")
        two = grids.halves(shape)
        out.append(["".join(BLOCKS.get(signs.names.get(half), " " if half in signs.empty else "?") for half in two), grids.pairs()[two].index(shape), "".join(chr(97 + grids.LINES.index(line)) for line in sorted(shape)), edge(points, shape)])
    return list(points), out


def data():
    it = translate.Translator()
    latis, signs = it.latis, grids.blocks()
    others = {}
    for other, name in latis.same.items():
        if other != name:
            others.setdefault(name, []).append(other)
    number = {atom: f"{n:x}" for n, atom in enumerate([a for a, _ in latis.atoms] + [b for _, b in reversed(latis.atoms)])}
    words = [[name, others.get(name, []), latis.says[name] if name in latis.core else latis.made[name], code_of(latis.spelling[name]), latis.topic.get(name, "core"), "".join(number[atom] for atom in latis.words[latis.find(name)])]
             for name in sorted([*latis.core, *latis.made], key=str.lower) if latis.topic.get(name) != "families" and (name in latis.spelling)]
    points, glyphs = drawings()
    return {
        "lines": [[*a, *b] for a, b in grids.LINES],
        "atoms": [[*pair, latis.takes[pair[0]]] for pair in latis.atoms],
        "points": points,
        "glyphs": glyphs,
        "blocks": [[name, re.sub(r" \(\d\)$", "", signs.says[name]), int(name in signs.ideas), SYLLABLES[VOICE.of[name]], signs.partner.get(name, "")] for name in signs.half],
        "syllables": VOICE.all(),
        "slot": sounds.SLOT,
        "words": words,
        "story": [[english, names, code(latis, names), says] for english, names, _, says in grids.story(latis)],
        "samples": [[text, translated(it, text)] for text in SAMPLES],
    }


def logo():
    return grids.drawn(grids.spellings()[0]["window"])[0]


def icon():
    """The logo: the glyph for "window", house over light."""
    points = grids.outline(logo())
    path = "L".join(f"{5 + 11 * x:.2f} {5 + 11 * y:.2f}" for x, y in points)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" fill="#000"/><path d="M{path}Z" fill="#5dff62"/></svg>\n'


def stamp():
    """Write the version of the site into its page: it changes when any of its files does. So a browser with old files gets all the new ones."""
    files = [DOCS / name for name in ("app.js", "style.css", "data.json", "latis.zip", "sounds.mp3")]
    version = hashlib.sha256(b"".join(path.read_bytes() for path in files)).hexdigest()[:10]
    page = DOCS / "index.html"
    page.write_text(re.sub(r'"(app\.js|style\.css)(\?v=\w+)?"', rf'"\1?v={version}"', page.read_text()))


def build():
    DOCS.mkdir(exist_ok=True)
    (DOCS / "icon.svg").write_text(icon())
    (DOCS / "data.json").write_text(json.dumps(data(), ensure_ascii=False, separators=(",", ":")))
    with zipfile.ZipFile(DOCS / "latis.zip", "w", zipfile.ZIP_DEFLATED) as out:
        for path in [*(grids.HERE / name for name in SOURCES), *sorted((grids.HERE / "dictionary").glob("*.txt")), grids.HERE / "website.py"]:
            entry = zipfile.ZipInfo(str(path.relative_to(grids.HERE)), (2026, 1, 1, 0, 0, 0))  # the same bytes every time
            entry.compress_type = zipfile.ZIP_DEFLATED
            out.writestr(entry, path.read_bytes())
    for name in ("grids.svg", "grids-story.svg"):
        (DOCS / name).write_bytes((grids.HERE / name).read_bytes())
    stamp()
    print("wrote docs/")


def serve():
    """Shows the site in the browser, until Ctrl+C."""
    show = partial(SimpleHTTPRequestHandler, directory=DOCS)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", 8080), show)
    except OSError:  # something else is there already
        server = ThreadingHTTPServer(("127.0.0.1", 0), show)
    url = f"http://localhost:{server.server_port}"
    print(f"{url} (Ctrl+C stops it)", flush=True)
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    build()
    if sys.argv[1:] == ["serve"]:
        serve()
