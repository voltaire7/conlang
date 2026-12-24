from step3 import *
# rule 3
P=[]
for k in RULE:
    for i in range(15):
        a=next((R[k,r,f'S{i}'] for r in(1,2) if (k,r,f'S{i}') in R),None); b=next((R[k,r,f'L{i}'] for r in(1,2) if (k,r,f'L{i}') in R),None)
        if a and b: P.append((k,i,a,b))
rr=random.Random(11);rr.shuffle(P);fl=[rr.random()<.5 for _ in P]
p="""Each item has two English sentences, X and Y. Say how their claims relate. Ignore a/the, he/she/they, singular/plural and exact tense; a broader or narrower word for the same thing counts as saying less or more.
X = X says all that Y says, and more. Y = Y says all that X says, and more. S = they say the same. N = neither: each says something that the other doesn't, or they clash.
Answer one line per item: "number: letter".

"""+'\n\n'.join(f'{i+1}\nX: {(x[3] if f else x[2])}\nY: {(x[2] if f else x[3])}' for i,(x,f) in enumerate(zip(P,fl)))
o=lines(ask('judge3-s',p,'s','medium')); C=collections.defaultdict(collections.Counter);bad=[]
for i,(x,f) in enumerate(zip(P,fl)):
    v=o[str(i+1)][0]; v='S' if v=='S' else 'N' if v=='N' else ('narrower' if (v=='X')==f else 'wider')
    C[x[0]][v]+=1
    if v in('N','wider'): bad.append((x[0],v,SHORT[x[1]],T[x[0],1][f'S{x[1]+1}'],T[x[0],1][f'L{x[1]+1}'],x[2],x[3]))
for k in RULE: print(k,dict(C[k]))
for b in bad: print('  ',*b,sep=' | ')
# words
Q=[(k,w,R[k]) for k in R if k[2][0]=='W' for w in [int(k[2][1:])-1]];rr.shuffle(Q)
p="""Someone had to guess a word (O) and answered G. Judge: K = the same word or a true synonym (also another form of the same word: help/helpful), N = near: the same small field, but not the word, W = wrong.
Answer one line per item: "number: letter".

"""+'\n'.join(f'{i+1}. O: {WD[w]} / G: {g}' for i,(k,w,g) in enumerate(Q))
o=lines(ask('judgew-s',p,'s','low')); C=collections.defaultdict(collections.Counter);W=collections.defaultdict(dict)
for i,(k,w,g) in enumerate(Q):
    v=o[str(i+1)][0]; C[k[0]][v]+=1; C[k[0],'model-H' if k[1]==3 else 'model-S'][v]+=1; W[w].setdefault(k[0],[]).append((v,g))
for k,c in C.items(): print(k,dict(c),wil(c['K'],sum(c.values())))
for a,b in('BA','DA'):
    d=lambda s:100*sum(sum(x[0]=='K' for x in W[i][a])/3-sum(x[0]=='K' for x in W[i][b])/3 for i in s)/len(s)
    print(a,b,d(range(40)),boot(d,list(range(40))))
for w in range(40): print(WD[w],{k:''.join(x[0] for x in W[w][k])+' '+'/'.join(x[1] for x in W[w][k]) for k in 'ABD'})
json.dump([[k[0],k[1],WD[w],g,o[str(i+1)]] for i,(k,w,g) in enumerate(Q)],open('words.json','w'))
print(cost())
