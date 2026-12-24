const $ = (s) => document.querySelector(s);
const el = (tag, told = {}, ...inside) => {
  const node = Object.assign(document.createElement(tag), told);
  node.append(...inside);
  return node;
};
const svg = (tag, told = {}, ...inside) => {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(told)) node.setAttribute(name, value);
  node.append(...inside);
  return node;
};
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.28.3/full/";

/** Which version of the site this is. All its files are asked for with it, so a browser never mixes old and new ones. */
const version = new URL(import.meta.url).search;
const data = await (await fetch(`data.json${version}`)).json();
const names = data.atoms.flatMap(([a, b], i) => [[i, a, b], [15 - i, b, a]]).sort((a, b) => a[0] - b[0]).map(([, a]) => a);
const words = data.words.map(([name, others, made, code, topic, atoms]) => ({ name, others, made, code, topic, atoms }));
const entry = new Map(words.flatMap((w) => [w.name, ...w.others].map((n) => [n, w])));
words.forEach((w) => entry.set(w.name, w));
const byCode = new Map();

// ---- Drawing ----

/** Every shape that the rules allow: the name of its sign, its lines, its outline, its syllables and its paths from the centre. */
const glyphOf = (key) => data.glyphs[key.charCodeAt(0) - 0x4e00];
const keyAt = new Map(data.glyphs.map(([, lines], i) => [lines, String.fromCharCode(0x4e00 + i)]));
const signs = new Map(data.signs.map(([name, kind, says, key]) => [name, { name, kind, says, key }]));
const SAYS = Object.fromEntries(data.steps.map(([step, , , says]) => [step, says]));
words.forEach((w) => { if (!byCode.has(w.code) || signs.has(w.name)) byCode.set(w.code, w); });  // "move" and "movement" share a sign
/** How a sign is shown: "in>" as "in→", and "in" as "←in". */
const written = (name) => ((signs.has(`${name}>`) ? "←" : "") + name.replace(/>$/, "→")).replace(/(?<=\w)-(?=\w)/g, " ");
const capital = (some) => some[0].toUpperCase() + some.slice(1);
const pathsOf = (key) => glyphOf(key)[4].split(" ");
/** What the lines of a glyph say: "before, around; after". */
const caption = (key) => pathsOf(key).map((path) => [...path].map((step) => SAYS[step]).join(", ")).join("; ");
/** One path in more words. */
const FIRST = { O: "around it", I: "inside it", B: "before it", A: "after it", M: "more than it", L: "less than it", C: "what it could be", R: "what it really is" };
const NEXT = { O: "around that", I: "inside that", B: "before that", A: "after that", M: "more than that", L: "less than that", C: "what that could be", R: "what that really is" };
const spelledOut = (path) => [...path].map((step, i) => (i ? NEXT : FIRST)[step]).join(", then ");
/** The outline of a glyph. Its outer lines lie flat against the sides of the square it fills. */
function pathOf(key, x, y, step) {
  const points = [...glyphOf(key)[2]].map((c) => data.points[c.charCodeAt(0) - 0x100]).map(([a, b]) => `${(x + a * step).toFixed(2)} ${(y + b * step).toFixed(2)}`);
  return `M${points.join("L")}Z`;
}
function drawWord(node, code, step) {
  const cells = [...code], w = (cells.length * 3 - 1) * step, h = 2 * step;
  node.setAttribute("viewBox", `${-step / 4} ${-step / 4} ${w + step / 2} ${h + step / 2}`);
  node.replaceChildren(svg("path", { d: cells.map((c, i) => pathOf(c, i * 3 * step, 0, step)).join("") }));
  return [w + step / 2, h + step / 2];
}

/** Sentences on one big grid, from side to side. There is no space between words, and an empty cell ends a sentence. */
function setOut(rows, wide) {
  const cells = [];
  let n = 0;
  rows.forEach((code, s) => {
    const own = wordsIn(code);
    [...code].forEach((glyph, i) => { cells.push({ s, i, own: own[i], row: Math.floor(n / wide), at: n % wide, glyph }); n++; });
    n++;
  });
  return [cells, Math.ceil((n - 1) / wide)];
}

function drawText(box, rows, best, over = () => {}) {
  const width = box.clientWidth - parseFloat(getComputedStyle(box).paddingLeft) - parseFloat(getComputedStyle(box).paddingRight);
  const wide = Math.max(6, Math.floor((width + best) / (3 * best)));
  const step = Math.min(best, width / (3 * wide));
  const [cells, high] = setOut(rows, wide);
  const page = svg("svg", { width, height: Math.max(1, high * 3 * step) });
  for (const { s, i, row, at, glyph, own } of cells) {
    const x = at * 3 * step, y = row * 3 * step;
    const cell = svg("g", { "data-at": `${s} ${i}` }, svg("rect", { x: x - step / 2, y: y - step / 2, width: 3 * step, height: 3 * step }), svg("path", { d: pathOf(glyph, x, y, step) }));
    cell.addEventListener("pointerenter", () => over(s, i, own));
    cell.addEventListener("pointerleave", () => over());
    cell.addEventListener("click", () => open(own));
    page.append(cell);
  }
  box.replaceChildren(page);
  return page;
}
/** For each glyph of a sentence, its sign, and the word it's a part of: "far see tool" is a telescope. */
function wordsIn(code) {
  const keys = [...code], out = [], edge = (k) => k < 0 || k >= keys.length || signs.get(glyphOf(keys[k])[0]).kind in { Grammar: 1, Links: 1 };
  while (out.length < keys.length) {
    const at = out.length, n = [4, 3, 2].find((n) => at + n <= keys.length && edge(at - 1) && edge(at + n) && byCode.has(code.slice(at, at + n))) ?? 1, w = byCode.get(code.slice(at, at + n));
    for (const key of keys.slice(at, at + n)) out.push({ w: n > 1 ? w : undefined, key, said: `${written(glyphOf(key)[0])}${n > 1 ? `, in ${w.name}` : ""}` });
  }
  return out;
}
/** Opens the word that a glyph belongs to, or its sign if it's only grammar. */
const open = ({ w, key }) => { const word = w ?? byCode.get(key); if (word) show(word); else load(key); };
/** A row of signs in words, as buttons. */
const spelled = (code) => [...code].map((key) => {
  const button = el("button", { type: "button", className: "word", textContent: written(glyphOf(key)[0]) });
  button.addEventListener("click", () => open({ key }));
  return button;
});

/** A definition with its words as buttons. */
const linked = (text, press) => text.split(/([A-Za-z][A-Za-z'-]*)/).map((part, i) => {
  if (i % 2 === 0 || !entry.has(part) || names.includes(part)) return part;
  const button = el("button", { type: "button", className: "word", textContent: part });
  button.addEventListener("click", () => press(entry.get(part), button));
  return button;
});

// ---- Sound ----

const slotOf = (sound) => sound.charCodeAt(0) - 0x100;
const syllable = (sound) => data.syllables[slotOf(sound)];

/** The syllables of a text, and the glyph that each one is in. */
const syllablesOf = (code) => [...code].flatMap((key, cell) => [...glyphOf(key)[3]].map((sound, i, all) => ({ sound, cell, first: i === 0, ends: i === all.length - 1 })));
let audio, voice, playing;
/** The recording, cut into its syllables. */
async function wakeVoice() {
  const file = await fetch(`sounds.mp3${version}`);
  if (!file.ok) throw new Error(`sounds.mp3: ${file.status}`);
  const whole = await audio.decodeAudioData(await file.arrayBuffer());
  const all = whole.getChannelData(0), slot = data.slot * whole.sampleRate;
  return Array.from({ length: data.syllables.length }, (_, i) => {
    let from = Math.round(i * slot), to = Math.min(all.length, Math.round((i + 1) * slot)) - 1;
    while (from < to && Math.abs(all[from]) < 0.004) from++;
    while (to > from && Math.abs(all[to]) < 0.004) to--;
    const cut = audio.createBuffer(1, to - from + 1, whole.sampleRate);
    cut.copyToChannel(all.subarray(from, to + 1), 0);
    return cut;
  });
}
function hush() {
  const last = playing;
  playing = undefined;
  if (!last) return;
  clearTimeout(last.timer);
  last.sources.forEach((source) => source.stop());
  last.button.textContent = last.label;
  last.button.removeAttribute("aria-pressed");
  last.at();
}
/** Says sentences, and tells `at` which syllable is heard. Pressing the same button again stops it. */
async function speak(button, rows, at = () => {}) {
  const same = playing?.button === button;
  hush();
  const cells = rows.flatMap((code, s) => syllablesOf(code).map((some, i) => ({ s, i, ...some })));
  cells.forEach((cell, n) => (cell.last = cells[n + 1]?.s !== cell.s));
  if (same || !cells.length) return;
  const mine = (playing = { button, label: button.textContent, sources: new Set(), at });
  button.textContent = "Stop";
  button.setAttribute("aria-pressed", "true");
  try {
    audio ??= new AudioContext();
    audio.resume(); // before anything is awaited, or the browser no longer counts it as a click
    voice ??= wakeVoice();
    voice.catch(() => (voice = undefined));
    const cuts = await voice;
    if (playing !== mine) return;
    const heard = [];
    let n = 0, time = audio.currentTime + 0.1;
    const step = () => {
      if (playing !== mine) return;
      while (n < cells.length && time < audio.currentTime + 1.5) {
        const { sound, first, ends, last } = cells[n], source = audio.createBufferSource(), gain = audio.createGain();
        source.buffer = cuts[slotOf(sound)];
        source.playbackRate.value = first ? 1.1 : last ? 0.94 : 1; // a word starts higher, and a sentence ends lower
        gain.gain.value = first ? 1 : 0.8;
        source.connect(gain).connect(audio.destination);
        source.start(time);
        mine.sources.add(source);
        source.onended = () => mine.sources.delete(source);
        heard.push([time, cells[n++]]);
        time += source.buffer.duration / source.playbackRate.value + (last ? 0.55 : ends ? 0.14 : 0.03);
      }
      let now;
      while (heard.length && heard[0][0] <= audio.currentTime) [, now] = heard.shift();
      if (now) mine.at(now);
      if (n === cells.length && audio.currentTime >= time - 0.3) return hush();
      mine.timer = setTimeout(step, 30);
    };
    step();
  } catch (problem) {
    console.error(problem);
    if (playing !== mine) return;
    hush();
    button.textContent = "The sound didn’t load";
    setTimeout(() => (button.textContent = mine.label), 2500);
  }
}
/** Lights up the glyph that is heard. */
function follow(box, now, s = now?.s) {
  box.querySelectorAll("rect.now").forEach((r) => r.classList.remove("now"));
  if (now) box.querySelector(`[data-at="${s} ${now.cell}"] rect`)?.classList.add("now");
}

// ---- One word, taken apart ----

const isCore = (w) => w.topic === "core";
const atomsOf = (atoms) => [...atoms].map((c) => names[parseInt(c, 16)]).join(" ");

function branch(w) {
  const line = el("p");
  if (isCore(w)) line.append(atomsOf(w.atoms), el("small", { textContent: w.made }));
  else line.append(...linked(w.made, (inner, button) => {
    const id = `open-${inner.name}`, open = [...line.parentNode.children].find((n) => n.dataset.of === id);
    button.classList.toggle("on", !open);
    button.setAttribute("aria-expanded", String(!open));
    if (open) return open.remove();
    const more = branch(inner);
    more.dataset.of = id;
    more.prepend(el("small", { textContent: `${inner.name} is` }));
    line.after(more);
  }));
  return el("div", { className: "tree" }, line);
}

function show(w) {
  const [width, height] = drawWord($("#entry-glyphs"), w.code, w.code.length > 1 ? 24 : 32);
  Object.assign($("#entry-glyphs").style, { width: `${width}px`, aspectRatio: `${width} / ${height}` });
  $("#entry-name").textContent = w.name;
  $("#entry-others").textContent = w.others.length ? `also ${w.others.join(", ")}` : "";
  hush();
  const said = syllablesOf(w.code).map(({ sound }) => el("span", { textContent: syllable(sound) }));
  const listen = el("button", { type: "button", className: "listen", textContent: "Listen" });
  listen.addEventListener("click", () => speak(listen, [w.code], (now) => said.forEach((span, i) => span.classList.toggle("now", i === now?.i))));
  $("#entry-sound").replaceChildren(listen, el("i", {}, ...said.flatMap((span, i) => (i ? ["\u00ad", span] : [span]))));
  const single = w.code.length === 1, other = single && turned(w.code);
  $("#entry-means").replaceChildren(el("p", { className: "gist" }, ...(single ? [`${capital(caption(w.code))}.`] : spelled(w.code).flatMap((some, i) => (i ? [" ", some] : [some])))), ...(other ? [opposite(other)] : []));
  $("#entry-lines").replaceChildren(...(single ? reading(w.code) : []));
  $("#entry-pad").hidden = !single;
  $("#entry-pad").onclick = () => { $("#entry").close(); load(w.code); };
  $("#entry-tree").replaceChildren(...branch(w).childNodes);
  $("#entry-atoms").textContent = isCore(w) ? "" : atomsOf(w.atoms);
  $("#entry-atoms").hidden = isCore(w);
  const inside = single ? words.filter((o) => o.code.length > 1 && o.code.includes(w.code)) : [];
  const listed = (some) => some.slice(0, 24).flatMap((o, i) => [i ? ", " : "", ...linked(o.name, show)]).concat(some.length > 24 ? " …" : "");
  $("#entry-inside").replaceChildren(...(inside.length ? [`Part of ${inside.length} longer ${inside.length === 1 ? "word" : "words"}: `, ...listed(inside)] : []));
  const uses = words.filter((o) => !isCore(o) && o !== w && o.made.split(/[^A-Za-z'-]+/).some((n) => entry.get(n) === w));
  $("#entry-uses").replaceChildren(...(uses.length ? [`In the exact meaning of ${uses.length} ${uses.length === 1 ? "word" : "words"}: `, ...listed(uses)] : []));
  if (!$("#entry").open) $("#entry").showModal();
  $("#entry").scrollTop = 0;
}
$("#entry").addEventListener("click", (e) => e.target === $("#entry") && $("#entry").close());
$("#entry").addEventListener("close", hush);

// ---- The field at the top ----

const field = data.signs.filter(([, kind]) => kind === "Ideas" || kind === "Words").map(([name]) => signs.get(name));
const fieldWords = field.map((_, i) => field[(i * 67 + field.findIndex((w) => w.name === "house")) % field.length]);
let lit;
function drawField() {
  const box = $("#field"), { width, height } = box.getBoundingClientRect();
  const step = width < 500 ? 11 : 15, wide = Math.max(1, Math.floor(width / (3 * step))), rows = Math.ceil(height / (3 * step));
  const dots = [], shown = [];
  for (let n = 0, at = 0; at < wide * rows; n++) {
    const some = fieldWords[n % fieldWords.length], glyphs = [some.key], spots = glyphs.map((_, i) => [(at + i) % wide, Math.floor((at + i) / wide)]);
    const path = svg("path", { d: glyphs.map((c, i) => pathOf(c, spots[i][0] * 3 * step + step, spots[i][1] * 3 * step + step, step)).join("") });
    if (spots[0][1] * 3 * step + step < height - 190) shown.push({ path, w: some });
    dots.push(path);
    at += glyphs.length;
  }
  const points = [];
  for (let y = step; y < height; y += step) for (let x = step; x < width; x += step) points.push(`M${x} ${y}h0`);
  const lattice = svg("path", { d: points.join(""), "stroke-width": 1.4 });
  lattice.style.fill = "none";
  lattice.style.stroke = "#1b3a1f";
  lattice.style.strokeLinecap = "round";
  box.replaceChildren(lattice, ...dots);
  let turn = 0;
  const light = () => {
    shown.forEach((s) => s.path.classList.remove("lit"));
    const { path, w } = shown[turn];
    path.classList.add("lit");
    if (!still) path.animate([{ clipPath: "inset(-10px 100% -10px -10px)" }, { clipPath: "inset(-10px)" }], { duration: 900, easing: "ease-out" });
    $("#lit b").textContent = written(w.name);
    $("#lit span").textContent = `${capital(caption(w.key))}.`;
    $("#lit").onclick = () => open(w);
    turn = (turn + 7) % shown.length;
  };
  clearInterval(lit);
  if (!shown.length) return;
  light();
  if (!still) lit = setInterval(() => document.hidden || $("#lit").matches(":hover, :focus-visible") || light(), 4200);
}

// ---- The translator ----

const known = new Map(data.samples.flatMap(([text, short, exact]) => [[`false ${text}`, short], [`true ${text}`, exact]]));
let now = data.samples[0][1], python, asked = 0, exact = false;

async function wake() {
  $("#state").textContent = "Loading the translator. The first time takes a few seconds.";
  const { loadPyodide } = await import(`${PYODIDE}pyodide.mjs`);
  const run = await loadPyodide({ indexURL: PYODIDE });
  run.unpackArchive(await (await fetch(`latis.zip${version}`)).arrayBuffer(), "zip");
  run.runPython("import json, sys\nsys.path.insert(0, 'tools')\nimport translate, website\nit = translate.Translator()\n");
  return run.runPython("lambda text, exact: json.dumps(website.translated(translate.Translator(), text, exact))");
}

async function translate() {
  const text = $("#source").value.trim(), mine = ++asked, key = `${exact} ${text}`;
  if (!text) return tell({ lines: [], atoms: [], names: [], made: [], unknown: [], lost: [], light: [], doubts: [], sums: [], grammar: [], clash: [] });
  if (known.has(key)) return tell(known.get(key));
  try {
    python ??= wake();
    const run = await python;
    if (mine !== asked) return;
    $("#state").textContent = "Translating";
    await new Promise((go) => setTimeout(go, 20));
    known.set(key, JSON.parse(run(text, key.startsWith("true"))));
    if (mine === asked) tell(known.get(key));
  } catch (problem) {
    console.error(problem);
    const failed = !python || (await python.then(() => false, () => true));
    if (failed) python = undefined;
    $("#state").textContent = failed ? "The translator didn’t load. Check your connection, then change the text to try again." : "The translator can’t handle this text. Try a shorter sentence.";
  }
}

function tell(result) {
  if (playing?.button === $("#listen")) hush();
  now = result;
  const rows = result.lines.flatMap(([, some]) => some), marks = [];
  const over = (s, i, own) => {
    document.querySelectorAll("#write .on").forEach((n) => n.classList.remove("on"));
    $("#spot").textContent = s === undefined ? "" : (own ?? wordsIn(rows[s])[i]).said;
    if (s === undefined) return;
    $(`#page [data-at="${s} ${i}"]`)?.classList.add("on");
    marks[s]?.[i]?.classList.add("on");
  };
  drawText($("#page"), rows, 9, over);
  $("#gloss").replaceChildren(...result.lines.map(([english, some]) => el("li", {}, el("span", { textContent: english }), el("div", {}, ...some.map((code) => {
    const s = marks.length, words = spelled(code);
    marks.push(words);
    words.forEach((word, i) => { word.addEventListener("pointerenter", () => over(s, i)); word.addEventListener("pointerleave", () => over()); });
    return el("code", {}, ...words.flatMap((word, i) => (i ? [" ", word] : [word])));
  })))));
  $("#exactly").hidden = !result.atoms.length;
  $("#atoms").replaceChildren(...result.atoms.map(([english, words]) => el("li", {}, el("span", { textContent: english }), el("code", {}, ...linked(words, show)))));
  const glyphs = rows.join("").length;
  $("#listen").hidden = !glyphs;
  $("#state").textContent = glyphs ? `${glyphs} ${glyphs === 1 ? "glyph" : "glyphs"} in ${rows.length} ${rows.length === 1 ? "sentence" : "sentences"}` : "Nothing to translate yet";
  $("#notes").replaceChildren(
    ...result.grammar.map((error) => el("p", { className: "error" }, el("b", { textContent: "Grammar: " }), error)),
    ...result.clash.map((error) => el("p", { className: "error" }, el("b", { textContent: "Contradiction: " }), error)),
    ...(result.sums ?? []).map((said) => el("p", {}, el("b", { textContent: said }))),
    ...(result.names.length ? ["Names that are no words are numbers: ", el("i", { textContent: result.names.join(", ") }), ". "] : []),
    ...(result.made.length ? ["Made by rule: ", el("i", { textContent: result.made.join(", ") }), ". "] : []),
    ...(result.unknown.length ? ["Words it doesn’t know, left out: ", el("b", { textContent: result.unknown.join(", ") }), ". "] : []),
    ...(result.lost.length ? ["Didn’t fit in: ", el("b", { textContent: result.lost.join(", ") }), ". "] : []),
    ...(result.light.length ? ["Left out, because it says little: ", el("b", { textContent: result.light.join(", ") }), ". "] : []),
    ...((result.doubts ?? []).length ? ["Not sure about:", el("ul", {}, ...result.doubts.map(([english, why]) => el("li", {}, el("b", { textContent: english }), ` ${why}.`)))] : []));
}

let wait;
$("#source").addEventListener("input", () => { clearTimeout(wait); wait = setTimeout(translate, 450); });
let sample = 0;
$("#sample").addEventListener("click", () => { $("#source").value = data.samples[++sample % data.samples.length][0]; translate(); });
$("#exact").addEventListener("click", () => { exact = !exact; $("#exact").setAttribute("aria-pressed", String(exact)); translate(); });
$("#listen").addEventListener("click", () => speak($("#listen"), now.lines.flatMap(([, some]) => some), (here) => {
  follow($("#page"), here);
  $("#spot").textContent = here ? `${written(glyphOf(now.lines.flatMap(([, some]) => some)[here.s][here.cell])[0])}: ${syllable(here.sound)}` : "";
}));
$("#save").addEventListener("click", () => {
  const page = $("#page svg").cloneNode(true), pad = 24, w = +page.getAttribute("width") + 2 * pad, h = +page.getAttribute("height") + 2 * pad;
  page.querySelectorAll("rect").forEach((r) => r.remove());
  for (const [name, value] of Object.entries({ xmlns: "http://www.w3.org/2000/svg", viewBox: `${-pad} ${-pad} ${w} ${h}`, width: w, height: h, fill: "#5dff62", style: "background:#000" })) page.setAttribute(name, value);
  const link = el("a", { href: URL.createObjectURL(new Blob([page.outerHTML], { type: "image/svg+xml" })), download: "latis.svg" });
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
});

// ---- Lines ----

const lineOf = (c) => data.lines[c.charCodeAt(0) - 97];
const turnedOver = new Map(data.lines.map(([a, b, c, d], i) => [String.fromCharCode(97 + i), String.fromCharCode(97 + data.lines.findIndex((l) => l.join() === [2 - c, 2 - d, 2 - a, 2 - b].join()))]));
/** The shape after half a turn. */
const halfTurn = (key) => keyAt.get([...glyphOf(key)[1]].map((c) => turnedOver.get(c)).sort().join(""));
/** The sign that is this one turned by half, if there is one. */
const turned = (key) => signs.get(glyphOf(halfTurn(key))[0]);
const opposite = (sign) => {
  const button = el("button", { type: "button", className: "word", textContent: written(sign.name) });
  button.addEventListener("click", () => open(sign));
  return el("p", {}, "Turned by half, it’s ", button, ". Nothing is both.");
};
/** The same for a shape whose opposite has no word either. */
const unnamed = (key) => {
  if (halfTurn(key) === key) return el("p", { textContent: "Turned by half, it’s the same, so it has no opposite." });
  const button = el("button", { type: "button", className: "word", textContent: "Turned by half" });
  button.addEventListener("click", () => load(halfTurn(key)));
  return el("p", {}, button, ", it’s the opposite. Nothing is both, whether it’s a word or not.");
};

/** Which rules a row of lines breaks, and what that means. */
function wrongWith(lines) {
  const some = [...lines].map(lineOf), points = new Map(), out = [];
  for (const [a, b, c, d] of some) for (const [p, x, y] of [[`${a}${b}`, c - a, d - b], [`${c}${d}`, a - c, b - d]]) points.set(p, [...(points.get(p) ?? []), Math.atan2(y, x)]);
  const has = (i, n) => [...points.keys()].some((p) => p[i] === String(n));
  if (!points.has("11")) out.push("it doesn’t go through the centre");
  if (!has(0, 0) || !has(0, 2) || !has(1, 0) || !has(1, 2)) out.push("it doesn’t reach all four sides");
  const group = new Map([...points.keys()].map((p) => [p, p])), root = (p) => (group.get(p) === p ? p : root(group.get(p)));
  let loop = false;
  for (const [a, b, c, d] of some) { const [p, q] = [root(`${a}${b}`), root(`${c}${d}`)]; if (p === q) loop = true; group.set(p, q); }
  if (new Set([...points.keys()].map(root)).size > 1) out.push("it isn’t joined up");
  if (loop) out.push("it has a closed loop");
  if ([...points.values()].some((ways) => ways.length > 3)) out.push("more than three lines meet at one point");
  let sharp = 0;
  for (const ways of points.values()) ways.forEach((a, i) => ways.slice(i + 1).forEach((b) => { if (Math.cos(a - b) > 0.1) sharp++; }));
  if (sharp > 2) out.push("it has more than two sharp corners");
  if (some.length < 3) out.push("it needs at least three lines");
  if (some.length > 8) out.push("it has more than eight lines");
  return out;
}

/** Every path from the centre: where it goes, and what that says. */
function reading(key) {
  const drawn = (lines) => lines.map(([a, b, c, d]) => `M${a} ${b}L${c} ${d}`).join("");
  return pathsOf(key).map((path) => {
    let at = [1, 1];
    const way = [...path].map((step) => { const [, x, y] = data.steps.find(([s]) => s === step), from = at; at = [at[0] + x, at[1] + y]; return [...from, ...at]; });
    const mark = svg("svg", { viewBox: "-0.3 -0.3 2.6 2.6", "aria-hidden": "true" }, svg("path", { d: drawn([...glyphOf(key)[1]].map(lineOf)) }), svg("path", { d: drawn(way), class: "this" }), svg("circle", { cx: 1, cy: 1, r: 0.3 }));
    return el("li", {}, mark, el("b", { textContent: [...path].map((step) => SAYS[step]).join(", ") }), el("span", { textContent: capital(spelledOut(path)) + "." }));
  });
}

// ---- The pad ----

let drawnLines = new Set(glyphOf(signs.get("house").key)[1]);
const load = (key) => { drawnLines = new Set(glyphOf(key)[1]); drawPad(); $("#script").scrollIntoView({ behavior: still ? "auto" : "smooth" }); };
const crossing = ([a, b, c, d]) => (a !== c && b !== d ? data.lines.findIndex((l) => l.join() === [a, d, c, b].join()) : -1);
function toggle(i, only) {
  const c = String.fromCharCode(97 + i), other = crossing(data.lines[i]);
  if (drawnLines.has(c)) { if (only) return; drawnLines.delete(c); } else {
    drawnLines.add(c);
    if (other >= 0) drawnLines.delete(String.fromCharCode(97 + other)); // lines never cross
  }
  drawPad();
}
function drawPad() {
  const node = $("#pad"), lines = [...drawnLines].sort().join(""), key = keyAt.get(lines);
  node.replaceChildren(
    ...data.lines.map(([a, b, c, d]) => svg("path", { class: "maybe", d: `M${a} ${b}L${c} ${d}` })),
    ...[0, 1, 2].flatMap((x) => [0, 1, 2].map((y) => svg("circle", { cx: x, cy: y, r: 0.05 }))),
    ...data.steps.map(([, x, y, says]) => { const label = svg("text", { x: 1 + x * (y ? 1 : 1.25), y: 1 + y * 1.3 + 0.05, "text-anchor": x && !y ? (x < 0 ? "end" : "start") : "middle" }); label.textContent = says; return label; }),
    svg("circle", { class: "it", cx: 1, cy: 1, r: 0.2 }),
    key ? svg("path", { class: "whole", d: pathOf(key, 0, 0, 1) }) : svg("path", { class: "loose", d: [...lines].map(lineOf).map(([a, b, c, d]) => `M${a} ${b}L${c} ${d}`).join("") }));
  const sign = key && signs.get(glyphOf(key)[0]), w = key && byCode.get(key), other = key && turned(key), box = $("#means");
  if (!key) {
    const why = lines ? wrongWith(lines) : ["draw from the centre"];
    box.replaceChildren(el("h3", { textContent: "Not a glyph yet" }), el("p", { textContent: `${capital(why.join(", and "))}.` }));
  } else if (sign) {
    box.replaceChildren(el("h3", { textContent: written(sign.name) }), el("p", { className: "gist", textContent: `${capital(sign.says || caption(key))}.` }), ...(other ? [opposite(other)] : []),
      ...(w ? [el("p", { className: "exact" }, "Exactly: ", ...linked(w.made, show))] : []));
  } else {
    const all = data.lines.map((_, i) => String.fromCharCode(97 + i)), near = new Map();
    for (const c of all) {
      const once = lines.includes(c) ? lines.replace(c, "") : lines + c;
      for (const some of [once, ...(lines.includes(c) ? all.filter((d) => !lines.includes(d)).map((d) => once + d) : [])]) {
        const k = keyAt.get([...some].sort().join("")), name = k && glyphOf(k)[0];
        if (name && !["Grammar", "Links"].includes(signs.get(name).kind)) near.set(name, k);
      }
    }
    box.replaceChildren(el("h3", { className: "alien", textContent: "No word for this" }), el("p", { className: "gist", textContent: `${capital(caption(key))}.` }), other ? opposite(other) : unnamed(key),
      ...(near.size ? [el("p", {}, "One line away: ", ...[...near].slice(0, 8).flatMap(([name, k], i) => { const button = el("button", { type: "button", className: "word", textContent: written(name) }); button.addEventListener("click", () => load(k)); return [i ? " · " : "", button]; }))] : []));
  }
  $("#lines").replaceChildren(...(key ? reading(key) : []));
  if (playing?.button === $("#say")) hush();
  $("#say").hidden = !key;
  if (key) $("#say").textContent = `Say “${[...glyphOf(key)[3]].map(syllable).join("")}”`;
  node.setAttribute("aria-label", key ? (sign ? written(sign.name) : "A shape without a word") : "An unfinished shape");
  document.querySelectorAll("#signs button").forEach((n) => n.setAttribute("aria-pressed", String(n.dataset.key === key)));
}
let from;
const spotOf = (e) => { const box = $("#pad").getBoundingClientRect(); return [((e.clientX - box.left) / box.width) * 3.6 - 0.8, ((e.clientY - box.top) / box.height) * 3.1 - 0.55]; };
$("#pad").addEventListener("pointerdown", (e) => {
  const [x, y] = spotOf(e), at = [x, y].map((v) => Math.min(2, Math.max(0, Math.round(v))));
  from = { at: Math.hypot(x - at[0], y - at[1]) < 0.4 ? at : undefined, moved: false };
  $("#pad").setPointerCapture(e.pointerId);
});
$("#pad").addEventListener("pointermove", (e) => {
  if (!from) return;
  const [x, y] = spotOf(e), at = [Math.round(x), Math.round(y)];
  if (at.some((v) => v < 0 || v > 2) || Math.hypot(x - at[0], y - at[1]) > 0.33) return;
  if (from.at && at.join() !== from.at.join()) {
    const i = data.lines.findIndex((l) => l.join() === [...from.at, ...at].join() || l.join() === [...at, ...from.at].join());
    if (i >= 0) toggle(i, true);
    from.moved = true;
  }
  from.at = at;
});
$("#pad").addEventListener("pointerup", (e) => {
  if (from && !from.moved) { // a tap: the line that is closest
    const [x, y] = spotOf(e);
    const far = data.lines.map(([a, b, c, d]) => { const t = Math.min(1, Math.max(0, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2))); return Math.hypot(x - a - t * (c - a), y - b - t * (d - b)) + (Math.abs(t - 0.5) > 0.4 ? 0.3 : 0); });
    const i = far.indexOf(Math.min(...far));
    if (far[i] < 0.22) toggle(i);
  }
  from = undefined;
});
$("#pad").addEventListener("pointercancel", () => (from = undefined));
const change = (how) => { drawnLines = new Set([...drawnLines].map((c) => how.get(c))); drawPad(); };
$("#over").addEventListener("click", () => change(turnedOver));
$("#any").addEventListener("click", () => { drawnLines = new Set(data.glyphs[Math.floor(Math.random() * data.glyphs.length)][1]); drawPad(); });
$("#clear").addEventListener("click", () => { drawnLines = new Set(); drawPad(); });
$("#say").addEventListener("click", () => speak($("#say"), [keyAt.get([...drawnLines].sort().join(""))]));
const KINDS = { Grammar: "signs of grammar", Links: "links", Numbers: "numbers", Ideas: "basic words", Words: "everyday words" };
for (const [kind, title] of Object.entries(KINDS)) {
  const some = [...signs.values()].filter((sign) => sign.kind === kind), family = el("div", { className: "family" });
  $("#signs").append(el("details", {}, el("summary", { textContent: `${some.length} ${title}` }), family));
  family.append(...some.map(({ name, says, key }) => {
    const small = svg("svg", { "aria-hidden": "true" }), button = el("button", { type: "button" }, small, el("span", {}, el("b", { textContent: written(name) }), says || caption(key)));
    drawWord(small, key, 10);
    button.dataset.key = key;
    button.addEventListener("click", () => load(key));
    return button;
  }));
}

// ---- The dictionary ----

const TOPICS = { core: "Core words", "01-base": "Basics", "02-nature": "Nature", "03-life": "Life", "04-doing": "Doing", "05-mind": "Mind", "06-people": "People", "07-things": "Things", "08-time-number": "Time and number", "09-elements": "Elements", "10-abstract": "Abstract", "11-science": "Science", "12-more": "More words", "13-everyday": "Everyday", "14-senses": "Senses", "15-verbs": "Verbs", "16-more-everyday": "More everyday" };
$("#topic").append(el("option", { value: "", textContent: "All topics" }), ...Object.entries(TOPICS).map(([value, textContent]) => el("option", { value, textContent })));
let found = [], shown = 0;
function more() {
  const some = found.slice(shown, shown + 48);
  shown += some.length;
  $("#grid").append(...some.map((w) => {
    const glyphs = svg("svg", { "aria-hidden": "true", preserveAspectRatio: "xMinYMid meet" });
    drawWord(glyphs, w.code, 10);
    const card = el("button", { type: "button", className: "card" }, glyphs, el("b", { textContent: w.name }), el("span", { className: "says", textContent: w.code.length > 1 ? [...w.code].map((key) => written(glyphOf(key)[0])).join(" ") : caption(w.code) }));
    card.addEventListener("click", () => show(w));
    return card;
  }));
  $("#more").hidden = shown >= found.length;
}
function search() {
  const q = $("#search").value.trim().toLowerCase(), topic = $("#topic").value;
  const rank = (w) => (w.name.toLowerCase() === q ? 0 : w.others.some((o) => o.toLowerCase() === q) ? 1 : w.name.toLowerCase().startsWith(q) ? 2 : w.name.toLowerCase().includes(q) || w.others.some((o) => o.includes(q)) ? 3 : w.made.toLowerCase().includes(q) ? 4 : 9);
  found = words.filter((w) => !topic || w.topic === topic).map((w) => [q ? rank(w) : w.code.length === 1 ? 0 : 1, w]).filter(([r]) => r < 9).sort((a, b) => a[0] - b[0]).map(([, w]) => w);
  shown = 0;
  $("#grid").replaceChildren();
  $("#found").textContent = found.length ? `${found.length.toLocaleString("en")} ${found.length === 1 ? "word" : "words"}` : `No word has “${q}” in it. Try a simpler one, or let the translator build it.`;
  more();
}
$("#search").addEventListener("input", search);
$("#topic").addEventListener("change", search);
$("#more").addEventListener("click", more);
$("#random").addEventListener("click", () => show(words[Math.floor(Math.random() * words.length)]));

// ---- The story and the examples ----

const [story, , details, kinds, doers, times] = data.texts.map(([, lines]) => lines);
$("#tell").addEventListener("click", () => {
  let told;
  speak($("#tell"), story.map(([, [code]]) => code), (here) => {
    if (here?.s !== told && $("#tale").children[told]) follow($("#tale").children[told]);
    const article = $("#tale").children[here?.s];
    if (here && here.s !== told) {
      const { top, bottom } = article.getBoundingClientRect();
      if (told !== undefined && (bottom > innerHeight || top < 0)) article.scrollIntoView({ block: "center", behavior: still ? "auto" : "smooth" });
      told = here.s;
    }
    if (article) follow(article, here, 0);
  });
});
/** Sentences with their glyphs on the left, and their signs and English on the right. */
function drawTale(box, lines) {
  box.replaceChildren(...lines.map(([english, [code]]) => el("article", {}, el("div"), el("div", {}, el("h3", { textContent: english }), el("p", {}, ...spelled(code).flatMap((some, i) => (i ? [" ", some] : [some])))))));
  lines.forEach(([, rows], n) => {
    const article = box.children[n], names = article.querySelectorAll("p button");
    const over = (s, i) => {
      article.querySelectorAll(".on").forEach((some) => some.classList.remove("on"));
      if (s !== undefined) { article.querySelector(`[data-at="0 ${i}"]`).classList.add("on"); names[i].classList.add("on"); }
    };
    names.forEach((name, i) => { name.addEventListener("pointerenter", () => over(0, i)); name.addEventListener("pointerleave", () => over()); });
    drawText(article.firstChild, rows, 12, over);
  });
}

// ---- Start ----

drawWord($("#logo"), signs.get("house").key, 10);
$("#count").textContent = words.length.toLocaleString("en");
$("#many").textContent = signs.size;
for (const name of ["hot", "cold"]) $(`#${name}`).append(el("i", { textContent: [...glyphOf(signs.get(name).key)[3]].map(syllable).join("") }));
$("#source").value = data.samples[0][0];
const drawAll = () => { drawField(); tell(now); drawTale($("#details"), details); drawTale($("#times"), times); drawTale($("#kinds"), kinds); drawTale($("#doers"), doers); if (playing?.button === $("#tell")) hush(); drawTale($("#tale"), story); };
drawPad();
search();
drawAll();
let width = innerWidth, resized;
addEventListener("resize", () => { if (innerWidth === width) return; width = innerWidth; clearTimeout(resized); resized = setTimeout(drawAll, 150); });
