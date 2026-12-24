from core import *; from describe import describe; from ask import O,S
from concurrent.futures import ThreadPoolExecutor
L={k:{m:line(*map(int,v.split('-'))) for m,v in x.items()} for k,x in json.load(open('layouts.json')).items()}
SY=[Compass(),Path(),Pairs(L['pairs']),Turn(L['turn']),Facts(L['facts'])]; K=[s.key for s in SY]
ITEMS=json.load(open('ideas.json')); IDEAS=[x['idea'] for x in ITEMS]
def alldesc(ids=IDEAS):
    jobs=[(s,m) for s in SY for m in 'AB']
    with ThreadPoolExecutor(5) as ex: r=list(ex.map(lambda j:describe(j[0],f'describe-{j[0].key}-{j[1]}',O if j[1]=='A' else S,IDEAS,'d'+j[1]),jobs))
    return {(s.key,m):d for (s,m),d in zip(jobs,r)}
if __name__=='__main__':
    D_=alldesc(); G_={}
    for s in SY:
        for m in 'AB':
            d=D_[s.key,m]; G_[f'{s.key}-{m}']={i:s.best(d[i])[0] for i in d}
            un=[x for i in d for x in d[i]['main'][:5]+d[i]['also'][:5] if not s.rows(x)]
            f=[s.faithful(d[i],G_[f'{s.key}-{m}'][i]) for i in d]
            print(s.key,m,len(d),'main per idea %.1f'%np.mean([len(d[i]['main']) for i in d]),'also %.1f'%np.mean([len(d[i]['also']) for i in d]),'not %.1f'%np.mean([len(d[i]['not']) for i in d]),'| unreadable statements',len(un),un[:4],'| all main in',sum(a for a,_ in f),'nothing unasked',sum(b for _,b in f),'both',sum(a and b for a,b in f),'| lines %.1f'%np.mean([NL[x] for x in G_[f'{s.key}-{m}'].values()]))
    json.dump(G_,open('glyphs.json','w'),indent=1)
    for i in IDEAS[:4]+IDEAS[20:24]+IDEAS[40:44]:
        for s in SY: print(i,'|',s.key,'|',s.read(G_[s.key+'-A'][i]))
