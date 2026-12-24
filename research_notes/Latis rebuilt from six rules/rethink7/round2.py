import rules,random,json,re
from rules import *
RULE['F']="Signs stand in one row. What happens stands between who does it and what it's done to. What stands before a sign narrows it; what stands after it says something about it. A sign in the middle belongs to both sides, and each side is so by itself. Give a thing at most two narrowing signs; say the rest in a sentence of its own. Some nouns open a side of what's before them, and what follows fills it: cause, effect, condition, goal, source, place, top, bottom, side, time, tool, company, lack, topic, owner, name, more, less. Ship name star: the ship's name is Star. None, all, could, must, past, future and now stand before what they're about, and what stands first covers what follows. Unknown stands where the answer would be; before what happens, it asks whether it's so."
EX['F']=["old king see big ship","king sell horse bite soldier","none horse run","all horse run","king laugh cause ship burn","ship big more horse","unknown steal horse","king unknown sing","tomorrow ship could burn"]
RULE['G']="Down and right mean different things. Signs in one column, one under the other, are one and the same thing, said more exactly. Right goes on to the next thing: what happens stands between who does it and what it's done to. What stands after a sign says something about it. A sign in the middle belongs to both sides, and each side is so by itself. Some nouns open a side of what's before them"+RULE['F'].split("open a side of what's before them")[1]
EX['G']=["king/old see ship/big","king sell horse bite soldier","none horse run","all horse run","king laugh cause ship burn","ship big more horse","unknown steal horse","king unknown sing","tomorrow ship could burn"]
rules.LIST=sorted(set(LIST)|set("effect condition time company lack topic owner past future".split()))
print({k:len((COMMON+RULE[k]).split()) for k in 'AFG'})
import run; from run import *
run.LIST=rules.LIST
D2=json.load(open('items2.json')); SENT=D2['own']+D2['aesop']+D['hard']; run.SENT=SENT
KS='AFG'
def wp(k,w):
    p=wprompt(k,2).split("\n\nThen forty words.")[0]
    return p.replace(", and a slash","",0) if k!='G' else p.replace("with a space between neighbouring signs in the row. ","with a space between neighbouring signs in the row, and a slash between signs in one column, from top to bottom: king/old see ship/big. ")
with ThreadPoolExecutor(6) as e: list(e.map(lambda a:ask(f'write2-{a[0]}{a[1]}',wp(*a)),[(k,w) for k in KS for w in(1,2)]))
T={(k,w):lines(ask(f'write2-{k}{w}','')) for k in KS for w in(1,2)}
L=set(run.LIST)|set(LINKS.split())
for (k,w),t in T.items():
    s=[t.get(str(i+1),'') for i in range(55)];c=[cols(x) for x in s];sg=[y for x in c for z in x for y in z]
    cells=sum(len(x)*max([len(z) for z in x]+[1]) for x in c)
    print(k,w,len(t),'missing',s.count(''),round(len(sg)/55,2),'empty',round(1-len(sg)/cells,3),'inner empty',round(1-(len(sg)+sum(1 for x in c for z in x if not z))/cells,3),[y for y in sg if y.strip('<>') not in {q.strip('<>') for q in L}])
def rd(a):
    k,w=a; p,key=rprompt(k,[(f'M{i}',T[k,w][str(i+1)]) for i in range(55) if str(i+1) in T[k,w]],ord(k)*7+w)
    o=lines(ask(f'read2-{k}{w}',p,'s','low')); return {(k,w,key[i]):v for i,v in o.items() if i in key}
R={}
with ThreadPoolExecutor(6) as e:
    for r in e.map(rd,[(k,w) for k in KS for w in(1,2)]): R.update(r)
json.dump([[*k,T[k[0],k[1]][str(int(k[2][1:])+1)],v] for k,v in R.items()],open('readings2.json','w'),indent=0)
head=open('raw/judge-s0.prompt.txt').read().split('\n\n1\nO:')[0]
J=list(R.items());random.Random(8).shuffle(J);V={}
def jd(c):
    p=head+'\n\n'+'\n\n'.join(f"{i+1}\nO: {SENT[int(k[2][1:])]}\nR: {v}" for i,(k,v) in enumerate(J[c*165:c*165+165]))
    return c,lines(ask(f'judge2-{c}',p,'s','low'))
with ThreadPoolExecutor(2) as e:
    for c,o in e.map(jd,(0,1)):
        for i,v in o.items(): V[J[c*165+int(i)-1][0]]=v[0]
json.dump([[*k,v] for k,v in V.items()],open('verdicts2.json','w'))
from step3 import wil,boot
import collections
by=collections.defaultdict(list)
for (k,w,m),v in V.items(): by[k,int(m[1:])].append(v)
for nm,ids in(('fresh',range(40)),('own',range(20)),('aesop',range(20,40)),('hard',range(40,55)),('all',range(55))):
    for k in KS:
        c=collections.Counter(v for i in ids for v in by[k,i]);n=sum(c.values());print(nm,k,dict(c),'kept',wil(c['K'],n),'wrong',wil(c['W'],n))
for a,b in('FA','GF','GA'):
    for q in 'KW':
        for nm,ids in(('fresh',list(range(40))),('all',list(range(55)))):
            d=lambda s:100*sum(sum(y==q for y in by[a,i])/2-sum(y==q for y in by[b,i])/2 for i in s)/len(s)
            print(a,'-',b,nm,q,round(d(ids),1),[round(x,1) for x in boot(d,ids)])
print(run.cost())
if len(sys.argv)>1:
    for i in range(55):
        print(i,SENT[i])
        for k in KS:
            for w in(1,2): print('   ',V.get((k,w,f'M{i}')),k,T[k,w].get(str(i+1)),'=>',R.get((k,w,f'M{i}')) if V.get((k,w,f'M{i}'))!='K' else '')
