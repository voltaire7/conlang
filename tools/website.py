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

import axioms
import contradictions
import glyphs
import lines
import say
import sounds
from vocabulary import Vocabulary

DOCS = glyphs.HERE / "docs"
SOURCES = [f"tools/{name}.py" for name in "agreement axioms contradictions doubt english glyphs lines say sounds translate vocabulary website".split()] + [
    "words/glyphs.txt", "words/phrases.txt", "words/axioms.txt", "words/theorems.txt", "texts/texts.txt",
    "english/english.txt", "english/words.txt", "english/families.txt", "english/idioms.txt", "english/doubts.txt"]  # what the translator needs in the browser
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
    "Two plus three is five. Two times three is six. Two plus two is five.",
]

THREADS = ["dog eat meat", "child man old dead", "mother wolf", "fire burn wood", "I have mother", "woman fear dog bite man"]  # as in app.js

KEYS = {shape: chr(0x4E00 + i) for i, shape in enumerate(glyphs.shapes())}
VOICE = sounds.Sounds()
SYLLABLES = {sound: chr(0x100 + i) for i, sound in enumerate(VOICE.all())}


def code(row):
    """A row of signs as a string. Each letter stands for a shape."""
    return "".join(KEYS[shape] for shape in glyphs.signs().shapes(row))


def law(rows):
    """The two rows of a law, as code: each side is a list of rows."""
    return ["".join(KEYS[shape] for shape in row) for row in rows]


def translated(text, exact=False):
    """What the page shows for a text. It calls this too, inside the browser."""
    writer = say.Say()
    said, every = writer.text(text, exact), axioms.axioms()
    rows = [row for _, some in said for row in some]
    shown = [english for english, some in said for _ in some]
    it = writer.it
    return {
        "lines": [[english, [code(row) for row in some], [one for row in some for one in glyphs.told(row)]] for english, some in said],
        "names": [[name, KEYS[glyphs.signs().shape[writer.names[name][0]]], "".join(VOICE.glyph(glyphs.signs().shape[writer.names[name][0]]))] for name in writer.sounding],
        "made": [f"{word} = {how[1]}" for word, how in it.english.derived.items() if how and re.search(rf"\b{word}", text.lower())],
        "unknown": list(dict.fromkeys([*it.unknown, *writer.missing])),
        "doubts": [[english, "; ".join(why)] for english, why in writer.doubts],
        "sums": [[english, law([every.row(" ".join(above))]), law([every.row(" ".join(below))]), note] for english, above, below, note in writer.sums],
        "grammar": [f"“{wrong}” should be “{should}”." for _, wrong, should in dict.fromkeys(it.mistakes)],
        "clash": [f"“{shown[n]}” {why[:1].upper()}{why[1:]}." if k == n else f"“{shown[k]}” and “{shown[n]}” {why[:1].upper()}{why[1:]}." for k, n, why in contradictions.find(rows)],
    }


def drawings():
    """Every glyph as [the name of its sign, its lines, its syllables, the sentences that its lines say]. Without a sign, the name is empty. The page draws them itself."""
    said, out, names = {}, [], glyphs.signs().name
    for shape in KEYS:
        if wrong := glyphs.broken(shape):
            raise glyphs.Problem(f"a glyph {', '.join(wrong)}")
        says = "".join(chr(0x100 + said.setdefault(one, len(said))) for one in lines.tell([shape]))
        out.append([names.get(shape, ""), "".join(chr(97 + i) for i, line in enumerate(glyphs.LINES) if line in shape), "".join(map(SYLLABLES.get, VOICE.glyph(shape))), says])
    return list(said), out


def data():
    words, signs, every = Vocabulary(), glyphs.signs(), axioms.axioms()
    others = {}
    for other, name in words.same.items():
        others.setdefault(name, []).append(other)
    listed = [[name, others.get(name, []), code(signs.row(name)), words.topic[name], *([[code(row) for row in signs.rows(name)[1:]]] if signs.rows(name)[1:] else [])] for name in sorted(words.kind, key=str.lower) if signs.row(name)]
    said, shapes = drawings()
    sums = {}
    for text in ("1 + 1 = 2", "2 + 3 = 5", "7 + 5 = 12", "2 * 3 = 6", "3 * 4 = 12"):
        rows, _, _ = axioms.prove(text)
        sums[text.replace("*", "×")] = law([every.row(row) for row in rows])
    sums["a machine"] = law([every.row(row) for row in axioms.run("busy beaver")])
    return {
        "lines": [[*a, *b] for a, b in glyphs.LINES],
        "half": glyphs.HALF,
        "says": said,
        "glyphs": shapes,
        "signs": [[name, kind, signs.says.get(name, ""), KEYS[signs.shape[name]]] for name, kind in signs.kind.items()],
        "syllables": VOICE.all(),
        "slot": sounds.SLOT,
        "words": listed,
        "axioms": [[every.group[name], name, *map(law, some), name in every.forwards] for name, some in every.written.items()],
        "theorems": [[name, *map(law, every.read(says)), steps] for name, says, steps in axioms.proved()],
        "sums": sums,
        "texts": {title: [[english, [code(row)], glyphs.told(row)] for row, english in some] for title, some in glyphs.texts()},
        "told": {text: glyphs.told(text.split()) for text in THREADS},
        "called": {KEYS[glyphs.signs().shape[sign]]: sign for _, some in glyphs.texts() for row, _ in some for sign in row if glyphs.is_name(sign)},
        "samples": [[text, translated(text), translated(text, True)] for text in SAMPLES],
    }


def icon():
    """The logo: the glyph for "wolf"."""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0b0d0b"/><path d="{glyphs.path(glyphs.signs().shape["wolf"], 6, 6, 10)}" fill="#7dff8a"/></svg>\n'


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
    for name in ("glyphs.svg", "texts.svg", "axioms.svg"):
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
