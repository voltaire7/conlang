import json,subprocess,os,sys,random,re
from concurrent.futures import ThreadPoolExecutor
from rules import *
S0=os.path.dirname(os.path.abspath(__file__))
SENT=D['own']+D['aesop']+D['hard']; SHORT=D['short']; WD=[a for a,b in D['words']]
MODEL={'s':'model-S','h':'model-H','o':'model-O'}
def ask(name,prompt,model='s',effort='medium'):
    f=f'{S0}/raw/{name}.json'
    if os.path.exists(f): return json.load(open(f))['result']
    open(f'{S0}/raw/{name}.prompt.txt','w').write(prompt)
    c=['claude','-p','--model',MODEL[model],'--output-format','json','--tools','','--setting-sources','','--strict-mcp-config','--no-session-persistence','--system-prompt','You do language tasks exactly as asked and answer only in the format asked for.']
    if model!='h': c+=['--effort',effort]
    p=subprocess.run(c,input=prompt,capture_output=True,text=True,cwd=S0+'/empty',timeout=580)
    j=json.loads(p.stdout); assert not j.get('is_error'),j
    json.dump(j,open(f,'w')); return j['result']
def lines(t):
    r={}
    for l in t.split('\n'):
        m=re.match(r'\W*([A-Z]?\d+[ab]?)\W*[:.)]\s*(.+)',l)
        if m: r[m[1]]=m[2].strip().strip('*`')
    return r
def wprompt(k,w):
    p=f"""Here are the rules of a small written language.

{rules(k)}

You may use only these signs{', and the grammar signs and links below' if k=='A' else ''}:
{' '.join(LIST)}
"""
    if k=='A': p+=f"Grammar signs and links: {LINKS}\n"
    p+=f"""
Write each English sentence below in this language. A reader who knows only the rules and never sees the English has to get the meaning back. Use as few signs as you can without letting them misread it. If there is no sign for something, use the nearest one or describe it with several signs.

Format: one line per sentence, "number: signs", with a space between neighbouring signs in the row"""
    p+=""", and a slash between signs in one column, from top to bottom: king/old see ship/big. """ if k=='B' else ". "
    p+="Write [] for the empty cell between two sentences, if you need more than one. No comments.\n\n"
    p+='\n'.join(f'{i+1}: {s}' for i,s in enumerate(SENT))
    if w==1:
        p+=f"""

Then fifteen more. For each, write two lines: S (the sentence, as short as you can) and L (the same signs, plus one or two more signs of your choice that make it more exact). Follow the rules of the language in both. In S1 to S5 make the first thing more exact, in S6 to S10 what happens, in S11 to S15 the last thing or the whole.
Format: "S1: signs" and "L1: signs", and so on.

"""+'\n'.join(f'{i+1}: {s}' for i,s in enumerate(SHORT))
    elif k in 'ABD':
        p+=f"""

Then forty words. The language has no sign for them, so write each as two to four signs, by the same rules, so that a reader can guess the word. Format: "W1: signs", and so on.

"""+'\n'.join(f'W{i+1}: {s}' for i,s in enumerate(WD))
    return p
T={}
def texts():
    for k in RULE:
        for w in (1,2): T[k,w]=lines(ask(f'write-{k}{w}',wprompt(k,w)))
def rprompt(k,which,seed):
    # which: list of (key, signs)
    a=[x for x in which if x[0][0]!='W']; b=[x for x in which if x[0][0]=='W']
    random.Random(seed).shuffle(a)
    p=f"""Here are the rules of a small written language.

{rules(k)}
"""
    if k=='A': p+=f"\nGrammar signs and links: {LINKS}\n"
    p+="""
Below are texts in it, one per number, unrelated to each other. Say what each means, as one natural English sentence (or two, if there is an empty cell). Give the one meaning you find most likely by the rules. Don't add anything that isn't there and don't leave anything out.
Format: one line each, "number: English". No comments.

"""+'\n\n'.join(f'{i+1}:\n{table(x[1])}' for i,x in enumerate(a))
    if b: p+="""

Next, each text below stands for one English word, written with signs by the same rules. Guess the word (one or two English words). Format: "W1: word".

"""+'\n\n'.join(f'{x[0]}:\n{table(x[1])}' for x in b)
    return p,{str(i+1):x[0] for i,x in enumerate(a)}
def readset(k,r):
    n=len(SENT)
    g=lambda w,i:T[k,w].get(str(i+1),'')
    if r in(1,2): z=[(f'M{i}',g(r,i)) for i in range(n)]
    else: z=[(f'M{i}',g(1+i%2,i)) for i in range(n)]
    if r in(1,2):
        for i in range(15):
            c='SL'[(i<8)==(r==2)]; z.append((f'{c}{i}',T[k,1].get(f'{c}{i+1}','')))
    if k in 'ABD': z+=[(f'W{i+1}',T[k,2].get(f'W{i+1}','')) for i in range(40)]
    return [x for x in z if x[1]]
def read(a):
    k,r=a; z=readset(k,r); p,key=rprompt(k,z,hash((ord(k),r))%9999)
    o=lines(ask(f'read-{k}{r}',p,'h' if r==3 else 's','low'))
    res={(k,r,key.get(i,i)):v for i,v in o.items() if i in key or i[0]=='W'}
    return res
def cost():
    import glob
    n=0;c={}
    for f in glob.glob(S0+'/raw/*.json'):
        j=json.load(open(f)); t=os.path.basename(f).split('-')[0]; c.setdefault(t,[0,0]); c[t][0]+=1;c[t][1]+=j['total_cost_usd']
    return c,sum(v[0] for v in c.values()),round(sum(v[1] for v in c.values()),3)
if __name__=='__main__':
    with ThreadPoolExecutor(10) as e: list(e.map(lambda a:ask(f'write-{a[0]}{a[1]}',wprompt(*a)),[(k,w) for k in RULE for w in(1,2)]))
    texts(); L=set(LIST)|set(LINKS.replace('(all also as <in, <to, …)','').split())
    for (k,w),t in T.items():
        n=len(SENT); s=[t.get(str(i+1),'') for i in range(n)]
        c=[cols(x) for x in s]; sg=[y for x in c for z in x for y in z]
        bad=[y for y in sg if y.strip('<>') not in {q.strip('<>') for q in L}]
        cells=sum(len(x)*max([len(z) for z in x]+[1]) for x in c)
        print(k,w,len(t),'missing',s.count(''),'signs/sent',round(len(sg)/n,2),'empty share',round(1-len(sg)/cells,3),'offlist',len(bad),sorted(set(bad))[:15])
    print(cost())
