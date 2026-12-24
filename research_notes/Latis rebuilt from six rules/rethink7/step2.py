from run import *
import collections
texts(); R={}
with ThreadPoolExecutor(8) as e:
    for r in e.map(read,[(k,r) for k in RULE for r in(1,2,3)]): R.update(r)
json.dump([[*k,v] for k,v in R.items()],open('readings.json','w'),indent=0)
print(len(R),collections.Counter((k[0],k[1]) for k in R)); print(cost())
if __name__=='__main__':
    # judging: blind, all layouts mixed; each prompt grouped by random order
    J=[(k,v) for k,v in R.items() if k[2][0]=='M']; random.Random(5).shuffle(J)
    N=156
    def jp(ch):
        return """Each item has an original English sentence (O) and what someone understood after it had been sent through a very terse channel (R). Judge how much of the meaning arrived. Compare only the meaning, not the style. The channel doesn't carry a/the, he/she/they, or singular/plural, and it doesn't carry exact tense: ignore those, unless the sentence is about them. A nearest broader word for a rare one is fine (animal for weasel counts as a detail lost, crying for grieving is kept).

K = kept: the whole meaning is there: who or what, what happens, to whom, whether it's so, asked or only possible, and the conditions, reasons and descriptions.
D = detail lost: the main point is there and right, but a part of it is missing, vaguer or added.
W = wrong: the main point is missing or different, or someone who trusts R would believe something false about who did what to whom, whether it's so, what belongs to what, or why.

Be strict and consistent. Answer with one line per item: "number: letter". Nothing else.

"""+'\n\n'.join(f"{i+1}\nO: {SENT[int(k[2][1:])]}\nR: {v}" for i,(k,v) in ch)
    ch=[list(enumerate(J))[a:a+N] for a in range(0,len(J),N)]
    jobs=[(f'judge-s{i}',jp(c),'s') for i,c in enumerate(ch)]+[(f'judge-o{i}',jp(ch[i]),'o') for i in (0,1,2)]
    with ThreadPoolExecutor(8) as e: out=list(e.map(lambda a:(a[0],lines(ask(a[0],a[1],a[2],'low'))),jobs))
    V={}
    for n,o in out:
        m=n.split('-')[1][0]
        for i,v in o.items(): V.setdefault((m,)+J[int(i)-1][0],v[0])
    json.dump([[*k,v] for k,v in V.items()],open('verdicts.json','w'))
    print(len(V)); print(cost())
