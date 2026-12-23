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

const data = await (await fetch("data.json")).json();
const names = data.atoms.flatMap(([a, b], i) => [[i, a, b], [15 - i, b, a]]).sort((a, b) => a[0] - b[0]).map(([, a]) => a);
const words = data.words.map(([name, others, made, code, topic, atoms]) => ({ name, others, made, code, topic, atoms }));
const entry = new Map(words.flatMap((w) => [w.name, ...w.others].map((n) => [n, w])));
words.forEach((w) => entry.set(w.name, w));

// ---- Drawing ----

const blocks = data.blocks.map(([name, says, idea, sound, partner], i) => ({ name, says, idea: !!idea, sound, partner, key: String.fromCharCode(0x100 + i) }));
/** What a block says, if that is more than its name. */
const gist = ({ name, says }) => (says === name ? "" : says);
const blockOf = (key) => blocks[key.charCodeAt(0) - 0x100];
const glyphOf = (key) => data.glyphs[key.charCodeAt(0) - 0x4e00];
const linesOf = (key) => [...glyphOf(key)[2]].map((c) => data.lines[c.charCodeAt(0) - 97]);
/** How many blocks a glyph holds. */
const holds = (key) => { const [halves, bar] = glyphOf(key); return (halves[1] === " " ? 1 : 2) + (bar > 0); };
/** A text is parts, and each part is points, glyphs, blocks and syllables. */
const parts = new Map();
function partsOf(code) {
  if (!parts.has(code)) parts.set(code, code ? code.split("/").map((some) => {
    const [points, glyphs, blocks, sounds] = some.split(":");
    return { points: +points, glyphs: [...glyphs], blocks: [...blocks], sounds: [...sounds] };
  }) : []);
  return parts.get(code);
}
/** The glyphs of a word that stands alone. */
const cellsOf = (code) => partsOf(code).flatMap((part) => part.glyphs);
/** The outline of a glyph. Its outer lines lie flat against the sides of the square it fills. */
function pathOf(key, x, y, step) {
  const points = [...glyphOf(key)[3]].map((c) => data.points[c.charCodeAt(0) - 0x100]).map(([a, b]) => `${(x + a * step).toFixed(2)} ${(y + b * step).toFixed(2)}`);
  return `M${points.join("L")}Z`;
}
/** A cell of points: bit 0 is the top left one, bit 1 the one below it. */
function dotsOf(points, x, y, step) {
  const r = step * 0.17, out = [];
  for (let i = 0; i < 9; i++) if (points & (1 << i)) out.push(`M${(x + Math.floor(i / 3) * step - r).toFixed(2)} ${(y + (i % 3) * step).toFixed(2)}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0Z`);
  return out.join("");
}

function drawWord(node, code, step, wide = Infinity) {
  const cells = cellsOf(code), row = Math.max(1, Math.min(cells.length, wide));
  const w = (row * 3 - 1) * step, h = (Math.ceil(cells.length / row) * 3 - 1) * step;
  node.setAttribute("viewBox", `${-step / 4} ${-step / 4} ${w + step / 2} ${h + step / 2}`);
  node.replaceChildren(svg("path", { d: cells.map((c, i) => pathOf(c, (i % row) * 3 * step, Math.floor(i / row) * 3 * step, step)).join("") }));
  return [w + step / 2, h + step / 2];
}

/** Sentences on one big grid: a cell without lines is a space or punctuation, and an empty row ends a sentence. */
function setOut(sentences, wide) {
  const cells = [];
  let row = 0;
  sentences.forEach((codes, s) => {
    let at = 0;
    codes.forEach((code, w) => partsOf(code).forEach(({ points, glyphs }, p) => {
      const some = [{ points }, ...glyphs.map((glyph) => ({ glyph }))];
      if (at + some.length > wide) [row, at] = [row + 1, 0];
      if (!at && !points) at = -1;
      some.forEach((cell, i) => (cell.glyph || cell.points) && cells.push({ s, w, p, i, row, at: at + i, ...cell }));
      at += some.length;
    }));
    row += 2;
  });
  return [cells, row - 1];
}

function drawText(box, sentences, best, over = () => {}, press = () => {}, least = 1) {
  const width = box.clientWidth - parseFloat(getComputedStyle(box).paddingLeft) - parseFloat(getComputedStyle(box).paddingRight);
  const longest = Math.max(6, least, ...sentences.flat().flatMap((c) => partsOf(c).map((part) => part.glyphs.length + 1)));
  const wide = Math.max(longest, Math.floor(width / (3 * best)));
  const step = Math.min(best, width / (3 * wide));
  const [cells, rows] = setOut(sentences, wide);
  const page = svg("svg", { width, height: Math.max(1, rows * 3 * step) }), groups = new Map();
  for (const { s, w, p, i, row, at, points, glyph } of cells) {
    const key = `${s} ${w}`, x = at * 3 * step, y = row * 3 * step;
    if (!groups.has(key)) {
      const group = svg("g", { "data-at": key });
      group.addEventListener("pointerenter", () => over(s, w));
      group.addEventListener("pointerleave", () => over());
      group.addEventListener("click", () => press(s, w));
      groups.set(key, group);
      page.append(group);
    }
    groups.get(key).append(svg("rect", { "data-cell": `${p} ${i}`, x: x - step / 2, y: y - step / 2, width: 3 * step, height: 3 * step }), svg("path", { d: glyph ? pathOf(glyph, x, y, step) : dotsOf(points, x, y, step) }));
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
/** The syllables of a text, and the part and cell that each one is in. Cell 0 is the points. */
function syllablesOf(code) {
  return partsOf(code).flatMap(({ glyphs, blocks, sounds }, p) => {
    const cells = [...Array(sounds.length - blocks.length).fill(0), ...glyphs.flatMap((glyph, i) => Array(holds(glyph)).fill(i + 1))];
    return sounds.map((sound, i) => ({ sound, p, cell: cells[i], first: i === sounds.length - blocks.length, ends: i === sounds.length - 1 }));
  });
}
let audio, voice, playing;
/** The recording, cut into its syllables. */
async function wakeVoice() {
  const file = await fetch("sounds.mp3");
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
        source.playbackRate.value = first ? 1.1 : last ? 0.94 : 1; // the first block of a word is higher, and a sentence ends lower
        gain.gain.value = first ? 1 : 0.8;
        source.connect(gain).connect(audio.destination);
        source.start(time);
        mine.sources.add(source);
        source.onended = () => mine.sources.delete(source);
        heard.push([time, cells[n++]]);
        time += source.buffer.duration / source.playbackRate.value + (last ? 0.55 : ends ? 0.2 : 0.04);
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
  if (now) box.querySelector(`[data-at="${s} ${now.w}"]`)?.querySelector(`[data-cell="${now.p} ${now.cell}"]`)?.classList.add("now");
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
  const wide = Math.max(4, Math.floor((Math.min(680, innerWidth - 28) - 90) / 42));
  const [width, height] = drawWord($("#entry-glyphs"), w.code, 14, wide);
  Object.assign($("#entry-glyphs").style, { width: `${width}px`, aspectRatio: `${width} / ${height}` });
  $("#entry-name").textContent = w.name;
  $("#entry-others").textContent = w.others.length ? `also ${w.others.join(", ")}` : "";
  hush();
  const said = syllablesOf(w.code).map(({ sound }) => el("span", { textContent: syllable(sound) }));
  const listen = el("button", { type: "button", className: "listen", textContent: "Listen" });
  listen.addEventListener("click", () => speak(listen, [[w.code]], (now) => said.forEach((span, i) => span.classList.toggle("now", i === now?.i))));
  $("#entry-sound").replaceChildren(listen, el("i", {}, ...said.flatMap((span, i) => (i ? ["\u00ad", span] : [span]))));
  $("#entry-blocks").replaceChildren(...partsOf(w.code).flatMap((part) => part.blocks).map((key) => el("li", {}, half(blockOf(key), 14), el("b", { textContent: blockOf(key).name }), el("span", { textContent: gist(blockOf(key)) }))));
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

const core = words.filter((w) => isCore(w) && !/^(number|there are|\d|an? \d|-?\d)/.test(w.made));
const fieldWords = core.map((_, i) => core[(i * 23 + core.findIndex((w) => w.name === "fear")) % core.length]);
let lit;
function drawField() {
  const box = $("#field"), { width, height } = box.getBoundingClientRect();
  const step = width < 500 ? 11 : 15, wide = Math.ceil(width / (3 * step)), rows = Math.ceil(height / (3 * step));
  const dots = [], shown = [];
  let row = 0, at = 0, n = 0;
  while (row < rows) {
    const some = fieldWords[n++ % fieldWords.length], long = cellsOf(some.code).length;
    if (at + long > wide - 1) {
      [row, at] = [row + 1, 0];
      if (long > wide - 1) continue;
      if (row >= rows) break;
    }
    const y = row * 3 * step + step, x = at * 3 * step + step;
    const path = svg("path", { d: cellsOf(some.code).map((c, i) => pathOf(c, x + i * 3 * step, y, step)).join("") });
    if (y < height - 190) shown.push({ path, w: some });
    dots.push(path);
    at += long + 1;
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
    $("#lit span").textContent = w.made;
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
  run.unpackArchive(await (await fetch("latis.zip")).arrayBuffer(), "zip");
  run.runPython("import json, sys\nsys.path.insert(0, '.')\nimport translate, website\nit = translate.Translator()\n");
  return run.runPython("lambda text: json.dumps(website.translated(translate.Translator(), text))");
}

async function translate() {
  const text = $("#source").value.trim(), mine = ++asked;
  if (!text) return tell({ lines: [], made: [], unknown: [], lost: [], light: [], doubts: [], sums: [], clash: [] });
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
  const over = (s, w) => {
    document.querySelectorAll("#write .on").forEach((n) => n.classList.remove("on"));
    $("#spot").textContent = s === undefined ? "" : said[s][w];
    if (s === undefined) return;
    $(`#page [data-at="${s} ${w}"]`)?.classList.add("on");
    marks[s]?.[w]?.classList.add("on");
  };
  drawText($("#page"), result.lines.map(([, , codes]) => codes), 9, over, (s, w) => firstWord(said[s][w]) && show(firstWord(said[s][w])));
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
  const glyphs = result.lines.flatMap(([, , codes]) => codes).reduce((n, c) => n + cellsOf(c).length, 0);
  $("#listen").hidden = !glyphs;
  $("#state").textContent = glyphs ? `${glyphs} glyphs in ${result.lines.length} ${result.lines.length === 1 ? "sentence" : "sentences"}` : "Nothing to translate yet";
  $("#notes").replaceChildren(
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
  $("#spot").textContent = here ? `${now.lines[here.s][1][here.w]}: ${syllable(here.sound)}` : "";
}));
$("#save").addEventListener("click", () => {
  const page = $("#page svg").cloneNode(true), pad = 24, w = +page.getAttribute("width") + 2 * pad, h = +page.getAttribute("height") + 2 * pad;
  page.querySelectorAll("rect").forEach((r) => r.remove());
  for (const [name, value] of Object.entries({ xmlns: "http://www.w3.org/2000/svg", viewBox: `${-pad} ${-pad} ${w} ${h}`, width: w, height: h, fill: "#5dff62", style: "background:#000" })) page.setAttribute(name, value);
  const link = el("a", { href: URL.createObjectURL(new Blob([page.outerHTML], { type: "image/svg+xml" })), download: "latis.svg" });
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
});

// ---- Reading a glyph ----

/** The upper half of a glyph: the lines that touch the top row. */
const upper = new Map();
for (const glyph of data.glyphs) if (glyph[0][0] > " " && !upper.has(glyph[0][0])) upper.set(glyph[0][0], [...glyph[2]].map((c) => data.lines[c.charCodeAt(0) - 97]).filter(([, a, , b]) => a === 0 || b === 0));
function half(block, step) {
  const lines = upper.get(block.key), node = svg("svg", { class: "half", viewBox: "-0.2 -0.2 2.4 1.4", width: 2.4 * step, height: 1.4 * step, "aria-hidden": "true" });
  node.append(svg("path", { d: lines.map(([a, b, c, d]) => `M${a} ${b}L${c} ${d}`).join("") }));
  return node;
}
/** The glyph with the least bar for every two blocks. A space is an empty half. */
const pairs = new Map();
data.glyphs.forEach(([halves, bar], i) => bar === 0 && !halves.includes("?") && !pairs.has(halves) && pairs.set(halves, String.fromCharCode(0x4e00 + i)));
const picked = { first: blocks.find((b) => b.name === "house").key, second: blocks.find((b) => b.name === "light").key };
for (const side of ["first", "second"]) {
  for (const idea of [true, false]) {
    if (!idea) $(`#${side} div`).append(el("p", { textContent: "Grammar" }));
    for (const block of blocks.filter((b) => b.idea === idea)) {
      const button = el("button", { type: "button", title: block.says }, half(block, 11), block.name);
      button.dataset.key = block.key;
      button.addEventListener("click", () => { picked[side] = block.key; drawGlyph(); });
      $(`#${side} div`).append(button);
    }
  }
}
/** One line of a glyph, cut halfway to the next line where two meet. The outline cuts off the rest. */
function barOf(line, lines, half) {
  const ends = [[line[0], line[1]], [line[2], line[3]]], sides = [[], []];
  const way = (p, q) => { const long = Math.hypot(q[0] - p[0], q[1] - p[1]); return [(q[0] - p[0]) / long, (q[1] - p[1]) / long]; };
  const [dx, dy] = way(...ends), n = [-dy, dx];
  ends.forEach((p, i) => {
    const d = way(p, ends[1 - i]);
    const near = lines.filter((l) => l !== line).flatMap(([a, b, c, e]) => (a === p[0] && b === p[1] ? [way(p, [c, e])] : c === p[0] && e === p[1] ? [way(p, [a, b])] : []));
    let cut = [n[0] * half, n[1] * half], out = near.length ? 0 : 0.4;
    const next = near.length === 1 ? near[0] : near.find((e) => d[0] * e[0] + d[1] * e[1] < -0.99);
    if (next && d[0] * next[0] + d[1] * next[1] > -0.99) {
      const u = way([0, 0], [d[0] + next[0], d[1] + next[1]]), k = (half / Math.abs(d[0] * u[1] - d[1] * u[0])) * (u[0] * n[0] + u[1] * n[1] > 0 ? 1 : -1);
      cut = [u[0] * k, u[1] * k];
    }
    sides[0].push([p[0] + cut[0] - d[0] * out, p[1] + cut[1] - d[1] * out]);
    sides[1].unshift([p[0] - cut[0] - d[0] * out, p[1] - cut[1] - d[1] * out]);
  });
  return `M${[...sides[0], ...sides[1]].map((q) => q.join(" ")).join("L")}Z`;
}
function drawGlyph() {
  const { first, second } = picked, node = $("#glyph"), one = pairs.get(first + second);
  const keys = one ? [one] : [pairs.get(first + " "), pairs.get(second + " ")];
  node.setAttribute("viewBox", one ? "-0.35 -0.35 2.7 2.7" : "-0.35 -1.85 5.7 5.7");
  const kind = ([, a, , b]) => (a === 0 || b === 0 ? "level" : a === 2 || b === 2 ? "up" : "slant");
  node.replaceChildren(...keys.flatMap((key, k) => [
    ...[0, 1, 2].flatMap((x) => [0, 1, 2].map((y) => svg("circle", { cx: k * 3 + x, cy: y, r: 0.07 }))),
    svg("clipPath", { id: `outline${k}` }, svg("path", { d: pathOf(key, 0, 0, 1) })),
    svg("g", { transform: `translate(${k * 3} 0)` }, svg("g", { "clip-path": `url(#outline${k})` }, svg("path", { class: "slant", d: pathOf(key, 0, 0, 1) }), ...linesOf(key).map((l) => svg("path", { class: !one && kind(l) === "up" ? "slant" : kind(l), d: barOf(l, linesOf(key), 0.09) })))),
  ]));
  const [a, b] = [first, second].map(blockOf);
  node.setAttribute("aria-label", `The glyph for ${a.name} and ${b.name}`);
  $("#reading").replaceChildren(el("b", { textContent: a.name }), gist(a) && `: ${gist(a)}`, el("br"), el("b", { textContent: b.name }), gist(b) && `: ${gist(b)}`, ...(one ? [] : [el("br"), "These two don’t fit together, so each gets a glyph. Its lower half is empty."]));
  const all = words.map((w) => [w, partsOf(w.code)[0]?.blocks ?? []]).filter(([, some]) => some.includes(first) || some.includes(second));
  const both = all.filter(([, some]) => some.some((key, i) => key === first && some[i + 1] === second));
  const some = (both.length ? both : all.filter(([, keys]) => keys[0] === first)).sort((x, y) => x[1].length - y[1].length).slice(0, 12);
  $("#family-says").textContent = both.length ? `Words with ${a.name} and ${b.name} together` : `No word has ${a.name} and ${b.name} together. Some that start with ${a.name}`;
  $("#family").replaceChildren(...some.map(([w]) => {
    const small = svg("svg", { "aria-hidden": "true" }), button = el("button", { type: "button" }, small, w.name);
    const [width, height] = drawWord(small, w.code, 10);
    small.style.aspectRatio = `${width} / ${height}`;
    button.addEventListener("click", () => show(w));
    return button;
  }));
  if (playing?.button === $("#say")) hush();
  $("#say").textContent = `Say “${syllable(a.sound)}${syllable(b.sound)}”`;
  for (const side of ["first", "second"]) document.querySelectorAll(`#${side} button`).forEach((n) => n.setAttribute("aria-pressed", String(n.dataset.key === picked[side])));
}
$("#say").addEventListener("click", () => {
  const { first, second } = picked, one = pairs.get(first + second);
  speak($("#say"), [[`:${one ?? pairs.get(first + " ") + pairs.get(second + " ")}:${first + second}:${blockOf(first).sound + blockOf(second).sound}`]]);
});

// ---- Punctuation ----

const bits = (left = [], middle = [], right = []) => [left, middle, right].reduce((sum, rows, c) => sum + rows.reduce((n, r) => n + (1 << (3 * c + r)), 0), 0);
const MARKS = [
  [bits([0, 2], [1], [0, 2]), "Is it so?", "Goes before what is asked."],
  [bits([2], [0], [2]), "Do this!", "I want what comes next to happen."],
  [bits([1], [1], [1]), "Says:", "What comes next is what the first one tells."],
  [bits([], [0]), "End", "One point ends one clause, two points two."],
  [bits([], [0]), "Before", "In the middle column, before a word: this came earlier."],
  [bits([], [1]), "Not", "One row lower: it isn’t so."],
  [bits([], [2]), "Can", "At the bottom: it could be so."],
  [bits([0]), "A clause", "In the left column: the word is about all of the clause that follows. On the right, the other one is a clause."],
  [bits([1]), "Nobody said", "One row lower: it doesn’t say who."],
  [bits([2]), "The other", "At the bottom: the two trade places, so “I see you” becomes “you see me”."],
];
$("#marks").append(...MARKS.map(([points, name, says]) => {
  const node = svg("svg", { viewBox: "-0.3 -0.3 2.6 2.6", "aria-hidden": "true" });
  node.append(...[0, 1, 2].flatMap((x) => [0, 1, 2].map((y) => svg("circle", { cx: x, cy: y, r: 0.07 }))), svg("path", { d: dotsOf(points, 0, 0, 1) }));
  return el("li", {}, node, el("b", { textContent: name }), el("span", { textContent: says }));
}));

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
    const card = el("button", { type: "button", className: "card" }, glyphs, el("b", { textContent: w.name }), el("span", { className: isCore(w) ? "says" : "", textContent: w.made }));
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
  const longest = Math.max(...data.story.flatMap(([, , codes]) => codes.flatMap((c) => partsOf(c).map((part) => part.glyphs.length + 1))));
  data.story.forEach(([, said, codes, says], i) => {
    const article = $("#tale").children[i], note = article.querySelector("p");
    const over = (s, w) => {
      article.querySelectorAll(".on").forEach((n) => n.classList.remove("on"));
      note.textContent = s === undefined ? says : said[w];
      if (s !== undefined) article.querySelector(`[data-at="${s} ${w}"]`).classList.add("on");
    };
    drawText(article.firstChild, [codes], 12, over, (s, w) => firstWord(said[w]) && show(firstWord(said[w])), longest);
  });
}

// ---- Start ----

drawWord($("#logo"), entry.get("language").code, 10);
$("#count").textContent = words.length.toLocaleString("en");
$("#source").value = data.samples[0][0];
const drawAll = () => { drawField(); tell(now); drawTale(); };
drawGlyph();
search();
drawAll();
let width = innerWidth, resized;
addEventListener("resize", () => { if (innerWidth === width) return; width = innerWidth; clearTimeout(resized); resized = setTimeout(drawAll, 150); });
