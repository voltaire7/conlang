from base import *
S=all_shapes()
def row(l): return tuple(sorted((l[0][1],l[1][1])))
P=lambda s:tuple(d>0 for d in deg(s))
parts={"h0":(0,0),"h1":(1,1),"h2":(2,2),"u":(0,1),"d":(1,2)}
byP=defaultdict(lambda:defaultdict(set)); allv=defaultdict(set)
for s in S:
    q={k:tuple(l for l in s if row(l)==r) for k,r in parts.items()}
    q["h0+u"]=q["h0"]+q["u"]; q["h2+d"]=q["h2"]+q["d"]; q["h1+d"]=q["h1"]+q["d"]; q["L"]=s
    for k,v in q.items(): byP[P(s)][k].add(v); allv[k].add(v)
for k in allv: print(k,"distinct",len(allv[k]),"max given P",max(len(v[k]) for v in byP.values()))
