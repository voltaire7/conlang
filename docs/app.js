const $ = (s) => document.querySelector(s);
const el = (tag, told = {}, ...inside) => { const node = Object.assign(document.createElement(tag), told); node.append(...inside); return node; };
const svg = (tag, told = {}, ...inside) => { const node = document.createElementNS("http://www.w3.org/2000/svg", tag); for (const [name, value] of Object.entries(told)) node.setAttribute(name, value); node.append(...inside); return node; };
const button = (text, press, told = {}) => { const node = el("button", { type: "button", textContent: text, ...told }); node.addEventListener("click", press); return node; };
const capital = (text) => text.slice(0, 1).toUpperCase() + text.slice(1);
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const wait_ = (ms) => new Promise((go) => setTimeout(go, still ? 0 : ms));
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.28.3/full/";

/** Which version of the site this is. All its files are asked for with it, so a browser never mixes old and new ones. */
const version = new URL(import.meta.url).search;
const data = await (await fetch(`data.json${version}`)).json();
const words = data.words.map(([name, others, code, topic, also = []]) => ({ name, others, code, topic, also }));
const entry = new Map(words.flatMap((w) => [w.name, ...w.others].map((n) => [n, w])));
words.forEach((w) => entry.set(w.name, w));
const byCode = new Map();

// ---- Signs ----

const SMALL = ["Grammar", "Links", "Numbers", "Signs of mathematics"];
/** Every shape that the rules allow: the name of its sign, its lines, its syllables, and what the lines say. */
const glyphOf = (key) => data.glyphs[key.charCodeAt(0) - 0x4e00];
const keyAt = new Map(data.glyphs.map(([, lines], i) => [lines, String.fromCharCode(0x4e00 + i)]));
const signs = new Map(data.signs.map(([name, kind, says, key]) => [name, { name, kind, says, key }]));
words.forEach((w) => { if (!byCode.has(w.code) || signs.has(w.name)) byCode.set(w.code, w); });
words.forEach((w) => w.also.forEach((code) => byCode.has(code) || byCode.set(code, w))); // the other ways to say it
/** How a sign is shown: "in>" as "in→", "in" as "←in", and "bite<", which is bite in the mirror, as "←bite". */
/** Names in a text: glyphs that are no word, and who they stand for. */
const called = new Map(Object.entries(data.called));
const written = (name) => ((signs.has(`${name}>`) || name.endsWith("<") ? "←" : "") + name.replace(/>$/, "→").replace(/<$/, "")).replace(/(?<=\w)-(?=\w)/g, " ");
const caption = (key) => [...glyphOf(key)[3]].map((c) => data.says[c.charCodeAt(0) - 0x100]).join(" ");
const kindOf = (key) => signs.get(glyphOf(key)[0])?.kind;
const labelOf = (key) => called.get(key) ?? (signs.has(glyphOf(key)[0]) || glyphOf(key)[0] ? written(glyphOf(key)[0]) : "no word");
const nameOf = (key) => { const name = glyphOf(key)[0]; return signs.has(name) ? written(name) : ""; };

const lineOf = (c) => data.lines[c.charCodeAt(0) - 97];
const letterOf = (line) => { const i = data.lines.findIndex((l) => l.join() === line.join() || l.join() === [line[2], line[3], line[0], line[1]].join()); return String.fromCharCode(97 + i); };
const movedTo = (move) => new Map(data.lines.map(([a, b, c, d], i) => [String.fromCharCode(97 + i), letterOf([...move(a, b), ...move(c, d)])]));
const MOVES = { mirror: movedTo((x, y) => [2 - x, y]), over: movedTo((x, y) => [x, 2 - y]), quarter: movedTo((x, y) => [2 - y, x]), back: movedTo((x, y) => [y, 2 - x]), half: movedTo((x, y) => [2 - x, 2 - y]) };
const moved = (key, how) => keyAt.get([...glyphOf(key)[1]].map((c) => MOVES[how].get(c)).sort().join(""));

// ---- The drawing of a glyph ----

const HALF = data.half; // half the width of a line
/** The edge of a glyph, as tools/glyphs.py draws it: even lines, ends cut straight across, and corners that come to a point. */
function edgeOf(lines) {
  const ways = new Map(), at = (p) => ways.get(p) ?? ways.set(p, []).get(p), spot = (p) => p.split(",").map(Number);
  for (const [a, b, c, d] of [...lines].map(lineOf)) { at(`${a},${b}`).push(`${c},${d}`); at(`${c},${d}`).push(`${a},${b}`); }
  const angle = (p, q) => { const [a, b] = spot(p), [c, d] = spot(q); return Math.atan2(d - b, c - a); };
  for (const [p, some] of ways) some.sort((q, r) => angle(p, q) - angle(p, r));
  const parts = [], used = new Set();
  for (const [first, some] of ways) for (const next of some) { // one walk around each piece
    if (used.has(first + next)) continue;
    const out = [];
    let p = first, q = next;
    while (!used.has(p + q)) {
      used.add(p + q);
      const there = ways.get(q), after = there.at(there.indexOf(p) - 1), a = angle(p, q), [dx, dy] = [Math.cos(a), Math.sin(a)], [x, y] = spot(q);
      if (after === p) {
        const far = Math.abs(dx * dy) > 0.1 ? 0.6 * HALF : HALF;
        for (const side of [1, -1]) out.push([x + dx * far - side * dy * HALF, y + dy * far + side * dx * HALF]);
      } else {
        const b = angle(q, after), [ex, ey] = [Math.cos(b), Math.sin(b)], turn = dx * ey - dy * ex, slip = Math.abs(turn) < 1e-9 ? 0 : ((dx * ex + dy * ey - 1) / turn) * HALF;
        out.push([x - dy * HALF + dx * slip, y + dx * HALF + dy * slip]);
      }
      [p, q] = [q, after];
    }
    if (out.length) parts.push(out);
  }
  return parts;
}
const edges = new Map();
const asPath = (parts, x, y, step) => parts.map((part) => `M${part.map(([a, b]) => `${(x + a * step).toFixed(2)} ${(y + b * step).toFixed(2)}`).join("L")}Z`).join("");
function ink(lines, x = 0, y = 0, step = 1) {
  if (!edges.has(lines)) edges.set(lines, edgeOf(lines));
  return asPath(edges.get(lines), x, y, step);
}
const pathOf = (key, x, y, step) => ink(glyphOf(key)[1], x, y, step);
/** A part of one line, from its start on. */
function stroke([a, b, c, d], part = 1) {
  const size = Math.hypot(c - a, d - b), [dx, dy] = [(c - a) / size, (d - b) / size], far = dx * dy ? 0.6 * HALF : HALF, end = size * part + far;
  return [[a - dx * far - dy * HALF, b - dy * far + dx * HALF], [a - dx * far + dy * HALF, b - dy * far - dx * HALF], [a + dx * end + dy * HALF, b + dy * end - dx * HALF], [a + dx * end - dy * HALF, b + dy * end + dx * HALF]];
}
/** The lines of a glyph, with those that go straight on joined into one. */
function strokesOf(lines) {
  const all = [...lines].map(lineOf).toSorted((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2] || a[3] - b[3]), done = new Set(), out = [];
  for (const [a, b, c, d] of all) {
    if (done.has([a, b, c, d].join())) continue;
    const next = [c, d, 2 * c - a, 2 * d - b];
    if (all.some((l) => l.join() === next.join())) { done.add(next.join()); out.push([a, b, next[2], next[3]]); } else out.push([a, b, c, d]);
  }
  return out;
}
/** Writes a glyph into a path, line by line. */
function writeInto(path, lines, time = 900) {
  const all = strokesOf(lines).toSorted((a, b) => a[1] - b[1] || a[0] - b[0]), whole = ink(lines);
  const mine = (path.writing = (path.writing ?? 0) + 1), start = performance.now();
  if (still) return path.setAttribute("d", whole);
  const frame = (now) => {
    if (path.writing !== mine) return;
    const done = Math.min(1, (now - start) / time) * all.length;
    path.setAttribute("d", asPath(all.flatMap((one, i) => { const part = Math.min(1, done - i); return part <= 0 ? [] : [stroke(one, 1 - (1 - part) ** 2)]; }), 0, 0, 1));
    if (done < all.length) requestAnimationFrame(frame); else path.setAttribute("d", whole);
  };
  requestAnimationFrame(frame);
}
function drawWord(node, code, step) {
  const cells = [...code], pad = step * 0.35, w = (cells.length * 3 - 1) * step + 2 * pad, h = 2 * step + 2 * pad;
  node.setAttribute("viewBox", `${-pad} ${-pad} ${w} ${h}`);
  node.replaceChildren(svg("path", { d: cells.map((c, i) => pathOf(c, i * 3 * step, 0, step)).join("") }));
  return [w, h];
}
const picture = (code, step) => { const node = svg("svg", { "aria-hidden": "true" }), [w, h] = drawWord(node, code, step); node.setAttribute("width", w); node.setAttribute("height", h); return node; };

// ---- Texts ----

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
  const style = getComputedStyle(box), width = box.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
  const wide = Math.max(6, Math.floor((width + best) / (3 * best))), step = Math.min(best, width / (3 * wide)), [cells, high] = setOut(rows, wide);
  const page = svg("svg", { width, height: Math.max(1, high * 3 * step) });
  for (const { s, i, row, at, glyph, own } of cells) {
    const x = at * 3 * step, y = row * 3 * step + step * 0.2;
    const cell = svg("g", { "data-at": `${s} ${i}` }, svg("rect", { x: x - step / 2, y: y - step / 2, width: 3 * step, height: 3 * step }), svg("path", { d: pathOf(glyph, x, y, step) }));
    cell.addEventListener("pointerenter", () => over(s, i, own));
    cell.addEventListener("pointerleave", () => over());
    cell.addEventListener("click", () => open(own));
    page.append(cell);
  }
  box.replaceChildren(page);
  return page;
}
/** For each glyph of a sentence, its sign, and the word it's a part of: "see far by> tool" is a telescope. */
function wordsIn(code) {
  const keys = [...code], out = [], edge = (k) => k < 0 || k >= keys.length || ["Grammar", "Links", undefined].includes(kindOf(keys[k]));
  while (out.length < keys.length) {
    const at = out.length, n = [8, 7, 6, 5, 4, 3, 2].find((n) => at + n <= keys.length && edge(at - 1) && edge(at + n) && byCode.has(code.slice(at, at + n))) ?? 1, w = byCode.get(code.slice(at, at + n));
    for (const key of keys.slice(at, at + n)) out.push({ w: n > 1 ? w : undefined, key, said: `${labelOf(key)}${n > 1 ? `, in ${w.name}` : ""}` });
  }
  return out;
}
/** Opens the entry of a word, or of a single glyph. */
const open = ({ w, key }) => show(w ?? wordOf(key));
/** A row of signs in words, as buttons. */
const spelled = (code) => [...code].map((key) => {
  const button = el("button", { type: "button", className: "word", textContent: labelOf(key) });
  button.addEventListener("click", () => open({ key }));
  return button;
});

/** A text with its words as buttons. */
const linked = (text, press) => text.split(/([A-Za-z][A-Za-z'-]*)/).map((part, i) => {
  if (i % 2 === 0 || !entry.has(part)) return part;
  const button = el("button", { type: "button", className: "word", textContent: part });
  button.addEventListener("click", () => press(entry.get(part), button));
  return button;
});

// ---- Sound ----

const slotOf = (sound) => sound.charCodeAt(0) - 0x100;
const syllable = (sound) => data.syllables[slotOf(sound)];

/** The syllables of a text, and the glyph that each one is in. */
const syllablesOf = (code) => [...code].flatMap((key, cell) => [...glyphOf(key)[2]].map((sound, i, all) => ({ sound, cell, first: i === 0, ends: i === all.length - 1 })));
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


// ---- The glyph at the top ----

$("#logo").setAttribute("viewBox", "-0.35 -0.35 2.7 2.7");
$("#logo").append(svg("path", { d: pathOf(signs.get("wolf").key, 0, 0, 1) }));
$("#guides").append(
  ...[0, 1, 2].flatMap((n) => [svg("path", { class: "line", d: `M-0.6 ${n}H2.6` }), svg("path", { class: "line", d: `M${n} -0.6V2.6` })]),
  ...[0, 1, 2].flatMap((x) => [0, 1, 2].map((y) => svg("circle", { cx: x, cy: y, r: 0.022 }))));
const bigPath = svg("path", {});
$("#big").append(bigPath);
let big = signs.get("wolf").key, busy = false, touched = false;
function sayBig() {
  const name = nameOf(big);
  $("#big-name").textContent = name || "no word for this";
  $("#big-name").classList.toggle("none", !name);
  $("#big-says").textContent = caption(big);
  $("#big").setAttribute("aria-label", name || "A glyph without a word");
}
async function turnBig(how) {
  if (busy) return;
  busy = true;
  const box = $("#turner"), next = moved(big, how), spin = { mirror: "rotateY", over: "rotateX" }[how];
  const move = (from, to, time, easing) => (still ? Promise.resolve() : box.animate([{ transform: from }, { transform: to }], { duration: time, easing, fill: "forwards" }).finished);
  if (spin) {
    await move(`${spin}(0deg)`, `${spin}(90deg)`, 330, "cubic-bezier(.5,0,.9,.6)");
    big = next;
    bigPath.setAttribute("d", pathOf(big, 0, 0, 1));
    sayBig();
    await move(`${spin}(-90deg)`, `${spin}(0deg)`, 420, "cubic-bezier(.1,.5,.3,1)");
  } else {
    await move("rotate(0deg)", "rotate(90deg)", 620, "cubic-bezier(.6,0,.2,1)");
    big = next;
    bigPath.setAttribute("d", pathOf(big, 0, 0, 1));
    sayBig();
  }
  box.getAnimations().forEach((a) => a.cancel());
  busy = false;
}
const STARTS = ["wolf", "give", "father", "hot", "heat", "less", "house"];
function startBig(name, time = 1100) { if (busy) return; big = signs.get(name).key; sayBig(); writeInto(bigPath, glyphOf(big)[1], time); }
$("#starts").append(...STARTS.map((name) => { const node = button("", () => { touched = true; startBig(name); }, { title: name }); node.setAttribute("aria-label", name); node.append(picture(signs.get(name).key, 9)); return node; }));
document.querySelectorAll("[data-turn]").forEach((node) => node.addEventListener("click", () => { touched = true; turnBig(node.dataset.turn); }));
addEventListener("keydown", (e) => {
  if (e.target.closest?.("input, textarea, select, dialog") || scrollY > innerHeight * 0.6 || e.metaKey || e.ctrlKey || e.altKey) return;
  const how = { ArrowLeft: "mirror", ArrowRight: "mirror", r: "quarter", R: "quarter" }[e.key];
  if (how) { touched = true; turnBig(how); }
});
startBig("wolf", 1500);
/** Until somebody touches it, it turns by itself. */
(async () => {
  await wait_(4200);
  for (const how of ["mirror", "over", "mirror", "over"]) {
    if (touched || still || scrollY > innerHeight * 0.6) return;
    await turnBig(how);
    await wait_(3000);
  }
})();

// ---- The four strokes ----

const seen = new IntersectionObserver((some) => some.forEach(({ isIntersecting, target }) => { if (isIntersecting) { seen.unobserve(target); target.dispatchEvent(new Event("seen")); } }), { threshold: 0.35 });
const whenSeen = (node, act) => { node.addEventListener("seen", act, { once: true }); seen.observe(node); };
for (const [line, name, more] of [
  [[0, 1, 2, 1], "goes on", "The left one is the right one, earlier. It’s still the same thing."],
  [[1, 0, 1, 2], "is in", "The lower one is in the upper one."],
  [[0, 2, 2, 0], "goes into", "The left one goes into the right one."],
  [[0, 0, 2, 2], "comes out of", "The right one comes out of the left one."],
]) {
  const path = svg("path", {}), node = el("figure", {}, svg("svg", { viewBox: "-0.4 -0.4 2.8 2.8", "aria-hidden": "true" }, ...[[line[0], line[1]], [line[2], line[3]]].map(([cx, cy]) => svg("circle", { cx, cy, r: 0.2 })), path), el("figcaption", {}, el("b", { textContent: name }), more));
  const write = () => { const start = performance.now(); const frame = (now) => { const part = still ? 1 : Math.min(1, (now - start) / 900); path.setAttribute("d", asPath([stroke(line, 1 - (1 - part) ** 3)], 0, 0, 1)); if (part < 1) requestAnimationFrame(frame); }; requestAnimationFrame(frame); };
  whenSeen(node, write);
  node.addEventListener("pointerenter", write);
  $("#four").append(node);
}

// ---- Four turns ----

// One glyph that turns as you read: who does it, what they do, and whom they do it to.
const TRIPLES = [["teacher", "teach", "student"], ["doctor", "heal", "sick"], ["king", "rule-over", "slave"], ["fire", "burn", "wood"], ["soldier", "fight", "enemy"], ["mouth", "tell", "ear"], ["pen", "write", "paper"]];
function showTriple(which) {
  const row = TRIPLES[which], keys = row.map((name) => signs.get(name).key);
  [...$("#triple-pick").children].forEach((node, i) => node.setAttribute("aria-pressed", String(i === which)));
  $("#triple").replaceChildren(...keys.map((key, i) => {
    const turning = svg("svg", { viewBox: "-0.4 -0.4 2.8 2.8", "aria-hidden": "true" }, svg("path", { d: pathOf(key, 0, 0, 1) }));
    if (i && !still) turning.animate([{ transform: "rotate(-90deg)", opacity: 0 }, { transform: "rotate(-90deg)", opacity: 1, offset: 0.25 }, { transform: "rotate(0)", opacity: 1 }], { duration: 1000, delay: 250 + (i - 1) * 900, fill: "backwards", easing: "cubic-bezier(.6, 0, .1, 1)" });
    const node = button("", () => show(wordOf(key)));
    node.append(turning, el("b", { textContent: written(row[i]) }));
    return node;
  }));
  $("#triple-says").textContent = `Something goes into the ${written(row[2])} and is in the ${written(row[0])}.`;
}
$("#triple-pick").append(...TRIPLES.map((row, i) => button(row.map(written).join(" "), () => showTriple(i))));
whenSeen($("#triple"), () => showTriple(0));

const WHEEL = ["give", "make", "take", "break"], wheelPath = svg("path", {});
$("#wheel-glyph").append(wheelPath);
wheelPath.setAttribute("d", pathOf(signs.get("give").key, 0, 0, 1));
let quarter = 0;
function turnWheel(to) {
  const steps = (to - (quarter % 4) + 4) % 4 || (to === quarter % 4 ? 0 : 4);
  quarter += steps;
  $("#wheel-glyph").style.transform = `rotate(${quarter * 90}deg)`;
  [...$("#wheel").querySelectorAll("button")].forEach((node, i) => node.setAttribute("aria-pressed", String(i === quarter % 4)));
  $("#wheel-says").textContent = caption(signs.get(WHEEL[quarter % 4]).key);
}
WHEEL.forEach((name, i) => $("#wheel").append(button(name, () => { spinning = false; turnWheel(i); }, { className: `at${i}` })));
let spinning = true;
turnWheel(0);
whenSeen($("#wheel"), async () => { while (spinning && !still) { await wait_(2600); if (spinning) turnWheel((quarter + 1) % 4); if (quarter > 7) break; } });

const pages = [data.texts["A page that turns"], data.texts["The page, turned"]];
let turns = 0;
$("#leaf").append(svg("path", { d: pages[0].flatMap(([, [code]], row) => [...code].map((key, i) => pathOf(key, i * 3, row * 3, 1))).join("") }));
function drawPage() {
  const now = pages[turns % 2];
  $("#leaf-says").replaceChildren(...now.map(([english, [code]]) => el("li", {}, english, el("small", {}, ...spelled(code).flatMap((some, i) => (i ? [" ", some] : [some]))))));
  $("#leaf").parentNode.style.transform = `rotate(${turns * 180 + (turns % 2 ? 1.5 : -1.5)}deg)`;
  $("#turn").textContent = turns % 2 ? "Turn it back" : "Turn the page";
}
$("#turn").addEventListener("click", () => { turns++; drawPage(); });

// ---- The thread ----

/** The way through a glyph, from the middle of its left side to the middle of its right side. */
function wayThrough(key) {
  const some = [...glyphOf(key)[1]].map(lineOf), ways = [["0,1"]];
  while (ways.length) {
    const way = ways.shift(), here = way.at(-1);
    if (here === "2,1") return way.map((p) => p.split(",").map(Number));
    for (const [a, b, c, d] of some) for (const [p, q] of [[`${a},${b}`, `${c},${d}`], [`${c},${d}`, `${a},${b}`]]) if (p === here && !way.includes(q)) ways.push([...way, q]);
  }
  return null;
}
const THREADS = ["dog eat meat", "child man old dead", "mother wolf", "fire burn wood", "I have mother", "woman fear dog bite man"];
let threading = 0;
function showThread(which) {
  const names = THREADS[which].split(" "), code = names.map((n) => signs.get(n).key).join(""), mine = ++threading, box = $("#strip");
  box.setAttribute("viewBox", `-0.8 -0.7 ${names.length * 3 + 0.6} 3.9`);
  box.setAttribute("aria-label", names.join(" "));
  const points = [...code].flatMap((key, i) => wayThrough(key).map(([x, y]) => [x + i * 3, y])), d = `M${points.map((p) => p.join(" ")).join("L")}`;
  const line = svg("path", { class: "way", d, pathLength: 1 }), dot = svg("circle", { class: "dot", r: 0.13 });
  box.replaceChildren(svg("path", { d: [...code].map((key, i) => pathOf(key, i * 3, 0, 1)).join("") }), line, dot, ...names.map((name, i) => { const text = svg("text", { x: i * 3 + 1, y: 2.85, "text-anchor": "middle" }); text.textContent = name; return text; }));
  $("#strip-says").textContent = (data.told[THREADS[which]] ?? []).join(" ");
  [...$("#threads").children].forEach((node, i) => node.setAttribute("aria-pressed", String(i === which)));
  const length = line.getTotalLength(), start = performance.now();
  const frame = (now) => {
    if (threading !== mine || !box.isConnected) return;
    const part = still ? 1 : Math.min(1, ((now - start) % (length * 420 + 900)) / (length * 420)), at = line.getPointAtLength(part * length);
    dot.setAttribute("cx", at.x); dot.setAttribute("cy", at.y);
    if (!still) requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
}
$("#threads").append(...THREADS.map((text, i) => button(text, () => showThread(i))));
whenSeen($("#thread"), () => showThread(0));

// ---- What a glyph says ----

const wordButton = (name, key) => button(written(name), () => load(key), { className: "word" });
/** The words whose lines a glyph contains: it says them too, and more. */
function inside(key) {
  const lines = glyphOf(key)[1], has = (s) => [...glyphOf(s.key)[1]].every((c) => lines.includes(c));
  const some = [...signs.values()].filter((s) => s.key !== key && !SMALL.includes(s.kind) && has(s)), largest = some.filter((s) => !some.some((o) => o !== s && [...glyphOf(s.key)[1]].every((c) => glyphOf(o.key)[1].includes(c))));
  return largest.length ? [el("p", {}, "Inside it: ", ...largest.slice(0, 5).flatMap((s, i) => [i ? ", " : "", wordButton(s.name, s.key)]), ".")] : [];
}
/** The four ways to turn a glyph, drawn small. */
function around(key, go = load) {
  return [["Mirror", "mirror"], ["Upside down", "over"], ["Both", "half"], ["Quarter turn", "quarter"]].map(([title, how]) => {
    const other = moved(key, how), node = button("", () => go(other));
    node.append(picture(other, 14), el("span", {}, title, el("b", { textContent: other === key ? "the same" : nameOf(other) || "no word" })));
    return node;
  });
}

// ---- One word, taken apart ----

/** The word for one glyph, or the glyph alone if it has none. */
const wordOf = (key) => byCode.get(key) ?? { name: called.get(key) ?? (nameOf(key) || "no word for this"), others: [], also: [], code: key };
let trail = []; // the entries that led to this one
function show(w, back = false) {
  if (!$("#entry").open) trail = [];
  if (!back) trail.push(w);
  $("#entry-back").hidden = trail.length < 2;
  const single = w.code.length === 1, [width, height] = drawWord($("#entry-glyphs"), w.code, single ? 60 : Math.min(30, 170 / w.code.length + 8));
  Object.assign($("#entry-glyphs").style, { width: `${width}px`, aspectRatio: `${width} / ${height}` });
  $("#entry-name").textContent = w.name;
  $("#entry-others").textContent = w.others.length ? `also ${w.others.join(", ")}` : "";
  hush();
  const said = syllablesOf(w.code).map(({ sound }) => el("span", { textContent: syllable(sound) })), listen = el("button", { type: "button", className: "listen", textContent: "Listen" });
  listen.addEventListener("click", () => speak(listen, [w.code], (now) => said.forEach((span, i) => span.classList.toggle("now", i === now?.i))));
  $("#entry-sound").replaceChildren(listen, el("i", {}, ...said.flatMap((span, i) => (i ? ["\u00ad", span] : [span]))));
  $("#entry-means").replaceChildren(...(single ? [el("p", { className: "gist", textContent: caption(w.code) }), el("div", { className: "around" }, ...around(w.code, (key) => show(wordOf(key))))] : [el("p", { className: "gist" }, ...spelled(w.code).flatMap((some, i) => (i ? [" ", some] : [some])))]), ...(w.also ?? []).map((code) => {
    const node = svg("svg", { "aria-hidden": "true" }), [wide, high] = drawWord(node, code, 9);
    Object.assign(node.style, { width: `${wide}px`, height: `${high}px` });
    return el("div", { className: "also" }, node, el("p", {}, "or ", ...spelled(code).flatMap((some, i) => (i ? [" ", some] : [some]))));
  }));
  $("#entry-pad").hidden = !single;
  $("#entry-pad").onclick = () => { $("#entry").close(); load(w.code); };
  const more = single ? words.filter((o) => o.code.length > 1 && o.code.includes(w.code)) : [], listed = (some) => some.slice(0, 24).flatMap((o, i) => [i ? ", " : "", ...linked(o.name, (one) => show(one))]).concat(some.length > 24 ? " …" : "");
  $("#entry-inside").replaceChildren(...(more.length ? [`Part of ${more.length} longer ${more.length === 1 ? "word" : "words"}: `, ...listed(more)] : []));
  if (!$("#entry").open) $("#entry").showModal();
  $("#entry").scrollTop = 0;
}
$("#entry").addEventListener("click", (e) => e.target === $("#entry") && $("#entry").close());
$("#entry").addEventListener("close", () => hush());
$("#entry-back").addEventListener("click", () => { trail.pop(); show(trail.at(-1), true); });

/** Which rules a row of lines breaks, and what that means. */
function wrongWith(lines) {
  const some = [...lines].map(lineOf), points = new Map(), out = [];
  for (const [a, b, c, d] of some) for (const [p, x, y] of [[`${a}${b}`, c - a, d - b], [`${c}${d}`, a - c, b - d]]) points.set(p, [...(points.get(p) ?? []), Math.atan2(y, x)]);
  const has = (i, n) => [...points.keys()].some((p) => p[i] === String(n));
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

// ---- The pad ----

let drawnLines = new Set(glyphOf(signs.get("house").key)[1]);
const load = (key) => { drawnLines = new Set(glyphOf(key)[1]); drawPad(); if (!$("#entry").open) $("#draw").scrollIntoView({ behavior: still ? "auto" : "smooth" }); };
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
    ...[0, 1, 2].flatMap((x) => [0, 1, 2].map((y) => svg("circle", { cx: x, cy: y, r: 0.035 }))),
    svg("path", { class: key ? "whole" : "loose", d: ink(lines, 0, 0, 1) }));
  const sign = key && signs.get(glyphOf(key)[0]), box = $("#means");
  if (!key) {
    const why = lines ? wrongWith(lines) : ["tap the lines, or draw from point to point"];
    box.replaceChildren(el("h3", { textContent: "Not a glyph yet" }), el("p", { textContent: `${capital(why.join(", and "))}.` }));
  } else {
    box.replaceChildren(el("h3", { className: sign ? "" : "alien", textContent: sign ? written(sign.name) : "Something without a word" }), el("p", { className: "gist", textContent: caption(key) }), ...(sign?.says ? [el("p", { textContent: `In a sentence: ${sign.says}.` })] : []), ...inside(key));
  }
  $("#around").replaceChildren(...(key ? around(key) : []));
  if (playing?.button === $("#say")) hush();
  $("#say").hidden = !key;
  if (key) $("#say").textContent = `Say “${[...glyphOf(key)[2]].map(syllable).join("")}”`;
  node.setAttribute("aria-label", key ? (sign ? written(sign.name) : "A glyph without a word") : "An unfinished glyph");
}
let from;
const spotOf = (e) => { const box = $("#pad").getBoundingClientRect(); return [((e.clientX - box.left) / box.width) * 2.9 - 0.45, ((e.clientY - box.top) / box.height) * 2.9 - 0.45]; };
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
$("#any").addEventListener("click", () => { drawnLines = new Set(data.glyphs[Math.floor(Math.random() * data.glyphs.length)][1]); drawPad(); });
$("#clear").addEventListener("click", () => { drawnLines = new Set(); drawPad(); });
$("#say").addEventListener("click", () => speak($("#say"), [keyAt.get([...drawnLines].sort().join(""))]));
$(".catalogue").addEventListener("toggle", () => {
  if ($("#signs").children.length) return;
  for (const kind of new Set(data.signs.map(([, kind]) => kind))) {
    const some = [...signs.values()].filter((sign) => sign.kind === kind);
    $("#signs").append(el("h3", { textContent: kind }), el("div", { className: "family" }, ...some.map(({ name, says, key }) => { const node = button("", () => load(key), { title: says || caption(key) }); node.append(picture(key, 11), el("span", { textContent: written(name) })); return node; })));
  }
});

// ---- The translator ----

const known = new Map(data.samples.flatMap(([text, short, exact]) => [[`false ${text}`, short], [`true ${text}`, exact]]));
let now = data.samples[0][1], python, asked = 0, exact = false;

async function wake() {
  $("#state").textContent = "Loading the translator. The first time takes a few seconds.";
  const { loadPyodide } = await import(`${PYODIDE}pyodide.mjs`);
  const run = await loadPyodide({ indexURL: PYODIDE });
  run.unpackArchive(await (await fetch(`latis.zip${version}`)).arrayBuffer(), "zip");
  run.runPython("import json, sys\nsys.path.insert(0, 'tools')\nimport website\n");
  return run.runPython("lambda text, exact: json.dumps(website.translated(text, exact))");
}

async function translate() {
  const text = $("#source").value.trim(), mine = ++asked, key = `${exact} ${text}`;
  if (!text) return tell({ lines: [], names: [], made: [], unknown: [], doubts: [], sums: [], grammar: [], clash: [] });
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

/** What the lines of a sentence say, as small print. */
const small = (says) => (says?.length ? [el("small", { textContent: says.join(" ") })] : []);
function tell(result) {
  if (playing?.button === $("#listen")) hush();
  now = result;
  result.names.forEach(([name, key]) => called.set(key, name));
  const rows = result.lines.flatMap(([, some]) => some), marks = [];
  const over = (s, i, own) => {
    document.querySelectorAll("#write .on").forEach((n) => n.classList.remove("on"));
    $("#spot").textContent = s === undefined ? "" : (own ?? wordsIn(rows[s])[i]).said;
    if (s === undefined) return;
    $(`#page [data-at="${s} ${i}"]`)?.classList.add("on");
    marks[s]?.[i]?.classList.add("on");
  };
  drawText($("#page"), rows, rows.join("").length < 14 ? 17 : 12, over);
  $("#gloss").replaceChildren(...result.lines.filter(([, some]) => some.length).map(([english, some, says]) => el("li", {}, el("span", { textContent: english }), el("div", {}, ...some.map((code) => {
    const s = marks.length, names = spelled(code);
    marks.push(names);
    names.forEach((word, i) => { word.addEventListener("pointerenter", () => over(s, i)); word.addEventListener("pointerleave", () => over()); });
    return el("p", {}, ...names.flatMap((word, i) => (i ? [" ", word] : [word])));
  }), ...small(says)))));
  const glyphs = rows.join("").length;
  $("#listen").hidden = !glyphs;
  $("#state").textContent = glyphs ? `${glyphs} ${glyphs === 1 ? "glyph" : "glyphs"} in ${rows.length} ${rows.length === 1 ? "sentence" : "sentences"}` : "";
  $("#notes").replaceChildren(
    ...result.grammar.map((error) => el("p", { className: "error" }, el("b", { textContent: "Grammar: " }), error)),
    ...result.clash.map((error) => el("p", { className: "error" }, el("b", { textContent: "Contradiction: " }), error)),
    ...result.sums.map(([english, above, below, note]) => el("div", { className: "sum" }, lawOf(above, below, 11), el("p", {}, el("b", { textContent: `${english} ` }), note))),
    ...(result.names.length ? [el("p", {}, "Names get a glyph without a word that sounds like them: ", ...result.names.flatMap(([name, , sound], i) => [i ? ", " : "", el("b", { textContent: name }), ` (${sound})`]), ".")] : []),
    ...(result.made.length ? [el("p", { textContent: `Made by rule: ${result.made.join(", ")}.` })] : []),
    ...(result.unknown.length ? [el("p", {}, "Words it doesn’t know, left out: ", el("b", { textContent: result.unknown.join(", ") }), ".")] : []),
    ...((result.doubts ?? []).length ? [el("p", {}, "Not sure about:"), el("ul", {}, ...result.doubts.map(([english, why]) => el("li", {}, el("b", { textContent: english }), ` ${why}.`)))] : []));
}

let wait;
$("#source").addEventListener("input", () => { clearTimeout(wait); wait = setTimeout(translate, 450); });
let sample = 0;
$("#sample").addEventListener("click", () => { $("#source").value = data.samples[++sample % data.samples.length][0]; translate(); });
$("#exact").addEventListener("click", () => { exact = !exact; $("#exact").setAttribute("aria-pressed", String(exact)); translate(); });
$("#listen").addEventListener("click", () => speak($("#listen"), now.lines.flatMap(([, some]) => some), (here) => {
  follow($("#page"), here);
  $("#spot").textContent = here ? `${labelOf(now.lines.flatMap(([, some]) => some)[here.s][here.cell])}: ${syllable(here.sound)}` : "";
}));
$("#save").addEventListener("click", () => {
  const page = $("#page svg").cloneNode(true), pad = 24, w = +page.getAttribute("width") + 2 * pad, h = +page.getAttribute("height") + 2 * pad;
  page.querySelectorAll("rect").forEach((r) => r.remove());
  for (const [name, value] of Object.entries({ xmlns: "http://www.w3.org/2000/svg", viewBox: `${-pad} ${-pad} ${w} ${h}`, width: w, height: h, fill: "#7dff8a", style: "background:#0b0d0b" })) page.setAttribute(name, value);
  const link = el("a", { href: URL.createObjectURL(new Blob([page.outerHTML], { type: "image/svg+xml" })), download: "latis.svg" });
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
});


// ---- Laws and proofs ----

/** A law: what stands below follows from what stands above. Each side is a list of rows, with an empty cell between them. */
function lawOf(above, below, step) {
  const rows = [above, below].map((side) => side.flatMap((row, i) => (i ? [null, ...row] : [...row]))), wide = Math.max(1, ...rows.map((row) => row.length)), width = (wide * 3 - 0.2) * step, height = 5.8 * step;
  return svg("svg", { class: "law", width, height, viewBox: `${-step * 0.4} ${-step * 0.4} ${width} ${height}` }, svg("path", { d: rows.flatMap((row, y) => row.map((key, x) => (key ? pathOf(key, x * 3 * step, y * 3 * step, step) : ""))).join("") }));
}
const proofs = Object.entries(data.sums);
let running = 0;
async function showSum(which) {
  const [name, rows] = proofs[which], mine = ++running, step = 9, box = $("#sum-proof"), wide = Math.max(...rows.map((row) => row.length));
  [...$("#sum-pick").children].forEach((node, i) => node.setAttribute("aria-pressed", String(i === which)));
  $("#sum-says").textContent = `${name === "a machine" ? "A machine with three states writes six ones and stops" : name}, in ${rows.length - 1} ${rows.length === 2 ? "step" : "steps"}. The marked glyphs are what changed, and every step uses one axiom.`;
  $("#again").onclick = () => showSum(which);
  const page = svg("svg", { width: wide * 3 * step + step, height: rows.length * 3.4 * step + step, viewBox: `${-step / 2} ${-step / 2} ${wide * 3 * step + step} ${rows.length * 3.4 * step + step}` });
  box.replaceChildren(page);
  for (const [y, row] of rows.entries()) {
    if (running !== mine) return;
    const last = rows[y - 1] ?? row;
    let from = 0, to = 0;
    while (from < Math.min(row.length, last.length) && row[from] === last[from]) from++;
    while (to < Math.min(row.length, last.length) - from && row.at(-1 - to) === last.at(-1 - to)) to++;
    page.append(...[...row].map((key, x) => svg("path", { class: y && x >= from && x < row.length - to ? "new" : "", d: pathOf(key, x * 3 * step, y * 3.4 * step, step) })));
    if (y * 3.4 * step > box.clientHeight - 60) box.scrollTop = box.scrollHeight;
    await wait_(Math.min(420, 3600 / rows.length));
  }
}
$("#sum-pick").append(...proofs.map(([name], i) => button(name, () => showSum(i))));
whenSeen($("#proofs .proof"), () => showSum(3));
$("#theorems").append(...data.theorems.map(([name, above, below, steps]) => el("figure", {}, lawOf(above, below, 11), el("figcaption", {}, el("b", { textContent: name }), `${steps} ${steps === 1 ? "step" : "steps"}`))));

// ---- Time ----

const flipRow = (row) => [...row].reverse().map((key) => moved(key, "mirror")).join("");
const CLOCK = [["one and one", "Something goes in, and something goes in: that’s two.", "Two come out, one after the other."], ["nothing comes from nothing", "What comes out of it was in it before.", "What goes into it is in it afterwards."], ["heat goes to the colder one", "Heat goes from the hotter one to the colder one.", "Heat would go from the colder one to the hotter one."]];
let backwards = false;
function drawClock() {
  $("#clock").replaceChildren(...CLOCK.map(([name, says, turned]) => {
    const [, , above, below, forwards] = data.axioms.find((one) => one[1] === name), rows = backwards ? [above.map(flipRow), below.map(flipRow)] : [above, below], never = backwards && forwards;
    return el("figure", { className: never ? "never" : "" }, lawOf(...rows, 21), el("figcaption", {}, el("b", { textContent: never ? "Never" : "Holds" }), backwards ? turned : says));
  }));
  $("#backwards").setAttribute("aria-pressed", String(backwards));
  $("#backwards").textContent = backwards ? "Run it forwards" : "Run it backwards";
}
$("#backwards").addEventListener("click", () => { backwards = !backwards; $("#clock").animate?.([{ transform: "rotateY(0)" }, { transform: "rotateY(90deg)" }], { duration: still ? 0 : 260, easing: "ease-in" }).finished.then(() => { drawClock(); $("#clock").animate([{ transform: "rotateY(-90deg)" }, { transform: "rotateY(0)" }], { duration: still ? 0 : 320, easing: "ease-out" }); }); });
for (const group of new Set(data.axioms.map(([title]) => title))) {
  const some = data.axioms.filter(([title]) => title === group);
  $("#axioms").append(el("details", {}, el("summary", {}, group, el("span", { textContent: some.length })), el("div", { className: "laws" }, ...some.map(([, name, above, below, forwards]) => el("figure", {}, lawOf(above, below, 9), el("figcaption", { textContent: forwards ? `${name} (only forwards)` : name }))))));
}

// ---- The dictionary ----

$("#topic").append(el("option", { value: "", textContent: "All topics" }), ...[...new Set(words.map((w) => w.topic))].map((value) => el("option", { value, textContent: value })));
let found = [], shown = 0;
function more() {
  const some = found.slice(shown, shown + 48);
  shown += some.length;
  $("#grid").append(...some.map((w) => {
    const glyphs = svg("svg", { "aria-hidden": "true", preserveAspectRatio: "xMinYMid meet" });
    drawWord(glyphs, w.code, 14);
    const card = el("button", { type: "button", className: "card" }, glyphs, el("b", { textContent: w.name }), el("span", { className: "says", textContent: w.code.length > 1 ? [...w.code].map((key) => written(glyphOf(key)[0])).join(" ") : caption(w.code) }));
    card.addEventListener("click", () => show(w));
    return card;
  }));
  $("#more").hidden = shown >= found.length;
}
function search() {
  const q = $("#search").value.trim().toLowerCase(), topic = $("#topic").value;
  const rank = (w) => (w.name.toLowerCase() === q ? 0 : w.others.some((o) => o.toLowerCase() === q) ? 1 : w.name.toLowerCase().startsWith(q) ? 2 : w.name.toLowerCase().includes(q) || w.others.some((o) => o.includes(q)) ? 3 : w.code.length > 1 && [...w.code].some((key) => glyphOf(key)[0] === q) ? 4 : 9);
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

// ---- Stories ----

const STORIES = ["The house by the sea", "The machine in the house"];
let story = 0;
function drawTale() {
  const lines = data.texts[STORIES[story]];
  $("#tale").replaceChildren(...lines.map(([english, [code], says]) => {
    const text = el("div", { className: "glyphs" }), node = el("article", {}, text, el("div", {}, el("h3", { textContent: english }), el("p", {}, ...spelled(code).flatMap((some, i) => (i ? [" ", some] : [some]))), ...small(says)));
    return node;
  }));
  lines.forEach(([, rows], n) => {
    const article = $("#tale").children[n], names = article.querySelectorAll("p button");
    const over = (s, i) => { article.querySelectorAll(".on").forEach((some) => some.classList.remove("on")); if (s !== undefined) { article.querySelector(`[data-at="0 ${i}"]`).classList.add("on"); names[i].classList.add("on"); } };
    names.forEach((name, i) => { name.addEventListener("pointerenter", () => over(0, i)); name.addEventListener("pointerleave", () => over()); });
    drawText(article.firstChild, rows, 15, over);
  });
  [...$("#story-pick").children].forEach((node, i) => node.setAttribute("aria-pressed", String(i === story)));
}
$("#story-pick").append(...STORIES.map((name, i) => button(name, () => { story = i; if (playing?.button === $("#tell")) hush(); drawTale(); })));
$("#tell").addEventListener("click", () => {
  let told;
  speak($("#tell"), data.texts[STORIES[story]].map(([, [code]]) => code), (here) => {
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

// ---- Start ----

$("#theme").addEventListener("click", () => {
  const root = document.documentElement, paper = root.dataset.theme !== "paper";
  root.dataset.theme = paper ? "paper" : "";
  $("meta[name=theme-color]").content = paper ? "#f3efe4" : "#0b0d0b";
  try { localStorage.latisTheme = root.dataset.theme; } catch {}
});
$("#count").textContent = words.length.toLocaleString("en");
for (const name of ["wolf", "mother"]) $(`#${name}`).append(el("i", { textContent: [...glyphOf(signs.get(name).key)[2]].map(syllable).join("") }));
$("#source").value = data.samples[0][0];
const drawAll = () => { tell(now); if (playing?.button === $("#tell")) hush(); drawTale(); };
drawPage();
drawPad();
drawClock();
search();
drawAll();
let width = innerWidth, resized;
addEventListener("resize", () => { if (innerWidth === width) return; width = innerWidth; clearTimeout(resized); resized = setTimeout(drawAll, 150); });
