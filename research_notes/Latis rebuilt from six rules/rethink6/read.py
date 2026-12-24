import json, random, re, sys
from concurrent.futures import ThreadPoolExecutor
from build import SY,K,ITEMS,IDEAS; from core import *; from ask import ask,O,S; from draw import sheet
GL_=json.load(open('glyphs.json')); IT={x['idea']:x for x in ITEMS}
SYSTEM='You read glyphs of a cold, spare written language that you have never seen before. You know nothing about it but what you are told. You answer only with the lines asked for.'
HEAD="""In this language a word is one glyph, made of 3 to 8 lines. This is how a glyph gets its meaning:

{table}

Every word names a thing and a happening alike, coldly seen, as if no human were watching. What a glyph says is only a rough outline of the idea."""
IMG="""
The pictures show {n} numbered glyphs. Each glyph lies on a grid of 3 by 3 points, which isn't drawn. It always touches all four sides of its grid. The points are numbered like this, top row first: 1 2 3 / 4 5 6 / 7 8 9. Every line joins two neighbouring points, so 1-2 is the left half of the top side, 2-5 goes from the middle of the top side down to the centre, and 5-9 goes from the centre to the bottom right corner. A long straight stroke is two lines."""
def words(sy,k,m,model,shuffle=False):
    o=IDEAS[:]; random.Random(f'r{k}{m}{model}{shuffle}').shuffle(o)
    g=dict(GL_[f'{k}-{m}'])
    if shuffle: g={i:g[IDEAS[(IDEAS.index(i)+23)%60]] for i in IDEAS}   # the glyph of another idea, the same one for all systems
    t=HEAD.format(table=sy.table)+"\n\nBelow is what the lines of 60 glyphs say, and five words for each. Which word is the glyph? Answer every number with one of its five words, like \"12: river\", and nothing else.\n\n"+'\n'.join(f"{n}. {sy.read(g[i])} -> {', '.join(IT[i]['choices'])}" for n,i in enumerate(o,1))
    a=ask(f"read-{'shuffled' if shuffle else 'words'}-{k}-{m}-{'O' if model==O else 'S'}",model,t,SYSTEM)
    return grade(a,o)
def grade(a,o):
    r={}
    for n,rest in re.findall(r'(?m)^\W*(\d+)\W+(.*)$',a):
        if 0<int(n)<=len(o):
            i=o[int(n)-1]; w=rest.split('|')[-1].strip(' .*"').lower(); r[i]=w if w in IT[i]['choices'] else '?'+w
    return r
def pics(sy,k,m,model=O):
    o=IDEAS[:]; random.Random(f'p{k}{m}').shuffle(o); g=GL_[f'{k}-{m}']; fs=[]
    for q in range(3):
        f=f'png/read-{k}-{m}-{q}.png'; sheet([(SH[g[i]],str(20*q+j+1)) for j,i in enumerate(o[20*q:20*q+20])],5,f,below=False); fs.append(f)
    t=HEAD.format(table=sy.table)+'\n'+('\n'+sy.where()+'\n' if sy.where() else '')+IMG.format(n=60)+"\n\nEach glyph has five words below. Which word is the glyph? First write down the lines that you see, then the word: \"12: 1-2 2-5 5-9 | river\". Answer every number in this way, and write nothing else.\n\n"+'\n'.join(f"{n}. {', '.join(IT[i]['choices'])}" for n,i in enumerate(o,1))
    a=ask(f'read-pictures-{k}-{m}-O',model,t,SYSTEM,fs); r=grade(a,o); seen={}
    for n,rest in re.findall(r'(?m)^\W*(\d+)\W+(.*)$',a):
        if 0<int(n)<=60: seen[o[int(n)-1]]=['-'.join(sorted(x)) for x in re.findall(r'([1-9])-([1-9])',rest.rsplit('|',1)[0])]
    return r,seen
if __name__=='__main__':
    what=sys.argv[1]; out={}
    J=[]
    for s in SY:
        for m in 'AB':
            if what=='words': J+=[(f'{s.key}-{m}-{n}',words,(s,s.key,m,mo)) for n,mo in(('O',O),('S',S))]
            if what=='pictures': J+=[(f'{s.key}-{m}-O',pics,(s,s.key,m))]
        if what=='shuffled': J+=[(f'{s.key}-A-O',words,(s,s.key,'A',O,True))]
    with ThreadPoolExecutor(5) as ex: res=list(ex.map(lambda j:j[1](*j[2]),J))
    for (l,_,_),r in zip(J,res):
        a=r[0] if what=='pictures' else r; hit=[a.get(i)==i for i in IDEAS]; line=''
        out[l]=dict(answers=a)
        if what=='pictures':
            g=GL_['-'.join(l.split('-')[:2])]; ex_=[set(r[1].get(i,[]))=={name(x) for x in SH[g[i]]} for i in IDEAS]; out[l]['seen']=r[1]; line=f'glyphs seen exactly {sum(ex_)}'
        print(what,l,'right',sum(hit),'of',len(a),'| similar',sum(h for h,x in zip(hit,ITEMS) if x['kind']=='similar'),'random',sum(h for h,x in zip(hit,ITEMS) if x['kind']=='random'),'| not a choice',[x for x in a.values() if x[0]=='?'][:3],line)
    json.dump(out,open(f'answers-{what}.json','w'),indent=1)
