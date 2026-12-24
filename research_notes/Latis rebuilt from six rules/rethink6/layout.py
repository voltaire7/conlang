"""Where the free meanings sit: the layout under which 100 design ideas (none of them in the test) are drawn best.
Same budget and score for pairs, turn and facts; exactly the score used in the test, no approximation."""
import json, random, sys, time
from multiprocessing import Pool
from core import *; from describe import parse
des=json.load(open('design.json')); D_={k:parse(json.load(open(f'out/design-{k}.json'))['result'],set(des)) for k in('pairs','turn','facts')}
orb=[]
for l in STR:
    if (turn(l),l) not in orb: orb.append((l,turn(l)))
F20=B.astype(np.float32)
def linear(sy,ds,weights_only=False):
    pass
def fast_line(sy,ds):
    """matrix version of LineSys.score"""
    W20=[];A=[]
    for d in ds:
        w=np.zeros(20); asked=np.zeros(20,bool); asked[[IX[l] for l in sy.free]]=1
        for k in('main','also'):
            for i,st in enumerate(d[k][:5]):
                r=sy.rows(st)
                if r: w[r]+=(W[i] if k=='main' else ALSO)/len(r); asked[r]=1
        bad=np.zeros(20,bool)
        for st in d['not']:
            r=sy.rows(st)
            if r: bad[[x for x in r if not asked[x]]]=1
        w+=np.where(bad,FALSE,np.where(asked,0,NEUTRAL)); W20.append(w)
    return ((F20@np.array(W20,np.float32).T)+FALSE*np.asarray(sy.contra)[:,None]).max(0).mean()
# turn: features of a shape in terms of lines: 12 lines, 12x12 'line x in a part that leads to the part of line y', 12x12 same part, arrows
def turnfeat():
    n=len(SH); X=np.zeros((n,12+144+144+1),np.float32); six={l:i for i,l in enumerate(STR)}
    for i,(parts,ar) in enumerate(GR):
        p=[[six[l] for l in q] for q in parts]
        for q in p:
            for a in q:
                X[i,a]=1
                for b in q: X[i,156+a*12+b]=a!=b
        for a,b,_ in ar:
            for x in p[a]:
                for y in p[b]: X[i,12+x*12+y]=1
        X[i,300]=len(ar)
    return X
TX=None
def fast_turn(lay,ds,sy=None):
    """close to Turn.score: a wanted turn counts by its pairs of marks (exact for one mark on each side)"""
    global TX
    if TX is None: TX=turnfeat()
    six={l:i for i,l in enumerate(STR)}; at={m:six[lay[m]] for m in MARKS}; P=sy or Turn.__new__(Turn); Wm=[]
    for d in ds:
        main,also,no,asked,turns=Turn.prep(P,d); w=np.zeros(301)
        for m in MARKS: w[at[m]]+=0 if m in asked else FALSE if m in no else NEUTRAL
        for a,b in PAIRS: w[156+at[a]*12+at[b]]+=FALSE
        w[300]=NEUTRAL; won=set()
        for wt,ps in main+also:
            n=sum(map(len,ps))+len(ps)-1+(len(ps)==1 and len(ps[0])>1)
            for p in ps:
                for x in p: w[at[x]]+=wt/n
            if len(ps)==1 and len(ps[0])>1:
                c=[(x,y) for x in ps[0] for y in ps[0] if x<y]
                for x,y in c: w[156+at[x]*12+at[y]]+=wt/n/len(c)
            for a,b in zip(ps,ps[1:]):
                for x in a:
                    for y in b: w[12+at[x]*12+at[y]]+=wt/n/len(a)/len(b)+(1/len(a)/len(b) if (a,b) not in won else 0)
                won.add((a,b))
        Wm.append(w)
    return (TX@np.array(Wm,np.float32).T).max(0).mean()
def val(kind,lay):
    ds=list(D_[kind].values())
    return fast_line(Pairs(lay) if kind=='pairs' else Facts(lay),ds) if kind!='turn' else fast_turn(lay,ds)
def start(kind,free,rng):
    if kind=='facts':
        c=[list(x) for x in CROSS]; rng.shuffle(c); [rng.shuffle(x) for x in c]; s=STR[:]; rng.shuffle(s)
        return {**{m:l for p,x in zip(FPAIRS,c) for m,l in zip(p,x)},**dict(zip(FREE,s))}
    if free: s=STR[:]; rng.shuffle(s); return dict(zip(MARKS,s))
    o=[list(x) for x in orb]; rng.shuffle(o); [rng.shuffle(x) for x in o]
    return {m:l for p,x in zip(PAIRS,o) for m,l in zip(p,x)}
def moves(kind,free,lay):
    out=[]; sw=lambda *ab:out.append({**lay,**{a:lay[b] for a,b in ab},**{b:lay[a] for a,b in ab}})
    if free and kind!='facts': [sw(c) for c in itertools.combinations(MARKS,2)]; return out
    PP=FPAIRS if kind=='facts' else PAIRS
    for a,b in PP: sw((a,b))
    for (a,b),(c,d) in itertools.combinations(PP,2): sw((a,c),(b,d)); sw((a,d),(b,c))
    if kind=='facts': [sw(c) for c in itertools.combinations(FREE,2)]
    return out
def climb(job):
    kind,free,seed=job; rng=random.Random(seed); lay=start(kind,free,rng); v=first=val(kind,lay)
    while True:
        c=max(((val(kind,m),k,m) for k,m in enumerate(moves(kind,free,lay))),key=lambda x:x[:2])
        if c[0]<=v+1e-6: return v,first,lay
        v,lay=c[0],c[2]
if __name__=='__main__':
    t=time.time(); fin={}
    with Pool(4) as p:
        for kind,free in(('pairs',0),('turn',0),('turn',1),('pairs',1),('facts',0)):
            r=p.map(climb,[(kind,free,s) for s in range(12)],chunksize=1); r.sort(key=lambda x:-x[0])
            print(kind,'free' if free else 'half turn','best',[round(x[0],2) for x in r],'random starts mean %.2f'%np.mean([x[1] for x in r]),'%.0fs'%(time.time()-t),flush=True)
            fin[kind+('-free' if free else '')]={m:name(l) for m,l in r[0][2].items()}
    json.dump(fin,open('layouts.json','w'),indent=1); print(fin)
