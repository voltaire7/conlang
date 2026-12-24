import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'/home/user/conlang/tools')
import translate, say, re
it=translate.Translator(); S=say.Say(it)
tot={}
for f in ('sentences.txt','story.txt'):
    n=E=C=H=A=T=bad=0; from collections import Counter; hs=Counter()
    print('\n'+f)
    for l in open(f):
        en,la=[x.strip() for x in l.split('|')]; cols=[c.split('/') for c in la.split()]
        now=[r for _,rows in S.text(en) for r in rows]; t=sum(map(len,now))+len(now)-1
        c=sum(map(len,cols)); h=max(map(len,cols)); hs.update(map(len,cols))
        n+=1; E+=len(re.findall(r"[\w']+",en)); C+=c; A+=h*len(cols); T+=t
        print(f'{en:52} {la:46} {c:2} cells {h*len(cols)-c} empty | today {t}: {" / ".join(" ".join(r) for r in now)}')
    print(f'{n} sentences, {E} English words, {C} signs now proposed ({C/E:.2f} per word), {A-C} empty cells under them ({(A-C)/A:.0%} of the area), today {T} signs; column heights {dict(hs)}')
