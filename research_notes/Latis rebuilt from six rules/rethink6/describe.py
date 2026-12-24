import json, random, re, sys
from concurrent.futures import ThreadPoolExecutor
from core import *; from ask import ask,O,S
SYSTEM="You describe ideas for a cold, spare written language. It looks at the world as if no human were watching: nothing is good or bad in itself, and a feeling is only something that happens in a body. Every word names a thing and a happening alike. You answer only with the lines asked for."
def prompt(sy,ideas):
    return f"""In this language a word is one glyph, made of a few lines. This is how a glyph gets its meaning:

{sy.table}

Decide what the glyph of each idea below should say, so that a stranger who knows only the text above, and sees only the glyph, could tell which idea it is. A glyph has room for 3 to 8 lines. Say what is true of the idea and sets it apart from other ideas. For each idea give:
- main: 2 to 5 statements that the stranger needs most, the most telling one first
- also: up to 5 more that are true and typical
- not: up to 5 that would be wrong or mislead

{sy.syntax}

Write one line for each idea and nothing else, like this, with statements separated by semicolons:
idea | main: ...; ... | also: ...; ... | not: ...; ...

Ideas:
"""+'\n'.join(ideas)
def parse(text,ideas):
    out={}
    for l in text.splitlines():
        m=re.match(r'\W*([\w-]+)\W*\|\s*main:([^|]*)(?:\|\s*also:([^|]*))?(?:\|\s*not:(.*))?$',l.strip(),re.I)
        if m and m[1].lower() in ideas:
            f=lambda s:[] if not s else [x for x in (re.sub(r'\s+',' ',re.sub(r'\(.*?\)|["“”*`]','',y)).replace('→','>').strip(' .').lower() for y in s.split(';')) if x and x not in('-','none','–','—')]
            out[m[1].lower()]=dict(main=f(m[2]),also=f(m[3]),**{'not':f(m[4])})
    return out
def describe(sy,label,model,ideas,seed):
    l=ideas[:]; random.Random(seed).shuffle(l)
    d=parse(ask(label,model,prompt(sy,l),SYSTEM),set(l)); miss=[i for i in l if i not in d]
    if miss: print(label,'missing',miss)
    return d
if __name__=='__main__':   # design ideas, for the layout search only
    sys.path.append('../rethink5')
    import os
    test={x['idea'] for x in json.load(open('ideas.json'))}|{c for x in json.load(open('ideas.json')) for c in x['choices']}
    cod=json.load(open('../rethink5/out/r4-a.json'))['codes']|json.load(open('../rethink5/out/r4-ha.json'))['codes']
    pool=sorted(w for w in cod if w.lower() not in test and w.isalpha() and len(w)>2); des=[w.lower() for w in random.Random(1).sample(pool,100)]
    json.dump(des,open('design.json','w')); dummy=dict(zip(MARKS,STR)); fd=dict(zip(FACTS,LINES))
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda s:describe(s,'design-'+s.key,O,des,1),[Pairs(dummy),Turn(dummy),Facts(fd)]))
