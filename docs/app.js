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
const takes = data.atoms.reduce((all, [, , n], i) => ((all[i] = all[15 - i] = n), all), []);
const words = data.words.map(([name, others, made, code, topic]) => ({ name, others, made, code, topic }));
const entry = new Map(words.flatMap((w) => [w.name, ...w.others].map((n) => [n, w])));
words.forEach((w) => entry.set(w.name, w));

// ---- Drawing ----

/** Every glyph by its atoms, as [atoms, lines, outline]. A single atom at the end of a word borrows one. */
const glyphs = new Map(data.glyphs.map((g) => [g[0], g]));
data.single.forEach((some, a) => glyphs.set(a.toString(16), glyphs.get(some)));
const linesOf = (some) => [...glyphs.get(some)[1]].map((c) => data.lines[c.charCodeAt(0) - 97]);
const cellsOf = (code) => code.split(".");
/** The outline of a glyph. Its outer lines lie flat against the sides of the square it fills. */
function pathOf(some, x, y, step) {
  const points = [...glyphs.get(some)[2]].map((c) => data.points[c.charCodeAt(0) - 0x100]).map(([a, b]) => `${(x + a * step).toFixed(2)} ${(y + b * step).toFixed(2)}`);
  return `M${points.join("L")}Z`;
}

function drawWord(node, code, step, wide = Infinity) {
  const cells = cellsOf(code), row = Math.max(1, Math.min(cells.length, wide));
  const w = (row * 3 - 1) * step, h = (Math.ceil(cells.length / row) * 3 - 1) * step;
  node.setAttribute("viewBox", `${-step / 4} ${-step / 4} ${w + step / 2} ${h + step / 2}`);
  node.replaceChildren(svg("path", { d: cells.map((c, i) => pathOf(c, (i % row) * 3 * step, Math.floor(i / row) * 3 * step, step)).join("") }));
  return [w + step / 2, h + step / 2];
}

/** Sentences on one big grid: a space is an empty cell, and an empty row ends a sentence. */
function setOut(sentences, wide) {
  const cells = [];
  let row = 0;
  sentences.forEach((codes, s) => {
    let at = 0;
    codes.forEach((code, w) => {
      const long = cellsOf(code).length;
      if (at && at + 1 + long > wide) [row, at] = [row + 1, 0];
      else if (at) at += 1;
      cells.push({ s, w, code, row, at, long });
      at += long;
    });
    row += 2;
  });
  return [cells, row - 1];
}

/** The same without keeping words whole: the cells simply go on in the next row, as in the drawings. */
function flow(sentences, wide) {
  const out = [];
  let row = 0;
  sentences.forEach((words, s) => {
    let cell = 0;
    words.forEach((code, w) => {
      const long = cellsOf(code).length;
      out.push({ s, w, code, row: row + Math.floor(cell / wide), at: cell % wide, long });
      cell += long + 1;
    });
    row += Math.ceil((cell - 1) / wide) + 1;
  });
  return [out, row - 1];
}

function drawText(box, sentences, best, over = () => {}, press = () => {}, least = 1) {
  const width = box.clientWidth - parseFloat(getComputedStyle(box).paddingLeft) - parseFloat(getComputedStyle(box).paddingRight);
  const longest = Math.max(least, ...sentences.flat().map((c) => cellsOf(c).length));
  const whole = width / (3 * longest) >= 6; // on a narrow screen, a long word goes on in the next row
  const wide = whole ? Math.max(longest, Math.floor(width / (3 * best))) : Math.floor(width / 20);
  const step = Math.min(best, width / (3 * wide));
  const [cells, rows] = whole ? setOut(sentences, wide) : flow(sentences, wide);
  const page = svg("svg", { width, height: Math.max(1, rows * 3 * step) });
  for (const { s, w, code, row, at, long } of cells) {
    const group = svg("g", { "data-at": `${s} ${w}` });
    const spot = (i) => [((at + i) % wide) * 3 * step, (row + Math.floor((at + i) / wide)) * 3 * step];
    for (let i = 0; i < long; i++) group.append(svg("rect", { x: spot(i)[0] - step / 2, y: spot(i)[1] - step / 2, width: 3 * step, height: 3 * step }));
    group.append(svg("path", { d: cellsOf(code).map((c, i) => pathOf(c, ...spot(i), step)).join("") }));
    group.addEventListener("pointerenter", () => over(s, w));
    group.addEventListener("pointerleave", () => over());
    group.addEventListener("click", () => press(s, w));
    page.append(group);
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

const syllable = (cell) => data.sounds.start[parseInt(cell[0], 16)] + (cell[1] ? data.sounds.end[parseInt(cell[1], 16)] : data.sounds.weak);
/** The syllables of a word, two atoms in each, and the place of the glyph that each one starts in. */
function syllablesOf(code) {
  const places = cellsOf(code).flatMap((cell, i) => [...cell].map(() => i));
  return code.replaceAll(".", "").match(/..?/g).map((cell, i) => ({ cell, glyph: places[i * 2] }));
}
let audio, voice, playing;
/** The recording, cut into its syllables. */
async function wakeVoice() {
  const file = await fetch("sounds.mp3");
  if (!file.ok) throw new Error(`sounds.mp3: ${file.status}`);
  const whole = await audio.decodeAudioData(await file.arrayBuffer());
  const all = whole.getChannelData(0), slot = data.sounds.slot * whole.sampleRate;
  return Array.from({ length: 272 }, (_, i) => {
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
  const cells = sentences.flatMap((codes, s) => codes.flatMap((code, w) => syllablesOf(code).map(({ cell, glyph }, i, all) => ({ s, w, i, cell, glyph, ends: i === all.length - 1, last: i === all.length - 1 && w === codes.length - 1 }))));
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
        const { i, cell, ends, last } = cells[n], source = audio.createBufferSource(), gain = audio.createGain();
        source.buffer = cuts[cell[1] ? parseInt(cell, 16) : 256 + parseInt(cell, 16)];
        source.playbackRate.value = i === 0 ? 1.1 : last ? 0.94 : 1; // every word starts higher, and a sentence ends lower
        gain.gain.value = i === 0 ? 1 : 0.8;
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
  if (now) box.querySelector(`[data-at="${s} ${now.w}"]`)?.querySelectorAll("rect")[now.glyph]?.classList.add("now");
}

// ---- One word, taken apart ----

const isCore = (w) => w.topic === "core";
const atomsOf = (code) => [...code.replaceAll(".", "")].map((c) => names[parseInt(c, 16)]).join(" ");

function branch(w) {
  const line = el("p");
  if (isCore(w)) line.append(atomsOf(w.code), el("small", { textContent: w.made }));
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
  const said = syllablesOf(w.code).map(({ cell }) => el("span", { textContent: syllable(cell) }));
  const listen = el("button", { type: "button", className: "listen", textContent: "Listen" });
  listen.addEventListener("click", () => speak(listen, [[w.code]], (now) => said.forEach((span, i) => span.classList.toggle("now", i === now?.i))));
  $("#entry-sound").replaceChildren(listen, el("i", {}, ...said.flatMap((span, i) => (i ? ["\u00ad", span] : [span]))));
  $("#entry-tree").replaceChildren(...branch(w).childNodes);
  $("#entry-atoms").textContent = isCore(w) ? "" : atomsOf(w.code);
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
  $("#spot").textContent = here ? `${now.lines[here.s][1][here.w]}: ${syllable(here.cell)}` : "";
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

const GIST = { x: "it", y: "the other", equal: "one is the other", distinct: "one isn’t the other", union: "the two are one", disjoint: "the two are apart", and: "both are so", or: "at least one is so", excess: "more of it than usual", deficit: "less of it than usual", successor: "what comes after it", predecessor: "what came before it", interior: "what is within it", exterior: "what is around it", potential: "the ways it could be", actual: "the way it is" };
const picked = { first: names.indexOf("interior"), second: names.indexOf("x"), more: 0 };
for (const side of ["first", "second"]) {
  data.atoms.forEach((_, i) => $(`#${side}`).append(el("div", { className: "pair" }, ...[i, 15 - i].map((n) => {
    const button = el("button", { type: "button", textContent: names[n] });
    button.dataset.n = n;
    button.addEventListener("click", () => { picked[side] = n; picked.more = 0; drawGlyph(); });
    return button;
  }))));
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
  const { first, second, more } = picked, node = $("#glyph");
  node.setAttribute("viewBox", "-0.35 -0.35 2.7 2.7");
  const pair = first.toString(16) + second.toString(16), family = data.glyphs.map(([row]) => row).filter((row) => row.startsWith(pair)), some = family[more];
  const kind = ([a, b, c, d]) => (b === d ? "level" : a === c ? "up" : "slant");
  const lines = linesOf(some).sort((a, b) => ["slant", "up", "level"].indexOf(kind(a)) - ["slant", "up", "level"].indexOf(kind(b)));
  node.replaceChildren(
    ...[0, 1, 2].flatMap((x) => [0, 1, 2].map((y) => svg("circle", { cx: x, cy: y, r: 0.07 }))),
    svg("clipPath", { id: "outline" }, svg("path", { d: pathOf(some, 0, 0, 1) })),
    svg("path", { class: "slant", d: pathOf(some, 0, 0, 1) }),
    svg("g", { "clip-path": "url(#outline)" }, ...lines.map((l) => svg("path", { class: kind(l), d: barOf(l, lines, 0.09) }))));
  node.setAttribute("aria-label", `The glyph for ${atomsOf(some)}`);
  $("#reading").replaceChildren(el("b", { textContent: names[first] }), `, ${GIST[names[first]]}`, el("br"), el("b", { textContent: names[second] }), `, ${GIST[names[second]]}`, ...(more ? [el("br"), el("b", { textContent: `then ${atomsOf(some.slice(2))}` })] : []));
  $("#family-says").textContent = `${family.length} glyphs start with ${names[first]} ${names[second]}, simplest first. The first one stops there. The others go on.`;
  $("#family").replaceChildren(...family.map((row, i) => {
    const small = svg("svg", { "aria-hidden": "true" }), button = el("button", { type: "button", title: atomsOf(row) }, small);
    drawWord(small, row, 10);
    button.setAttribute("aria-label", atomsOf(row));
    button.setAttribute("aria-pressed", String(i === more));
    button.addEventListener("click", () => { picked.more = i; drawGlyph(); $("#family").children[i].focus(); });
    return button;
  }));
  if (playing?.button === $("#say")) hush();
  $("#say").textContent = `Say “${syllablesOf(some).map(({ cell }) => syllable(cell)).join("")}”`;
  for (const side of ["first", "second"]) document.querySelectorAll(`#${side} button`).forEach((b) => b.setAttribute("aria-pressed", String(+b.dataset.n === picked[side])));
}

$("#say").addEventListener("click", () => speak($("#say"), [[data.glyphs.map(([row]) => row).filter((row) => row.startsWith(picked.first.toString(16) + picked.second.toString(16)))[picked.more]]]));

// ---- The dictionary ----

const TOPICS = { core: "Core words", "01-base": "Basics", "02-nature": "Nature", "03-life": "Life", "04-doing": "Doing", "05-mind": "Mind", "06-people": "People", "07-things": "Things", "08-time-number": "Time and number", "09-elements": "Elements", "10-abstract": "Abstract", "11-science": "Science", "12-more": "More words", "13-everyday": "Everyday" };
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
  const longest = Math.max(...data.story.flatMap(([, , codes]) => codes.map((c) => cellsOf(c).length)));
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

drawWord($("#logo"), cellsOf(entry.get("nothing").code)[0], 10);
$("#count").textContent = words.length.toLocaleString("en");
$("#source").value = data.samples[0][0];
const drawAll = () => { drawField(); tell(now); drawTale(); };
drawGlyph();
search();
drawAll();
let width = innerWidth, resized;
addEventListener("resize", () => { if (innerWidth === width) return; width = innerWidth; clearTimeout(resized); resized = setTimeout(drawAll, 150); });
