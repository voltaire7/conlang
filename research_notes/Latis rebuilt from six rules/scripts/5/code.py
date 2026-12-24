"""Codes ideas with pairs of basic meanings, in separate headless model runs that can't see each other.
usage: code.py SET PASS MODEL [CHUNK]"""
import json, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from ideas import IDEAS, HOLD
from sets import SETS
HERE = Path(__file__).parent
SYS = """You describe ideas for a cold language. It describes the world as if no human were watching: nothing is good or bad in itself, a person is a process that keeps itself going for a while, death is only that process falling apart, wanting is only a gap that pulls. Every word is a noun, and names a thing and a happening alike (move = movement). You answer only with the lines asked for."""
def prompt(set_, chunk, rng):
    axes = list(SETS[set_].items()); rng.shuffle(axes)
    out = ["These are pairs of basic meanings. The two of a pair are opposites.\n"]
    for (p, q), (gp, gq) in axes:
        if rng.random() < .5: p, q, gp, gq = q, p, gq, gp
        out.append(f"- {p}: {gp}  |  {q}: {gq}")
    out.append("""
For each idea below, go through all pairs. Take a meaning if it says something true and typical about what the idea is or does, coldly seen. Take at most one of a pair. Leave a pair out if neither fits, or both equally. Put the most telling meaning first and the others after it, in order.

Write one line for each idea, and nothing else:
idea: meaning meaning meaning

Ideas:""")
    return "\n".join(out + chunk)
def ask(model, text, system=SYS, tries=3):
    for _ in range(tries):
        r = subprocess.run(["claude", "-p", "--model", model, "--tools", "", "--system-prompt", system, "--output-format", "json", "--no-session-persistence", "--setting-sources", ""],
                           input=text, capture_output=True, text=True, cwd=HERE / "empty", timeout=580)
        try:
            d = json.loads(r.stdout)
            if not d.get("is_error"): return d["result"], d["total_cost_usd"]
        except Exception: pass
        print("retry", r.stdout[:200], r.stderr[:200], file=sys.stderr)
    raise SystemExit("failed")
def code(set_, pass_, model, size=44):
    held = pass_.startswith('h'); LIST = HOLD if held else IDEAS
    f = HERE / f"out/{set_}-{pass_}.json"
    if f.exists(): return json.loads(f.read_text())
    rng = random.Random(f"{set_}{pass_}"); ideas = LIST[:]; rng.shuffle(ideas)
    chunks = [ideas[i:i + size] for i in range(0, len(ideas), size)]
    texts = [prompt(set_, c, rng) for c in chunks]
    names = {n: (i, s) for i, pair in enumerate(SETS[set_]) for n, s in zip(pair, (1, -1))}
    with ThreadPoolExecutor(4) as ex: got = list(ex.map(lambda t: ask(model, t), texts))
    codes, bad, spent = {}, [], 0
    todo = list(zip(chunks, got)); again = 0
    while todo:
        c, (text, cost) = todo.pop(0); spent += cost
        for line in text.splitlines():
            if ":" not in line: continue
            w, m = line.split(":", 1); w = w.strip(" -*").lower()
            hit = next((i for i in c if i.lower() == w), None)
            if not hit: bad.append(line); continue
            ms = re.findall(r"[a-z]+", m.lower()); seen = []; pairs = set()
            for x in ms:
                if x not in names: bad.append(line); continue
                if names[x][0] not in pairs: seen.append(x); pairs.add(names[x][0])
            codes[hit] = seen
        lost = [i for i in c if i not in codes]
        if lost and again < 6: again += 1; todo.append((lost, ask(model, prompt(set_, lost, rng))))
    miss = [i for i in LIST if i not in codes]
    d = {"set": set_, "pass": pass_, "model": model, "cost": spent, "missing": miss, "bad": bad, "codes": codes}
    (HERE / "out").mkdir(exist_ok=True); f.write_text(json.dumps(d, indent=1)); 
    print(set_, pass_, "cost %.2f" % d["cost"], "missing", miss, "bad", bad[:5], flush=True)
    return d
if __name__ == "__main__": code(*sys.argv[1:4])
