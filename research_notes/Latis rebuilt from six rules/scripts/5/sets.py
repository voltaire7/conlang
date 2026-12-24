# (meaning, opposite): (what each says). Cold wherever it can be.
P = {
 ("in", "out"): ("holds something, or is inside", "is around, on the outside, or goes outward"),
 ("before", "after"): ("comes first, is the source of something", "comes later, is what something led to"),
 ("more", "less"): ("much of it, or it grows", "little of it, or it shrinks"),
 ("maybe", "real"): ("could be, isn't settled", "is the case, is settled"),
 ("go", "stay"): ("changes or moves", "holds still, keeps as it is"),
 ("many", "one"): ("made of many alike", "a single one"),
 ("join", "part"): ("comes or holds together", "comes or is kept apart"),
 ("pull", "push"): ("draws something towards it", "drives something away from it"),
 ("order", "mess"): ("has a pattern, is sorted", "has no pattern, is scattered"),
 ("full", "empty"): ("there is stuff, nothing is missing", "a gap, something is missing"),
 ("start", "end"): ("begins, comes to be", "stops, is over"),
 ("strong", "weak"): ("much force or heat", "little force or heat"),
 ("same", "other"): ("a copy, alike, equal", "different, not alike"),
 ("big", "small"): ("takes much room", "takes little room"),
 ("long", "short"): ("lasts, goes on for long", "brief, soon over"),
 ("open", "shut"): ("lets things through", "blocks, holds back"),
 ("take", "give"): ("something flows into it", "something flows out of it"),
 ("mark", "thing"): ("stands for something else, carries a pattern of it", "is only itself, matter"),
 ("loop", "line"): ("feeds or repeats itself, keeps itself going", "runs one way, once"),
 ("up", "down"): ("rises, is above", "sinks, is below"),
 ("whole", "piece"): ("complete, has parts", "a part of something else"),
 ("near", "far"): ("close, touches", "distant, doesn't touch"),
}
def pick(*names): return {k: v for k, v in P.items() if k[0] in names}
SETS = {"pool": P}
SETS["now"] = pick("in", "before", "more", "maybe")
SETS["four"] = pick("in", "go", "strong", "mark")
SETS["phys"] = pick("full", "strong", "near", "before", "order", "mark")
SETS["cold"] = pick("in", "go", "join", "order", "strong", "mark")
SETS["count"] = pick("in", "go", "join", "many", "strong", "mark")
SETS["warm"] = {
 ("good", "bad"): ("pleasant or useful to people", "unpleasant or harmful to people"),
 ("strong", "weak"): ("powerful, heavy", "powerless, light"),
 ("lively", "calm"): ("active, fast, excited", "passive, slow, still"),
 ("someone", "something"): ("a person, or what people are and do", "not a person"),
 ("in", "out"): ("holds something, or is inside", "is around, on the outside, or goes outward"),
 ("big", "small"): ("takes much room", "takes little room"),
}
R = {"r2": "full strong go join order mark", "r3": "full in go join order mark", "r4": "full strong in go order mark", "r5": "full strong near go order mark",
     "r6": "full strong join before order mark", "r8": "in near strong many order mark", "r9": "full pull go join order mark", "r10": "full strong go many order mark"}
for k, v in R.items(): SETS[k] = pick(*v.split())
