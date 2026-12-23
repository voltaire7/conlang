#!/usr/bin/env python3
"""Fills the website in docs/ with the words, glyphs and drawings of Latis.

  website.py          write docs/data.json, docs/latis.zip and the drawings again
  website.py serve    do that, and open the site in the browser
"""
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
SOURCES = ["grids.py", "grids.txt", "dictionary.py", "english.py", "english.txt", "idioms.txt", "families.txt", "compute.py", "doubt.py", "doubts.txt", "rewordings.txt", "sounds.py", "translate.py"]  # what the translator needs in the browser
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


def code(latis, row):
    """A row of atoms as letters 0 to f, one for each, with a dot between glyphs."""
    number = grids.atom_numbers(latis)
    return ".".join("".join(f"{n:x}" for n in part) for part in grids.cut(tuple(number[atom] for atom in row)))


def translated(it, text):
    """What the page shows for a text. It calls this too, inside the browser."""
    lines = it.text(text)
    said = " ".join(w for _, words, _ in lines for w in words)
    return {
        "lines": [[english, words, [code(it.latis, row) for row in rows]] for english, words, rows in lines],
        "made": [f"{word} = {how[1]}" for word, how in it.english.derived.items() if how and re.search(rf"\b{word}\b", said)],
        "unknown": list(dict.fromkeys(it.unknown)),
        "lost": list(dict.fromkeys(some for some in it.loose if some)),
        "light": list(dict.fromkeys(it.light)),
        "doubts": [[english, "; ".join(why)] for english, why in it.doubts],
        "sums": [f"{english} {said}" for english, said in it.sums],
        "clash": [[s, w] for s, w in grids.clash(it.latis, [rows for _, _, rows in lines]) or []],
    }


def drawings():
    """Every glyph: its atoms, its lines and its outline, as letters that stand for places in "lines" and "points"."""
    points, out = {}, []
    for lines, row in grids.meanings().items():
        if wrong := grids.broken(lines):
            raise grids.Problem(f"the glyph for {row} {', '.join(wrong)}")
        edge = [points.setdefault(tuple(round(k, 3) for k in point), len(points)) for point in grids.outline(lines)]
        out.append(["".join(f"{n:x}" for n in row), "".join(chr(97 + grids.LINES.index(line)) for line in sorted(lines)), "".join(chr(0x100 + n) for n in edge)])
    return list(points), out


def data():
    it = translate.Translator()
    latis = it.latis
    others = {}
    for other, name in latis.same.items():
        if other != name:
            others.setdefault(name, []).append(other)
    voice = sounds.Sounds(latis)
    in_order = sorted(voice.number, key=voice.number.get)
    words = [[name, others.get(name, []), latis.says[name] if name in latis.core else latis.made[name], code(latis, latis.words[latis.find(name)]), latis.topic.get(name, "core")]
             for name in sorted([*latis.core, *latis.made], key=str.lower) if latis.topic.get(name) != "families"]
    points, glyphs = drawings()
    return {
        "lines": [[*a, *b] for a, b in grids.LINES],
        "atoms": [[*pair, latis.takes[pair[0]]] for pair in latis.atoms],
        "points": points,
        "glyphs": glyphs,
        "single": ["".join(f"{n:x}" for n in grids.meanings()[grids.fill((a,))]) for a in range(16)],
        "sounds": {"start": [voice.start[a] for a in in_order], "end": [voice.end[a] for a in in_order], "weak": sounds.WEAK, "slot": sounds.SLOT},
        "words": words,
        "story": [[english, names, [code(latis, row) for row in rows], says] for english, names, rows, says in grids.story(latis)],
        "samples": [[text, translated(it, text)] for text in SAMPLES],
    }


def icon():
    """The logo: the first glyph of "nothing"."""
    latis = grids.Latis()
    points = grids.outline(grids.write(latis, latis.words["nothing"])[0])
    path = "L".join(f"{5 + 11 * x:.2f} {5 + 11 * y:.2f}" for x, y in points)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" fill="#000"/><path d="M{path}Z" fill="#5dff62"/></svg>\n'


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
