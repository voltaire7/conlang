const $ = (s) => document.querySelector(s);
const el = (tag, told = {}, ...inside) => {
  const node = Object.assign(document.createElement(tag), told);
  node.append(...inside);
  return node;
};
const svg = (tag, told = {}) => {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(told)) node.setAttribute(name, value);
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

const linesOf = (some) => [...(some.length === 2 ? data.shapes[parseInt(some, 16)] : data.single[parseInt(some, 16)])].map((c) => data.lines[c.charCodeAt(0) - 97]);
const cellsOf = (code) => code.match(/..?/g) ?? [];
const kept = {};
/** The lines of a glyph, and its corners as paths of their own, so that they come out pointed. Where three lines meet, that's the outer corner. */
function strokesOf(some) {
  if (kept[some]) return kept[some];
  const lines = linesOf(some), out = lines.map(([a, b, c, d]) => [[a, b], [c, d]]), points = {};
  for (const [a, b, c, d] of lines) {
    (points[[a, b]] ??= []).push([c, d, Math.atan2(d - b, c - a)]);
    (points[[c, d]] ??= []).push([a, b, Math.atan2(b - d, a - c)]);
  }
  for (const [point, ways] of Object.entries(points)) {
    if (ways.length < 2) continue;
    ways.sort((a, b) => a[2] - b[2]);
    const gap = ways.map((way, i) => (ways[(i + 1) % ways.length][2] - way[2] + 2 * Math.PI) % (2 * Math.PI));
    const k = gap.indexOf(Math.max(...gap));
    out.push([ways[k].slice(0, 2), point.split(",").map(Number), ways[(k + 1) % ways.length].slice(0, 2)]);
  }
  return (kept[some] = out);
}
const pathOf = (some, x, y, step) => strokesOf(some).map((stroke) => "M" + stroke.map(([a, b]) => `${x + a * step} ${y + b * step}`).join("L")).join("");

function drawWord(node, code, step, wide = Infinity) {
  const cells = cellsOf(code), row = Math.max(1, Math.min(cells.length, wide));
  const w = (row * 3 - 1) * step, h = (Math.ceil(cells.length / row) * 3 - 1) * step;
  node.setAttribute("viewBox", `${-step / 4} ${-step / 4} ${w + step / 2} ${h + step / 2}`);
  node.setAttribute("stroke-width", step * 0.18);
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

function drawText(box, sentences, best, over = () => {}, press = () => {}, least = 1) {
  const width = box.clientWidth - parseFloat(getComputedStyle(box).paddingLeft) - parseFloat(getComputedStyle(box).paddingRight);
  const longest = Math.max(least, ...sentences.flat().map((c) => cellsOf(c).length));
  const wide = Math.max(longest, Math.floor(width / (3 * best)));
  const step = Math.min(best, width / (3 * wide));
  const [cells, rows] = setOut(sentences, wide);
  const page = svg("svg", { width, height: Math.max(1, rows * 3 * step), "stroke-width": step * 0.18 });
  for (const { s, w, code, row, at, long } of cells) {
    const group = svg("g", { "data-at": `${s} ${w}` });
    group.append(svg("rect", { x: at * 3 * step - step / 2, y: row * 3 * step - step / 2, width: long * 3 * step, height: 3 * step }));
    group.append(svg("path", { d: cellsOf(code).map((c, i) => pathOf(c, (at + i) * 3 * step, row * 3 * step, step)).join("") }));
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

// ---- One word, taken apart ----

const isCore = (w) => w.topic === "core";
const atomsOf = (code) => [...code].map((c) => names[parseInt(c, 16)]).join(" ");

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
  lattice.style.stroke = "#1b3a1f";
  lattice.style.strokeLinecap = "round";
  box.setAttribute("stroke-width", step * 0.18);
  box.replaceChildren(lattice, ...dots);
  let turn = 0;
  const light = () => {
    shown.forEach((s) => s.path.classList.remove("lit"));
    const { path, w } = shown[turn];
    path.classList.add("lit");
    if (!still) path.animate([{ strokeDasharray: `0 ${3 * step}` }, { strokeDasharray: `${3 * step} 0` }], { duration: 900, easing: "ease-out" });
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
  if (!text) return tell({ lines: [], made: [], unknown: [], lost: [], light: [], clash: [] });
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
  $("#state").textContent = glyphs ? `${glyphs} glyphs in ${result.lines.length} ${result.lines.length === 1 ? "sentence" : "sentences"}` : "Nothing to translate yet";
  $("#notes").replaceChildren(
    ...(result.made.length ? ["Made by rule: ", el("i", { textContent: result.made.join(", ") }), ". "] : []),
    ...(result.unknown.length ? ["Words it doesn’t know, left out: ", el("b", { textContent: result.unknown.join(", ") }), ". "] : []),
    ...(result.lost.length ? ["Didn’t fit in: ", el("b", { textContent: result.lost.join(", ") }), ". "] : []),
    ...(result.light.length ? ["Left out, because it says little: ", el("b", { textContent: result.light.join(", ") }), ". "] : []),
    ...(result.clash.length ? [el("b", { textContent: "This text contradicts itself, at the orange words." })] : []));
}

let wait;
$("#source").addEventListener("input", () => { clearTimeout(wait); wait = setTimeout(translate, 450); });
let sample = 0;
$("#sample").addEventListener("click", () => { $("#source").value = data.samples[++sample % data.samples.length][0]; translate(); });
$("#save").addEventListener("click", () => {
  const page = $("#page svg").cloneNode(true), pad = 24, w = +page.getAttribute("width") + 2 * pad, h = +page.getAttribute("height") + 2 * pad;
  page.querySelectorAll("rect").forEach((r) => r.remove());
  for (const [name, value] of Object.entries({ xmlns: "http://www.w3.org/2000/svg", viewBox: `${-pad} ${-pad} ${w} ${h}`, width: w, height: h, fill: "none", stroke: "#5dff62", "stroke-linejoin": "miter", "stroke-miterlimit": 4, style: "background:#000" })) page.setAttribute(name, value);
  const link = el("a", { href: URL.createObjectURL(new Blob([page.outerHTML], { type: "image/svg+xml" })), download: "latis.svg" });
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
});

// ---- Reading a glyph ----

const GIST = { x: "it", y: "the other", equal: "one is the other", distinct: "one isn’t the other", union: "the two are one", disjoint: "the two are apart", and: "both are so", or: "at least one is so", excess: "more of it than usual", deficit: "less of it than usual", successor: "what comes after it", predecessor: "what came before it", interior: "what is within it", exterior: "what is around it", potential: "the ways it could be", actual: "the way it is" };
const picked = { first: names.indexOf("interior"), second: names.indexOf("x") };
for (const side of ["first", "second"]) {
  data.atoms.forEach((_, i) => $(`#${side}`).append(el("div", { className: "pair" }, ...[i, 15 - i].map((n) => {
    const button = el("button", { type: "button", textContent: names[n] });
    button.dataset.n = n;
    button.addEventListener("click", () => { picked[side] = n; drawGlyph(); });
    return button;
  }))));
}
/** One line of a glyph as a shape with a width, cut where it meets the next line at a corner. */
function barOf(line, some, half) {
  const ends = [[line[0], line[1]], [line[2], line[3]]], sides = [[], []];
  const long = Math.hypot(line[2] - line[0], line[3] - line[1]), n = [-(line[3] - line[1]) / long, (line[2] - line[0]) / long];
  ends.forEach((p, i) => {
    const other = ends[1 - i], same = (a, b) => a[0] === b[0] && a[1] === b[1];
    const corner = strokesOf(some).find((s) => s.length === 3 && same(s[1], p) && (same(s[0], other) || same(s[2], other)));
    let cut = [n[0] * half, n[1] * half];
    if (corner) {
      const way = (q) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]); return [(q[0] - p[0]) / l, (q[1] - p[1]) / l]; };
      const d = way(other), e = way(same(corner[0], other) ? corner[2] : corner[0]), sum = [d[0] + e[0], d[1] + e[1]], size = Math.hypot(...sum);
      if (size > 1e-6) {
        const u = [sum[0] / size, sum[1] / size], k = half / Math.abs(d[0] * u[1] - d[1] * u[0]), turn = u[0] * n[0] + u[1] * n[1] > 0 ? k : -k;
        cut = [u[0] * turn, u[1] * turn];
      }
    }
    sides[0].push([p[0] + cut[0], p[1] + cut[1]]);
    sides[1].unshift([p[0] - cut[0], p[1] - cut[1]]);
  });
  return `M${[...sides[0], ...sides[1]].map((q) => q.join(" ")).join("L")}Z`;
}
function drawGlyph() {
  const { first, second } = picked, node = $("#glyph");
  node.setAttribute("viewBox", "-0.35 -0.35 2.7 2.7");
  const some = first.toString(16) + second.toString(16);
  const kind = ([a, b, c, d]) => (b === d ? "level" : a === c ? "up" : "slant");
  const lines = linesOf(some).sort((a, b) => ["slant", "up", "level"].indexOf(kind(a)) - ["slant", "up", "level"].indexOf(kind(b)));
  node.replaceChildren(
    ...[0, 1, 2].flatMap((x) => [0, 1, 2].map((y) => svg("circle", { cx: x, cy: y, r: 0.07 }))),
    ...lines.map((l) => svg("path", { class: kind(l), d: barOf(l, some, 0.065) })));
  node.setAttribute("aria-label", `The glyph for ${names[first]} ${names[second]}`);
  $("#reading").replaceChildren(el("b", { textContent: names[first] }), `, ${GIST[names[first]]}`, el("br"), el("b", { textContent: names[second] }), `, ${GIST[names[second]]}`);
  for (const side of ["first", "second"]) document.querySelectorAll(`#${side} button`).forEach((b) => b.setAttribute("aria-pressed", String(+b.dataset.n === picked[side])));
}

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

function drawTale() {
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

drawWord($("#logo"), entry.get("nothing").code.slice(0, 2), 10);
$("#count").textContent = words.length.toLocaleString("en");
$("#source").value = data.samples[0][0];
const drawAll = () => { drawField(); tell(now); drawTale(); };
drawGlyph();
search();
drawAll();
let width = innerWidth, resized;
addEventListener("resize", () => { if (innerWidth === width) return; width = innerWidth; clearTimeout(resized); resized = setTimeout(drawAll, 150); });
