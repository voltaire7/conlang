#!/usr/bin/env python3
"""Fills the website in docs/ with the signs, words and drawings of Latis.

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

import contradictions
import glyphs
import laws
import reading
import say
import sounds
import translate

DOCS = glyphs.HERE / "docs"
SOURCES = [f"tools/{name}.py" for name in "agreement compute contradictions dictionary doubt english glyphs grids laws reading say sounds translate website".split()] + [
    "words/glyphs.txt", "words/kinds.txt", "words/laws.txt", "words/grids.txt", "words/phrases.txt", "words/families.txt", "words/dictionary/*.txt", "texts/texts.txt",
    "english/english.txt", "english/idioms.txt", "english/doubts.txt", "english/rewordings.txt", "english/translate-tests.txt", "english/say-tests.txt"]  # what the translator needs in the browser
SAMPLES = [
    "The wolf hunted a sheep. The fire burned the wood. The snow melted.",
    "The old man heard a wolf. He was afraid, so he made a fire.",
    "The house by the sea is cold in winter. Nobody lives there.",
    "The dog that the woman fears bit the man.",
    "Billy Butcher met a girl called Rose. Her dog is named Star. Star is young.",
    "Why did the empire fall?",
    "If nobody helps us, we will all die.",
    "The astronaut looked at the earth through a telescope.",
    "I would rather die than live without you.",
    "Two plus two is four. Five is more than two.",
]

KEYS = {shape: chr(0x4E00 + i) for i, shape in enumerate(glyphs.shapes())}
VOICE = sounds.Sounds()
SYLLABLES = {sound: chr(0x100 + i) for i, sound in enumerate(VOICE.all())}


def code(row):
    """A row of signs as a string. Each letter stands for a shape."""
    return "".join(KEYS[shape] for shape in glyphs.signs().shapes(row))


def translated(it, text, exact=False):
    """What the page shows for a text. It calls this too, inside the browser."""
    writer = say.Say(it)
    signs = writer.text(text, exact)
    names = {" ".join(row): name for name, row in writer.names.items() if row[0] in glyphs.DIGITS}
    lines = it.text(text)
    said = " ".join(w for _, words, _ in lines for w in words)
    return {
        "lines": [[english, [code(row) for row in rows], [text for row in rows for text in reading.tell(row)]] for english, rows in signs],
        "names": [f"“{row}” is {name}" for row, name in names.items()],
        "made": [f"{word} = {how[1]}" for word, how in it.english.derived.items() if how and re.search(rf"\b{word}\b", said)],
        "unknown": list(dict.fromkeys(it.unknown)),
        "lost": list(dict.fromkeys(some for some in it.loose if some)),
        "light": list(dict.fromkeys(it.light)),
        "doubts": [[english, "; ".join(why)] for english, why in it.doubts],
        "sums": [f"{english} {said}" for english, said in it.sums],
        "grammar": [f"“{wrong}” should be “{should}”." for _, wrong, should in dict.fromkeys(it.mistakes)],
        "clash": [error for error, _ in contradictions.find(it, lines)],
    }


def drawings():
    """Every glyph as [the name of its sign, its lines, its outline, its syllables, which of the texts it says]. Without a sign, the name is empty."""
    points, texts, out, names = {}, {}, [], glyphs.signs().name

    def edge(shape):
        return "".join(chr(0x100 + points.setdefault(tuple(round(k, 3) for k in point), len(points))) for point in glyphs.outline(shape))

    for shape in KEYS:
        if wrong := glyphs.broken(shape):
            raise glyphs.Problem(f"a glyph {', '.join(wrong)}")
        out.append([names.get(shape, ""), "".join(chr(97 + i) for i, line in enumerate(glyphs.LINES) if line in shape), edge(shape), "".join(map(SYLLABLES.get, VOICE.glyph(shape))), texts.setdefault(glyphs.caption(shape), len(texts))])
    return list(points), list(texts), out


def data():
    it = translate.Translator()
    latis, signs = it.latis, glyphs.signs()
    others = {}
    for other, name in latis.same.items():
        if other != name:
            others.setdefault(name, []).append(other)
    words = [[name, others.get(name, []), code(signs.row(name)), latis.topic.get(name, "core")]
             for name in sorted([*latis.core, *latis.made], key=str.lower) if latis.topic.get(name) != "families" and signs.row(name)]
    points, texts, shapes = drawings()
    return {
        "lines": [[*a, *b] for a, b in glyphs.LINES],
        "points": points,
        "says": texts,
        "glyphs": shapes,
        "signs": [[name, kind, signs.says.get(name, ""), KEYS[signs.shape[name]], signs.family[name]] for name, kind in signs.kind.items()],
        "pairs": [[name, other] for name, other in signs.other.items() if name < other and other in signs.kind and name in signs.kind],
        "laws": len(set(signs.law.values())),
        "syllables": VOICE.all(),
        "slot": sounds.SLOT,
        "words": words,
        "texts": {title: [[english, [code(row)], reading.tell(row)] for row, english in lines] for title, lines in glyphs.texts()},
        "samples": [[text, translated(it, text), translated(it, text, True)] for text in SAMPLES],
    }


def icon():
    """The logo: the glyph for "house"."""
    path = "L".join(f"{5 + 11 * x:.2f} {5 + 11 * y:.2f}" for x, y in glyphs.outline(glyphs.signs().shape["house"]))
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
        for path in [path for name in SOURCES for path in sorted(glyphs.HERE.glob(name))]:
            entry = zipfile.ZipInfo(str(path.relative_to(glyphs.HERE)), (2026, 1, 1, 0, 0, 0))  # the same bytes every time
            entry.compress_type = zipfile.ZIP_DEFLATED
            out.writestr(entry, path.read_bytes())
    for name in ("glyphs.svg", "texts.svg"):
        (DOCS / name).write_bytes((glyphs.HERE / "pictures" / name).read_bytes())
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
