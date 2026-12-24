from run import *
import collections,math
texts()
R={tuple(x[:3]):x[3] for x in json.load(open('readings.json'))}
V={tuple(x[:4]):x[4] for x in json.load(open('verdicts.json'))}
def wil(k,n,z=1.96):
    p=k/n;d=1+z*z/n;c=p+z*z/2/n;h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n);return f'{k}/{n} {100*p:.0f}% [{100*(c-h)/d:.0f}-{100*(c+h)/d:.0f}]'
def boot(f,ids,B=4000):
    r=random.Random(1);x=[]
    for _ in range(B):
        s=[r.choice(ids) for _ in ids];x.append(f(s))
    x.sort();return x[int(.025*B)],x[int(.975*B)]
grp=lambda i:'own' if i<20 else 'aesop' if i<40 else 'hard'
if __name__=='__main__':
    print('counts',collections.Counter(k[0] for k in V))
    for sel in ('all','s','h'):
        for k in RULE:
            v={(r,int(m[1:])):x for (j,l,r,m),x in V.items() if j=='s' and l==k and (sel=='all' or (r==3)==(sel=='h'))}
            f=lambda s,q='K':sum(x==q for (r,i),x in v.items() for _ in range(1) if i in s)
            by=collections.defaultdict(list)
            for (r,i),x in v.items(): by[i].append(x)
            def m(s,q): a=[y for i in s for y in by[i]]; return sum(y in q for y in a)/len(a)
            n=len(v);c=collections.Counter(v.values());ids=list(by)
            print(sel,k,dict(c),'kept',wil(c['K'],n),'boot',[round(100*z) for z in boot(lambda s:m(s,'K'),ids)],'not wrong',wil(n-c['W'],n),{g:'/'.join(str(sum(y==q for i in ids if grp(i)==g for y in by[i])) for q in 'KDW') for g in('own','aesop','hard')})
    # paired differences
    by=collections.defaultdict(list)
    for (j,l,r,m),x in V.items():
        if j=='s': by[l,int(m[1:])].append(x)
    for a,b in ('BA','BN','DA','DN','DB','AN','CN'):
        for q in 'KW':
            d=lambda s:100*sum(sum(y==q for y in by[a,i])/3-sum(y==q for y in by[b,i])/3 for i in s)/len(s)
            ids=list(range(len(SENT)));lo,hi=boot(d,ids);print(a,'-',b,q,round(d(ids),1),round(lo,1),round(hi,1))
    # judge agreement
    co=[(V[('s',)+k[1:]],x) for k,x in V.items() if k[0]=='o' and ('s',)+k[1:] in V]
    n=len(co);po=sum(a==b for a,b in co)/n;ca=collections.Counter(a for a,b in co);cb=collections.Counter(b for a,b in co)
    pe=sum(ca[q]*cb[q] for q in 'KDW')/n/n;print('agree',n,round(po,3),'kappa',round((po-pe)/(1-pe),2),ca,cb)
    for k in RULE:
        c=collections.Counter(x for q,x in V.items() if q[0]=='o' and q[1]==k); print('model-O',k,dict(c))
    if len(sys.argv)>1:
        for i in range(len(SENT)):
            b=[k for k in RULE if 'W' in by[k,i] or by[k,i].count('D')>1]
            if b:
                print(i,SENT[i],{k:''.join(by[k,i]) for k in RULE})
                for k in RULE:
                    for r in(1,2,3):
                        if V.get(('s',k,r,f'M{i}'))=='W': print('    W',k,r,T[k,r if r<3 else 1+i%2].get(str(i+1)),'=>',R[k,r,f'M{i}'])
