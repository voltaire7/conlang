import json
D=json.load(open('items.json'))
EN=["An old king sees a big ship.","The horse that the king sold bit a soldier.","No horse runs.","Every horse runs.","The king laughs because the ship burns.","A ship is bigger than a horse.","Who stole the horse?","Is the king singing?","The ship might burn tomorrow."]
COMMON="Every sign is a noun; nothing changes form: run is also running, old also age. A, the, plural and tense stay open unless a sign says them. An empty cell ends a sentence. "
RULE={
'A':"Signs stand in one row. What happens stands between who does it and what it's done to. What stands before a sign narrows it; what stands after it says something about it. A sign in the middle belongs to both sides, so clauses join with nothing between. Links stand between two things, and their arrow > points at what they link to; with < in front, it points back. BY turns a happening around: bite by dog. NOT, CAN, MUST, WANT, WAS, WILL-BE, IS and IS-IT-SO stand before what happens. WHO and UNKNOWN stand where the answer would be.",
'N':"Signs stand in one row. What happens stands between who does it and what it's done to. What stands before a sign narrows it; what stands after it says something about it. A sign in the middle belongs to both sides, so clauses join with nothing between. None, all, could, must, want, before (past) and after (future) stand before what they narrow. Unknown stands where the answer would be; before what happens, it asks whether it is so.",
'B':"Down and right mean different things. Signs in one column, one under the other, are one and the same thing, said more exactly. Right is what a thing leads to: from who does it, to what happens, to what it's done to, and on to its place, cause or measure. A sign in the middle belongs to both sides. None at the end says there is no such row. All: the whole of what's before it, and what follows is so of each. Unknown as a thing asks who or what; under a sign, it asks whether it is so. Could, must, before (past) and after (future) stand under what they're about.",
'C':"Signs stand in one row. Signs near each other belong together, the nearer the more. Order means nothing: any order of the same signs says the same, so nothing says who does it and to whom unless a sign says so. None, all, unknown (a question), could, must, before (past) and after (future) belong to the signs beside them.",
'D':"Signs stand in one row, and there is one rule: each sign belongs to the one before it, so A B is always A's B. King old is the king's age: the king is old. King see ship is the king's seeing's ship: the king sees a ship. The same sign again is the same thing again. So to say several things of one thing, write it again and go on from there. None is the absence of what's before it, all is the whole of it, unknown is what isn't known of it. Could, must, before (past) and after (future) follow what they're about.",
}
EX={
'A':["old king see big ship","king sell horse bite soldier","none horse run","all horse run","king laugh because> ship burn","ship big than horse","who steal horse","king is-it-so sing","tomorrow ship can burn"],
'N':["old king see big ship","king sell horse bite soldier","none horse run","all horse run","king laugh cause ship burn","ship more big horse","unknown steal horse","king unknown sing","tomorrow ship could burn"],
'B':["king/old see ship/big","king sell horse bite soldier","horse run none","horse all run","king laugh cause ship burn","ship big/more horse","unknown steal horse","king sing/unknown","ship burn/could/tomorrow"],
'C':["king old see ship big","king sell horse bite soldier","none horse run","all horse run","king laugh cause ship burn","ship big more horse","unknown steal horse","king sing unknown","ship burn could tomorrow"],
'D':["king old king see ship big","king sell horse bite soldier","horse run none","horse all run","king laugh cause ship burn","ship big more horse","unknown steal horse","king sing unknown","ship burn could burn tomorrow"],
}
LINKS="in> to> from> after> before> because> if> with> without> using> about> although> (all also as <in, <to, …) near above below behind between around, by than and or not can must want was is will-be is-it-so self called who"
def cols(s): return [[] if c in('.','[]') else c.split('/') for c in s.replace('|',' ').split()]
def table(s):
    c=cols(s); h=max([len(x) for x in c]+[1])
    w=[max([len(y) for y in x]+[3]) for x in c]
    return '\n'.join('| '+' | '.join((x[r] if r<len(x) else '').ljust(w[i]) for i,x in enumerate(c))+' |' for r in range(h))
def rules(k):
    r=COMMON+RULE[k]
    return r+'\n\nExamples:\n'+'\n'.join(f'{e}\n{table(x)}' for e,x in zip(EN,EX[k]))
S=D['secs']
WORDS=[w for w in S['Numbers']+S['Ideas']+S['Words'] if not w.endswith('>')]
G="none all unknown could must want before after now this same different name more less most with cause place goal source tool inside top bottom side one part".split()
LIST=sorted(set(WORDS)|set(G))
if __name__=='__main__':
    for k in RULE: print(k,len((COMMON+RULE[k]).split()),len((COMMON+RULE[k]+' '.join(EN)+' '.join(EX[k])).split()))
    print(rules('B')); print(len(LIST)); print([g for g in G if g not in WORDS])
