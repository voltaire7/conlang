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
const words = data.words.map(([name, others, made, code, ideas, topic, atoms]) => ({ name, others, made, code, ideas: ideas.split(" "), topic, atoms }));
const entry = new Map(words.flatMap((w) => [w.name, ...w.others].map((n) => [n, w])));
words.forEach((w) => entry.set(w.name, w));

// ---- Drawing ----

/** Every shape that the rules allow: its name, whether that is upside down, its lines, its outline and its syllables. */
const glyphOf = (key) => data.glyphs[key.charCodeAt(0) - 0x4e00];
const keyAt = new Map(data.glyphs.map(([, , lines], i) => [[...lines].sort().join(""), String.fromCharCode(0x4e00 + i)]));
const grammar = new Map(data.grammar.map(([name, says]) => [name, says]));
const ideas = new Map(data.ideas.map(([name, says, key]) => [name, { name, says, key }]));
/** What a glyph is called. */
const called = (key) => { const [name, turned] = key ? glyphOf(key) : [""]; return name && `${name}${turned ? ", upside down" : ""}`; };
/** The outline of a glyph. Its outer lines lie flat against the sides of the square it fills. */
function pathOf(key, x, y, step) {
  const points = [...glyphOf(key)[3]].map((c) => data.points[c.charCodeAt(0) - 0x100]).map(([a, b]) => `${(x + a * step).toFixed(2)} ${(y + b * step).toFixed(2)}`);
  return `M${points.join("L")}Z`;
}
function drawWord(node, code, step) {
  const cells = [...code], w = (cells.length * 3 - 1) * step, h = 2 * step;
  node.setAttribute("viewBox", `${-step / 4} ${-step / 4} ${w + step / 2} ${h + step / 2}`);
  node.replaceChildren(svg("path", { d: cells.map((c, i) => pathOf(c, i * 3 * step, 0, step)).join("") }));
  return [w + step / 2, h + step / 2];
}

/** Sentences on one big grid, from side to side. Words have no space between them, and an empty cell ends a sentence. */
function setOut(sentences, wide) {
  const cells = [];
  let n = 0;
  sentences.forEach((codes, s) => {
    const own = codes.map(wordsIn);
    codes.forEach((code, w) => [...code].forEach((glyph, i) => {
      cells.push({ s, w, i, own: own[w][i], row: Math.floor(n / wide), at: n % wide, glyph });
      n++;
    }));
    n++;
  });
  return [cells, Math.ceil((n - 1) / wide)];
}

function drawText(box, sentences, best, over = () => {}, press = () => {}) {
  const width = box.clientWidth - parseFloat(getComputedStyle(box).paddingLeft) - parseFloat(getComputedStyle(box).paddingRight);
  const wide = Math.max(6, Math.floor((width + best) / (3 * best)));
  const step = Math.min(best, width / (3 * wide));
  const [cells, rows] = setOut(sentences, wide);
  const page = svg("svg", { width, height: Math.max(1, rows * 3 * step) }), groups = new Map();
  for (const { s, w, i, row, at, glyph, own } of cells) {
    const key = `${s} ${w}`, x = at * 3 * step, y = row * 3 * step;
    if (!groups.has(key)) {
      const group = svg("g", { "data-at": key });
      group.addEventListener("pointerleave", () => over());
      groups.set(key, group);
      page.append(group);
    }
    const cell = svg("g", {}, svg("rect", { "data-cell": i, x: x - step / 2, y: y - step / 2, width: 3 * step, height: 3 * step }), svg("path", { d: pathOf(glyph, x, y, step) }));
    cell.addEventListener("pointerenter", () => over(s, w, own.said));
    cell.addEventListener("click", () => press(own.w));
    groups.get(key).append(cell);
  }
  box.replaceChildren(page);
  return page;
}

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
const syllablesOf = (code) => [...code].flatMap((key, cell) => [...glyphOf(key)[4]].map((sound, i, all) => ({ sound, cell, first: i === 0, ends: i === all.length - 1 })));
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
/** Says sentences of words, and tells `at` which syllable is heard. Pressing the same button again stops it. */
async function speak(button, sentences, at = () => {}) {
  const same = playing?.button === button;
  hush();
  const cells = sentences.flatMap((codes, s) => codes.flatMap((code, w) => syllablesOf(code).map((some, i) => ({ s, w, i, ...some }))));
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
  if (now) box.querySelector(`[data-at="${s} ${now.w}"]`)?.querySelector(`[data-cell="${now.cell}"]`)?.classList.add("now");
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
  listen.addEventListener("click", () => speak(listen, [[w.code]], (now) => said.forEach((span, i) => span.classList.toggle("now", i === now?.i))));
  $("#entry-sound").replaceChildren(listen, el("i", {}, ...said.flatMap((span, i) => (i ? ["\u00ad", span] : [span]))));
  const single = w.code.length === 1;
  $("#entry-means").replaceChildren(...explained(w));
  $("#entry-lines").replaceChildren(...(single ? reading(w.code, w.ideas) : []));
  $("#entry-pad").hidden = !single;
  $("#entry-pad").onclick = () => { $("#entry").close(); load(w.code); };
  $("#entry-tree").replaceChildren(...branch(w).childNodes);
  $("#entry-atoms").textContent = isCore(w) ? "" : atomsOf(w.atoms);
  $("#entry-atoms").hidden = isCore(w);
  const uses = words.filter((o) => !isCore(o) && o !== w && o.made.split(/[^A-Za-z'-]+/).some((n) => entry.get(n) === w));
  const some = uses.slice(0, 24);
  $("#entry-uses").replaceChildren(...(uses.length ? [`Used in ${uses.length} ${uses.length === 1 ? "word" : "words"}: `, ...some.flatMap((o, i) => [i ? ", " : "", ...linked(o.name, show)]), uses.length > 24 ? " …" : ""] : ["No other word uses it."]));
  if (!$("#entry").open) $("#entry").showModal();
  $("#entry").scrollTop = 0;
}
$("#entry").addEventListener("click", (e) => e.target === $("#entry") && $("#entry").close());
$("#entry").addEventListener("close", hush);
const firstWord = (caption) => (caption.match(/[A-Za-z][A-Za-z'-]*/g) ?? []).map((n) => entry.get(n)).find((w) => w && !names.includes(w.name));

// ---- The field at the top ----

const core = [...ideas.keys()].map((name) => entry.get(name)).filter((w) => w?.code.length === 1);
const fieldWords = core.map((_, i) => core[(i * 23 + core.findIndex((w) => w.name === "house")) % core.length]);
let lit;
function drawField() {
  const box = $("#field"), { width, height } = box.getBoundingClientRect();
  const step = width < 500 ? 11 : 15, wide = Math.max(1, Math.floor(width / (3 * step))), rows = Math.ceil(height / (3 * step));
  const dots = [], shown = [];
  for (let n = 0, at = 0; at < wide * rows; n++) {
    const some = fieldWords[n % fieldWords.length], glyphs = [...some.code], spots = glyphs.map((_, i) => [(at + i) % wide, Math.floor((at + i) / wide)]);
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
    $("#lit b").textContent = w.name;
    $("#lit span").textContent = `${capital(ideas.get(w.name).says)}.`;
    $("#lit").onclick = () => show(w);
    turn = (turn + 7) % shown.length;
  };
  clearInterval(lit);
  if (!shown.length) return;
  light();
  if (!still) lit = setInterval(() => document.hidden || $("#lit").matches(":hover, :focus-visible") || light(), 4200);
}

// ---- The translator ----

const known = new Map(data.samples);
let now = data.samples[0][1], python, asked = 0;

async function wake() {
  $("#state").textContent = "Loading the translator. The first time takes a few seconds.";
  const { loadPyodide } = await import(`${PYODIDE}pyodide.mjs`);
  const run = await loadPyodide({ indexURL: PYODIDE });
  run.unpackArchive(await (await fetch(`latis.zip${version}`)).arrayBuffer(), "zip");
  run.runPython("import json, sys\nsys.path.insert(0, '.')\nimport translate, website\nit = translate.Translator()\n");
  return run.runPython("lambda text: json.dumps(website.translated(translate.Translator(), text))");
}

async function translate() {
  const text = $("#source").value.trim(), mine = ++asked;
  if (!text) return tell({ errors: [], lines: [], made: [], unknown: [], lost: [], light: [], doubts: [], sums: [], clash: [] });
  if (known.has(text)) return tell(known.get(text));
  try {
    python ??= wake();
    const run = await python;
    if (mine !== asked) return;
    $("#state").textContent = "Translating";
    await new Promise((go) => setTimeout(go, 20));
    known.set(text, JSON.parse(run(text)));
    if (mine === asked) tell(known.get(text));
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
  const said = result.lines.map(([, w]) => w), marks = [];
  const over = (s, w, name) => {
    document.querySelectorAll("#write .on").forEach((n) => n.classList.remove("on"));
    $("#spot").textContent = s === undefined ? "" : name || said[s][w];
    if (s === undefined) return;
    $(`#page [data-at="${s} ${w}"]`)?.classList.add("on");
    marks[s]?.[w]?.classList.add("on");
  };
  drawText($("#page"), result.lines.map(([, , codes]) => codes), 9, over, open);
  result.clash.forEach(([s, w]) => $(`#page [data-at="${s} ${w}"]`)?.classList.add("wrong"));
  let row;
  $("#gloss").replaceChildren(...result.lines.flatMap(([english, captions], s) => {
    marks[s] = captions.map((caption, w) => {
      const span = el("a", {}, ...linked(caption, show));
      span.addEventListener("pointerenter", () => over(s, w));
      span.addEventListener("pointerleave", () => over());
      return span;
    });
    const code = el("code", {}, ...marks[s].flatMap((m, i) => (i ? ["  ", m] : [m])));
    return [el("li", {}, el("span", { textContent: english }), code)];
  }));
  const glyphs = result.lines.flatMap(([, , codes]) => codes).join("").length;
  $("#listen").hidden = !glyphs;
  $("#state").textContent = glyphs ? `${glyphs} glyphs in ${result.lines.length} ${result.lines.length === 1 ? "sentence" : "sentences"}` : (result.errors ?? []).length ? "Nothing could be translated" : "Nothing to translate yet";
  $("#notes").replaceChildren(
    ...(result.errors ?? []).map((error) => el("p", { className: "error" }, el("b", { textContent: "Error: " }), error)),
    ...(result.sums ?? []).map((said) => el("p", {}, el("b", { textContent: said }))),
    ...(result.made.length ? ["Made by rule: ", el("i", { textContent: result.made.join(", ") }), ". "] : []),
    ...(result.unknown.length ? ["Words it doesn’t know, left out: ", el("b", { textContent: result.unknown.join(", ") }), ". "] : []),
    ...(result.lost.length ? ["Didn’t fit in: ", el("b", { textContent: result.lost.join(", ") }), ". "] : []),
    ...(result.light.length ? ["Left out, because it says little: ", el("b", { textContent: result.light.join(", ") }), ". "] : []),
    ...((result.doubts ?? []).length ? ["Not sure about:", el("ul", {}, ...result.doubts.map(([english, why]) => el("li", {}, el("b", { textContent: english }), ` ${why}.`)))] : []),
    ...(result.clash.length ? [el("b", { textContent: "This text contradicts itself, at the orange words." })] : []));
}

let wait;
$("#source").addEventListener("input", () => { clearTimeout(wait); wait = setTimeout(translate, 450); });
let sample = 0;
$("#sample").addEventListener("click", () => { $("#source").value = data.samples[++sample % data.samples.length][0]; translate(); });
$("#listen").addEventListener("click", () => speak($("#listen"), now.lines.map(([, , codes]) => codes), (here) => {
  follow($("#page"), here);
  $("#spot").textContent = here ? `${wordsIn(now.lines[here.s][2][here.w])[here.cell].said}: ${syllable(here.sound)}` : "";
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
const turnedOver = new Map(data.lines.map(([a, b, c, d], i) => [String.fromCharCode(97 + i), String.fromCharCode(97 + data.lines.findIndex((l) => l.join() === [a, 2 - b, c, 2 - d].join() || l.join() === [c, 2 - d, a, 2 - b].join()))]));
const inMirror = new Map(data.lines.map(([a, b, c, d], i) => [String.fromCharCode(97 + i), String.fromCharCode(97 + data.lines.findIndex((l) => l.join() === [2 - a, b, 2 - c, d].join() || l.join() === [2 - c, d, 2 - a, b].join()))]));
/** What a shape stands for: a word, grammar, or nothing with a name. */
const nameOf = (lines) => { const key = keyAt.get([...lines].sort().join("")); return key && (called(key) || "an event without a word"); };

/** Which rules a row of lines breaks, and what that means. */
function wrongWith(lines) {
  const some = [...lines].map(lineOf), points = new Map(), out = [];
  for (const [a, b, c, d] of some) for (const [p, x, y] of [[`${a}${b}`, c - a, d - b], [`${c}${d}`, a - c, b - d]]) points.set(p, [...(points.get(p) ?? []), Math.atan2(y, x)]);
  const has = (i, n) => [...points.keys()].some((p) => p[i] === String(n));
  if (!has(0, 0)) out.push("nothing of it is before");
  if (!has(0, 2)) out.push("nothing of it is after");
  if (!has(1, 0)) out.push("it doesn’t reach the outside");
  if (!has(1, 2)) out.push("it doesn’t reach the inside");
  const group = new Map([...points.keys()].map((p) => [p, p])), root = (p) => (group.get(p) === p ? p : root(group.get(p)));
  let loop = false;
  for (const [a, b, c, d] of some) { const [p, q] = [root(`${a}${b}`), root(`${c}${d}`)]; if (p === q) loop = true; group.set(p, q); }
  if (new Set([...points.keys()].map(root)).size > 1) out.push("it falls apart into events that have nothing to do with each other");
  if (loop) out.push("it goes around in a circle");
  if ([...points.values()].some((ways) => ways.length > 3)) out.push("more than three events meet at one point");
  let sharp = 0;
  for (const ways of points.values()) ways.forEach((a, i) => ways.slice(i + 1).forEach((b) => { if (Math.cos(a - b) > 0.1) sharp++; }));
  if (sharp > 2) out.push("it turns back too often");
  if (some.length < 3) out.push("two events aren’t enough");
  if (some.length > 8) out.push("it’s more than eight events");
  return out;
}

/** Every line of a glyph: what it says, which idea it's from, and what is left without it. */
function reading(key, from = []) {
  const [, turned, lines] = glyphOf(key);
  return [...lines].map((c) => {
    const own = turned ? turnedOver.get(c) : c, owners = from.filter((name) => ideas.has(name) && glyphOf(ideas.get(name).key)[2].includes(own));
    const rest = [...lines].filter((l) => l !== c).join(""), left = nameOf(rest);
    const mark = svg("svg", { viewBox: "-0.3 -0.3 2.6 2.6", "aria-hidden": "true" }, ...[...lines].map((l) => { const [a, b, d, e] = lineOf(l); return svg("path", { d: `M${a} ${b}L${d} ${e}`, class: l === c ? "this" : "" }); }));
    return el("li", {}, mark, el("b", { textContent: data.events[c.charCodeAt(0) - 97] }), el("span", { textContent: `${owners.length && from.length > 1 ? `From ${owners.join(" and ")}. ` : ""}Without it: ${left ?? wrongWith(rest)[0]}.` }));
  });
}
const capital = (some) => some[0].toUpperCase() + some.slice(1);
/** What happens in any shape, in plain words and in the order of time. */
function tale(key) {
  const places = ["the outside", "the edge", "the inside"], steps = [[], [], [], [], []];
  for (const [a, b, c, d] of [...glyphOf(key)[2]].map(lineOf)) {
    const [p, q] = [places[b], places[d]];
    steps[a + c].push(a === c ? `${places[Math.min(b, d)]} touches ${places[Math.max(b, d)]}` : b === d ? (b === 1 ? "the edge holds" : `${p} stays as it is`) : b + d === 1 ? (b ? "something leaves the edge for the outside" : "something comes from the outside to the edge") : b === 1 ? "something goes in from the edge" : "something comes from the inside to the edge");
  }
  return steps.map((some, i) => some.length && `${["At the start", "Then", "Now", "After that", "In the end"][i]}, ${some.join(", and ")}.`).filter(Boolean).join(" ");
}
/** What a word comes to: its own explanation if it's an idea, or those of its ideas. */
function explained(w) {
  if (ideas.has(w.name)) return [el("p", { className: "gist", textContent: `${capital(ideas.get(w.name).says)}.` })];
  return [el("ul", { className: "madeof" }, ...[...new Set(w.ideas)].filter((name) => ideas.has(name)).map((name) => {
    const small = svg("svg", { "aria-hidden": "true" });
    drawWord(small, ideas.get(name).key, 10);
    return el("li", {}, small, el("p", {}, el("b", { textContent: name }), ` ${ideas.get(name).says}`));
  }))];
}
const turnKey = (key) => keyAt.get([...glyphOf(key)[2]].map((c) => turnedOver.get(c)).sort().join(""));
/** The words that are written as a row of ideas. */
const rows = new Map(words.filter((w) => w.code.length > 1).flatMap((w) => [[w.code, [w, ""]], [[...w.code].map(turnKey).join(""), [w, ", upside down"]]]));
/** For each glyph of a text, the word that it belongs to and what it's called. */
function wordsIn(code) {
  const keys = [...code], out = [];
  while (out.length < keys.length) {
    const at = out.length, name = glyphOf(keys[at])[0], n = name.startsWith("joined-") ? +name.slice(-1) + 1 : 1, row = rows.get(keys.slice(at, at + n).join(""));
    for (let i = 0; i < n; i++) out.push(row ? { w: row[0], said: row[0].name + row[1] } : { w: grammar.has(name) ? undefined : entry.get(name), said: called(keys[at]) });
  }
  return out;
}
/** Opens the word that a glyph belongs to. */
const open = (w) => w && show(w);

// ---- The pad ----

let drawnLines = new Set(glyphOf(entry.get("house").code)[2]);
const load = (key) => { drawnLines = new Set(glyphOf(key)[2]); drawPad(); $("#script").scrollIntoView({ behavior: still ? "auto" : "smooth" }); };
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
    key ? svg("path", { class: "whole", d: pathOf(key, 0, 0, 1) }) : svg("path", { class: "loose", d: [...lines].map(lineOf).map(([a, b, c, d]) => `M${a} ${b}L${c} ${d}`).join("") }));
  const name = key && called(key), [plain, turned] = key ? glyphOf(key) : [], w = entry.get(plain), box = $("#means");
  if (!key) {
    const why = wrongWith(lines);
    box.replaceChildren(el("h3", { textContent: "Not a glyph yet" }), el("p", { textContent: `${why.map((some, i) => (i ? some : some[0].toUpperCase() + some.slice(1))).join(", and ")}.` }));
  } else if (grammar.has(plain)) {
    box.replaceChildren(el("h3", { textContent: plain }), el("p", { className: "gist", textContent: `${capital(grammar.get(plain))}${/[?.]$/.test(grammar.get(plain)) ? "" : "."}` }), el("p", { textContent: `It’s the same upside down, so it isn’t about any thing.` }));
  } else if (w) {
    box.replaceChildren(el("h3", { textContent: name }), ...(turned ? [el("p", { textContent: `Upside down, inside and outside trade places. So this is ${plain}, said about the other one:` })] : []), ...explained(w),
      ...(ideas.has(plain) ? [] : [el("p", { textContent: tale(key) })]), el("p", { className: "exact" }, "Exactly: ", ...linked(w.made, show)));
  } else {
    const all = data.lines.map((_, i) => String.fromCharCode(97 + i));
    const near = new Map();
    for (const c of all) {
      const once = lines.includes(c) ? lines.replace(c, "") : lines + c;
      for (const some of [once, ...(lines.includes(c) ? all.filter((d) => !lines.includes(d)).map((d) => once + d) : [])]) {
        const k = keyAt.get([...some].sort().join(""));
        if (k && entry.has(glyphOf(k)[0]) && !grammar.has(glyphOf(k)[0]) && !near.has(called(k))) near.set(called(k), k);
      }
    }
    const inside = [...ideas.values()].filter((idea) => [...glyphOf(idea.key)[2]].every((c) => lines.includes(c)));
    box.replaceChildren(el("h3", { className: "alien", textContent: "No human word" }), el("p", { className: "gist", textContent: tale(key) }), el("p", { textContent: "This can happen too, but no word is for it." }),
      ...(inside.length ? [el("p", { textContent: `In it: ${inside.map((idea) => `${idea.name} (${idea.says})`).join("; ")}.` })] : []),
      ...(near.size ? [el("p", {}, "One line away: ", ...[...near].slice(0, 8).flatMap(([said, k], i) => { const button = el("button", { type: "button", className: "word", textContent: said }); button.addEventListener("click", () => load(k)); return [i ? " · " : "", button]; }))] : []));
  }
  $("#lines").replaceChildren(...(key ? reading(key, w ? w.ideas : []) : [...lines].map((c) => el("li", { className: "bare" }, el("b", { textContent: data.events[c.charCodeAt(0) - 97] })))));
  if (playing?.button === $("#say")) hush();
  $("#say").hidden = !key;
  if (key) $("#say").textContent = `Say “${[...glyphOf(key)[4]].map(syllable).join("")}”`;
  node.setAttribute("aria-label", key ? name || "A shape without a word" : "An unfinished shape");
  document.querySelectorAll("#ideas button").forEach((n) => n.setAttribute("aria-pressed", String(n.dataset.key === key)));
}
let from;
const spotOf = (e) => { const box = $("#pad").getBoundingClientRect(); return [((e.clientX - box.left) / box.width) * 2.8 - 0.4, ((e.clientY - box.top) / box.height) * 2.8 - 0.4]; };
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
$("#mirror").addEventListener("click", () => change(inMirror));
$("#any").addEventListener("click", () => { drawnLines = new Set(data.glyphs[Math.floor(Math.random() * data.glyphs.length)][2]); drawPad(); });
$("#clear").addEventListener("click", () => { drawnLines = new Set(); drawPad(); });
$("#say").addEventListener("click", () => speak($("#say"), [[keyAt.get([...drawnLines].sort().join(""))]]));
for (const [box, some] of [["#ideas", data.ideas], ["#grammar", data.grammar]]) {
  $(box).append(...some.map(([name, says, key]) => {
    const small = svg("svg", { "aria-hidden": "true" }), button = el("button", { type: "button" }, small, el("span", {}, el("b", { textContent: name }), says));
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
    const card = el("button", { type: "button", className: "card" }, glyphs, el("b", { textContent: w.name }), el("span", { className: isCore(w) || ideas.has(w.name) ? "says" : "", textContent: ideas.get(w.name)?.says ?? w.made }));
    card.addEventListener("click", () => show(w));
    return card;
  }));
  $("#more").hidden = shown >= found.length;
}
function search() {
  const q = $("#search").value.trim().toLowerCase(), topic = $("#topic").value;
  const rank = (w) => (w.name.toLowerCase() === q ? 0 : w.others.some((o) => o.toLowerCase() === q) ? 1 : w.name.toLowerCase().startsWith(q) ? 2 : w.name.toLowerCase().includes(q) || w.others.some((o) => o.includes(q)) ? 3 : w.made.toLowerCase().includes(q) ? 4 : 9);
  found = words.filter((w) => !topic || w.topic === topic).map((w) => [q ? rank(w) : isCore(w) ? 0 : 1, w]).filter(([r]) => r < 9).sort((a, b) => a[0] - b[0]).map(([, w]) => w);
  shown = 0;
  $("#grid").replaceChildren();
  $("#found").textContent = found.length ? `${found.length.toLocaleString("en")} ${found.length === 1 ? "word" : "words"}` : `No word has “${q}” in it. Try a simpler one, or let the translator build it.`;
  more();
}
$("#search").addEventListener("input", search);
$("#topic").addEventListener("change", search);
$("#more").addEventListener("click", more);
$("#random").addEventListener("click", () => show(words[Math.floor(Math.random() * words.length)]));

// ---- The story ----

$("#tell").addEventListener("click", () => {
  let told;
  speak($("#tell"), data.story.map(([, , codes]) => codes), (here) => {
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
function drawTale() {
  if (playing?.button === $("#tell")) hush();
  $("#tale").replaceChildren(...data.story.map(([english, , , says]) => el("article", {}, el("div"), el("div", {}, el("h3", { textContent: english }), el("p", { textContent: says })))));

  data.story.forEach(([, said, codes, says], i) => {
    const article = $("#tale").children[i], note = article.querySelector("p");
    const over = (s, w, name) => {
      article.querySelectorAll(".on").forEach((n) => n.classList.remove("on"));
      note.textContent = s === undefined ? says : `${name}, in ${said[w]}`;
      if (s !== undefined) article.querySelector(`[data-at="${s} ${w}"]`).classList.add("on");
    };
    drawText(article.firstChild, [codes], 12, over, open);
  });
}

// ---- Start ----

drawWord($("#logo"), entry.get("house").code, 10);
$("#count").textContent = words.length.toLocaleString("en");
$("#source").value = data.samples[0][0];
const drawAll = () => { drawField(); tell(now); drawTale(); };
drawPad();
search();
drawAll();
let width = innerWidth, resized;
addEventListener("resize", () => { if (innerWidth === width) return; width = innerWidth; clearTimeout(resized); resized = setTimeout(drawAll, 150); });
