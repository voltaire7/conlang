"""Reads English, for translate.py: from a sentence to a tree of who does what.

It's a small grammar. Every rule gives all the ways it can read the words from a
place on, each with a cost, and the cheapest way to read the whole sentence wins.
So "drink" is a verb in "they drink milk" and a noun in "the red drink is cold",
because nothing else fits. A word that fits nowhere is skipped, at a high cost,
and reported.
"""
import re
from functools import lru_cache

from vocabulary import HERE


@lru_cache(maxsize=None)
def pattern(text, flags):
    return re.compile(text, flags)


def swap(text, new, old, flags=0, count=0):
    """re.sub, but it remembers every pattern. Python forgets them after 512, and there are more here."""
    return pattern(text, flags).sub(new, old, count)


KEEP = 3  # readings kept for every rule, place and end

PRONOUNS = {"i": "i", "me": "i", "you": "you", "he": "he", "him": "he", "she": "she", "her": "she", "it": "it", "we": "we", "us": "we",
            "they": "they", "them": "they", "someone": "someone", "somebody": "someone", "anyone": "someone", "anybody": "someone",
            "something": "something", "anything": "something", "everyone": "everyone", "everybody": "everyone", "everything": "everything",
            "nobody": "nobody", "nothing": "nothing", "this": "this", "that": "this", "these": "this", "those": "this",
            "mine": "i", "yours": "you", "hers": "she", "ours": "we", "theirs": "they"}
SELF = {"myself": "i", "yourself": "you", "himself": "he", "herself": "she", "itself": "it", "ourselves": "we", "themselves": "they", "yourselves": "you"}
OWNERS = {"my": "i", "your": "you", "his": "he", "her": "she", "its": "it", "our": "we", "their": "they"}
SURE = {"the", "this", "that", "these", "those"}
DETS = SURE | {"a", "an", "some", "any", "another", "every", "each", "all", "no", "both", "half", "many", "much", "most", "few", "little", "several", "more", "less", "enough", "such", "fewer"}
PHRASAL = set("pick eat drink cut use wake open close lock burn clean lift grow dress tear fill dry chop add gather sell hand give take put carry throw bring hold".split())  # up, out, down: they add little
MODALS = {"can": "can", "could": "can", "may": "can", "might": "can", "must": "must", "should": "must", "ought": "must", "will": "will",
          "shall": "will", "would": "would"}
BE = {"am": "", "is": "", "are": "", "was": "past", "were": "past"}
HAVE = {"have": "", "has": "", "had": "past"}
DO = {"do": "", "does": "", "did": "past"}
ONE = {"am": "s", "is": "s", "was": "s", "has": "s", "does": "s", "are": "base", "have": "base", "do": "base"}
PREPS = set("in at on inside by near beside under over behind around through across along above below between among against with of to into onto toward "
            "towards in-front-of from off out-of about for without like during after before since until beyond within because-of outside past up down as despite".split())
SUBS = {"because": "because", "since": "since", "as": "when", "although": "although", "though": "although", "if": "if", "when": "when", "while": "when",
        "whenever": "if", "after": "after", "before": "before", "until": "before", "unless": "unless", "so-that": "so-that", "as-if": "as-if"}
DEGREES = {"very": "excess", "really": "excess", "extremely": "excess", "so": "excess", "too": "excess", "quite": "excess", "hardly": "deficit", "barely": "deficit",
           "slightly": "deficit", "rather": "excess", "a-bit": "deficit", "most": "most", "more": "excess", "less": "deficit", "least": "deficit", "half": "half", "almost": "almost", "nearly": "almost", "howmuchly": "?"}
OFTEN = {"often": "+often", "always": "+always", "usually": "+often", "a-lot": "excess", "much": "excess", "a-little": "deficit", "seldom": "deficit", "rarely": "deficit",
         "sometimes": "can", "maybe": "can", "perhaps": "can", "probably": "can", "possibly": "can", "never": "never", "ever": "", "even": "", "just": "", "only": "", "also": "+also",
         "too": "+also", "still": "+stay", "already": "+already", "then": "", "indeed": "", "finally": "+eventually", "both": "", "yet": "", "at-last": "+eventually", "however": "", "therefore": "", "almost": "almost", "nearly": "almost", "along": ""}
ADVERBS = set("abroad upstairs downstairs straight again here there now today tomorrow yesterday tonight soon later early away together alone everywhere nowhere forever home outside inside "
              "back well fast hard high low far long late first last once twice up down near enough instead better best worse worst".split())
SPOKEN = {"please", "oh", "yes", "well", "ah", "alas", "thus", "hence", "therefore", "then", "so", "and", "but", "now", "however", "indeed"}
LINKS = set("become seem look feel smell taste sound grow turn get stay remain keep appear go fall turn-into appearance emerge smell-it taste-it feel-it".split())
PEOPLE = set("hierarchy man woman boy girl king queen child dog cat person someone chimp god animal poor rich dead old young sick devil angel robot people friend enemy lover baby leader "
             "companion rival follower twin groom bride stranger kid teenager crowd senior father mother sibling brother sister grandparent grandchild cousin descendant family relative "
             "spouse husband wife widow orphan bachelor colleague crew member-of villain victim witness employer politician prince princess slave pirate leader-of-team party-political "
             "gang tribe troop staff junior liar knight traitor court atheist orchestra creature puppy kitten mule calf herd adult ghost army navy".split())
NO_PEOPLE = set("war religion prison party school country city town village suburb capital kingdom peace concert education fever cold-illness infection cancer plague election arrest "
                "revolution rebel-against sacrifice culture sex male female parenthood siblinghood racial teenage ritual dictatorship".split())
TOWARDS = {"look": "at", "laugh": "at", "smile": "at", "shout": "at", "stare": "at", "point": "at", "listen": "to", "belong": "to", "wait": "for", "search": "for", "hope": "for", "pray": "for", "believe": "in",
           "depend": "on", "rely": "on", "care": "about for", "think": "about of", "dream": "about of", "worry": "about", "forget": "about", "know": "about", "hear": "about of", "ask": "for", "agree": "with", "fight": "with against"}
GIVE = set("give send bring show sell lend pay teach offer tell ask hand-over read write throw promise bring-along make build".split())
BUY = set("buy cook fetch find draw sing bake knit pour order-it get choose prepare sew save leave".split())
MAKE = {"make", "let", "force-it", "force", "allow", "help", "see", "hear", "watch", "want", "ask", "tell", "teach", "order-it", "order", "expect", "need", "feel", "beg", "forbid", "find",
        "cause", "command", "invite", "persuade", "encourage", "warn", "get", "notice"}
NAMELIKE = set("Joy Hope Faith Dawn Ivy Ruby Star Heather Summer Autumn Pearl Amber Olive Holly Iris Jasmine Violet Sky River Robin Hunter Mason".split())  # words that are often names
PERSONAL = set("""say tell ask answer smile laugh cry sleep eat drink read write think know want wish like love hate marry meet call phone visit work study learn teach buy sell pay cook wash dress sing dance walk sit stand run swim drive ride wear watch see hear
    listen speak talk shout whisper forget remember decide promise agree hug kiss sneeze cough yawn wait wake-up send feel thank invite hurry nod sigh""".split())  # what someone does, and hope or dawn seldom do
PERSONS = set("tired hungry thirsty angry ill sick asleep awake married pregnant busy late sad happy old young tall afraid rich poor clever kind nice nervous proud shy bored drunk born home here lonely jealous".split())
CALL = {"elect", "appoint", "make", "find", "call", "name", "name-it", "keep", "turn", "leave", "paint", "think", "consider", "choose"}
THAT = set("think believe know hope wish fear imagine dream expect remember forget feel say tell promise claim see hear learn understand notice discover guess decide doubt "
           "realize recognize suppose suggest prove show explain announce agree swear answer write read find mean admit pretend teach predict complain regret complain "
           "worry declare warn argue reply shout scream whisper ask want find-out".split())
ASKS = set("ask know wonder tell see say forget remember understand guess decide choose check learn show explain discover hear care find doubt".split())
TOVERBS = set("pretend want like try decide begin start learn forget hope need love hate plan promise refuse seem agree wish expect fear continue stop dare prefer choose "
              "offer intend prepare manage fail begin-it know remember stop-it attempt afford".split())
INGS = set("like love hate stop start keep enjoy begin begin-it stop-it continue finish avoid fear remember imagine miss go try regret".split())
NUMBERS = {w: n for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
class Numbers(dict):
    def __contains__(self, w):
        return super().__contains__(w) or w.startswith("clock-")


NUMBERS = Numbers(NUMBERS)
NUMBERS |= {w: 10 * n for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
IRREGULAR = """be:was:been go:went:gone find:found fall:fell:fallen lie:lay:lain make:made give:gave:given come:came:come see:saw:seen hear:heard know:knew:known
say:said tell:told think:thought feel:felt leave:left take:took:taken eat:ate:eaten drink:drank:drunk run:ran:run sit:sat stand:stood sleep:slept write:wrote:written
read:read speak:spoke:spoken sing:sang:sung swim:swam:swum fly:flew:flown break:broke:broken buy:bought sell:sold bring:brought catch:caught teach:taught fight:fought
win:won lose:lost keep:kept hold:held meet:met pay:paid send:sent build:built grow:grew:grown throw:threw:thrown draw:drew:drawn forget:forgot:forgotten begin:began:begun
become:became:become hide:hid:hidden steal:stole:stolen wake:woke:woken wear:wore:worn ride:rode:ridden drive:drove:driven shine:shone blow:blew:blown feed:fed sweep:swept
weep:wept bend:bent seek:sought slide:slid spin:spun stick:stuck strike:struck tear:tore:torn weave:wove:woven ring:rang:rung flee:fled creep:crept dream:dreamt
forgive:forgave:forgiven forbid:forbade:forbidden shake:shook:shaken breed:bred kneel:knelt burst:burst deal:dealt sink:sank:sunk burn:burnt choose:chose:chosen bite:bit:bitten hit:hit cut:cut put:put cost:cost
get:got:gotten lead:led freeze:froze:frozen dig:dug shoot:shot hang:hung swear:swore:sworn lend:lent spend:spent understand:understood rise:rose:risen do:did:done let:let
establish:founded ignite:lit:lit examine:examined set:set shut:shut hurt:hurt spread:spread split:split mean:meant learn:learnt have:had bet:bet cost:cost leap:leapt light:lit bind:bound grind:ground swing:swung sting:stung
spit:spat steer:steered overcome:overcame:overcome awake:awoke:awoken arise:arose:arisen lay:laid deal:dealt beat:beat:beaten bear:bore:borne sew:sewed:sewn show:showed:shown
sow:sowed:sown swell:swelled:swollen withdraw:withdrew:withdrawn hold-on:held-on"""
ODD = {"dying": "die", "lying": "lie", "tying": "tie", "being": "be"}
# Verbs that change their meaning with a small word: put off, give it back. Those in BARE stand without anything after them.
PHRASES = {tuple(k.split()): v for k, v in (one.split(":") for one in """pick up:lift|give up:give-up|put off:postpone|turn down:turn-down|turn up:turn-up|give back:give-back|bring back:bring-back|take back:take-back|put back:put-back
throw away:throw-away|throw out:throw-away|look up:search|call off:cancel|hand in:give|hand out:distribute|give out:distribute|give away:give|write down:write|fill in:fill-in|fill out:fill-in|blow out:extinguish|put out:extinguish
blow up:explode|set up:build|work out:solve|figure out:solve|calm down:calm-down|slow down:slow-down|speed up:speed-up|knock down:knock-down|knock over:knock-down|make up:create|try on:put-on|pay back:repay|clean up:clean-up
point out:show|cheer up:encourage|put together:build|take over:rule-over|let in:let-in|let out:free-it|take out:remove|take away:remove|wake up:wake|bring up:raise-child|shut down:turn-off|carry out:do|tell off:scold
turn on:turn-on|turn off:turn-off|switch on:turn-on|switch off:turn-off|put away:set-it|hold up:delay|set free:free-it|put down:put|take off:remove|run into:meet|come across:find|invite in:let-in|look into:examine|get into:enter|get onto:enter
get off:leave|ask for:ask-for|deal with:solve|get over:end-it|call on:visit""".replace("\n", "|").split("|"))}
BARE = {tuple(k.split()): v for k, v in (one.split(":") for one in """go on:continue|carry on:continue|keep on:continue|come in:enter|sit down:sit|stand up:stand|lie down:lie-down|fall down:fall|fall over:fall|break down:break-down
grow up:grow-up|show up:arrive|turn up:arrive|go away:leave|run away:escape|set off:leave|set out:leave|hurry up:hurry|get in:enter|get on:enter|get out:exit|get off:exit|get back:return|go back:return|give in:surrender
break in:enter|pass away:death|take off:fly|come back:come-back|wake up:wake|watch out:careful|look out:careful|slow down:slow-down|calm down:calm-down""".replace("\n", "|").split("|"))}
PLURAL = {"men": "man", "women": "woman", "children": "child", "grandchildren": "grandchild", "feet": "foot", "teeth": "tooth", "mice": "mouse", "geese": "goose", "wolves": "wolf", "knives": "knife", "wives": "wife",
          "lives": "life", "leaves": "leaf", "loaves": "loaf", "thieves": "thief", "halves": "half", "shelves": "shelf", "selves": "self", "calves": "calf", "oxen": "ox", "brethren": "brother", "gods": "god"}
MANY = {"people", "clothes", "police", "cattle"}
SAMES = {"sheep", "fish", "deer"}
COMPARE = {"better": ("good", "er"), "best": ("good", "est"), "worse": ("bad", "er"), "worst": ("bad", "est"), "farther": ("far", "er"), "further": ("far", "er"), "elder": ("old", "er"), "eldest": ("old", "est")}
SAME = {"fine": "good", "pleased": "satisfied", "live": "alive", "die": "death", "remain": "stay", "need": "need-of", "require": "need-of", "seem": "appearance", "appear": "emerge", "die-out": "extinct", "warm-up": "heat", "woods": "forest", "lie-on": "lie-down",
        "lay": "put", "heal": "cure", "start": "begin", "shut": "close", "wonder": "ask", "prefer": "like", "intend": "goal", "attempt": "try", "tear": "tear-up", "bonnet": "car-hood", "cooker": "oven", "sweets": "candy", "yoghurt": "yogurt", "asleep": "sleep",
        "force": "force-it", "order": "order-it", "find-out": "discover", "god": "god", "wish": "want", "wooden": "wood", "merry": "happy", "beneath": "below", "earthen": "earth", "own": "own", "mum": "mother", "dad": "father",
        "speak": "say", "talk": "say", "wake-up": "wake", "awaken": "wake", "sit-down": "sit", "stand-up": "stand", "perish": "death", "gaze": "look", "clothe": "dress", "till": "until", "alike": "same", "bring": "bring-along", "warmth": "heat", "look-after": "care",  "equal": "same", "traveler": "traveller", "left": "left",
        "distinct": "different", "deficit": "shortage", "union": "connections", "potential": "ability", "interior": "inside", "note": "note-written", "exterior": "outside", "darn": "sew", "pawn": "lend"}
HOURS = {w: n + 1 for n, w in enumerate("one two three four five six seven eight nine ten eleven twelve".split())} | {"twenty": 20, "twenty-five": 25}
OCLOCK = r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\d+)"


ORDINALS = {w: n for n, w in enumerate("fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth".split(), 4)}
ORDINALS |= {f"{n}{'st' if n % 10 == 1 and n != 11 else 'nd' if n % 10 == 2 and n != 12 else 'rd' if n % 10 == 3 and n != 13 else 'th'}": n for n in range(4, 101)}


class Idioms:
    """Swaps English idioms for plain words: idioms.txt has them all."""

    BE = {"am": "base", "are": "base", "is": "s", "was": "past", "were": "past", "been": "part", "being": "ing", "be": "base"}
    ONE = {"my": "me", "your": "you", "his": "him", "her": "her", "our": "us", "their": "them"}
    SOME = r"(me|you|him|her|us|them|it|someone|everyone|(?:the|my|your|his|her|our|their|a|an) [a-z]+)"

    DET = r"(?:the|a|an|my|your|his|her|our|their|this|that|these|those|some|any|all|every|two|three|four|five|many|no|both)"
    PRON = r"me|you|him|her|us|them|it|this|that|everyone|everything|someone|something"
    NEXT = r"in|on|at|for|with|from|of|by|to|and|but|or|so|when|while|because|until|before|after|if|that|who|which|today|yesterday|tomorrow|tonight|now|again|last|next|every|this|as|during|since|near|under|over|into|early|late|soon|quickly|slowly|please"

    def __init__(self, path, forms):
        self.forms, self.rules = forms, []
        irregular = {}
        for one in IRREGULAR.replace("\n", " ").split():
            verb, past, *part = one.split(":")
            irregular.setdefault(verb, (past, part[0] if part else past))
        self.irregular = irregular
        for line in path.read_text().splitlines():
            if " =" not in line or line.startswith("#"):
                continue
            old, _, new = line.partition(" =")
            new = new.strip()
            if old.startswith("to ") and new.startswith("to ") and re.search(r"[*<]", old):  # to turn * down
                verb, _, rest = old[3:].partition(" ")
                kind = re.search(r"<(.+?)>", rest)
                rest = swap(r"<.+?>", "*", rest)
                before, after = (w.strip() for w in rest.split("*"))
                heads = {self.form(verb, form): form for form in ("part", "past", "ing", "s", "base")}
                noun = rf"{self.DET} (?:[a-z-]+ ){{0,2}}?(?:{kind[1]})s?" if kind else rf"{self.DET} (?:[a-z-]+ ){{0,2}}?[a-z-]+?"
                plain = rf"(?:[a-z-]+ )?(?:{kind[1]})s?" if kind else r"(?!(?:to|in|on|at|for|with|from|of|by|and|but|when|because|until|before|after|the|a|an)\b)[a-z-]+"
                verbs = "|".join(sorted(heads, key=len, reverse=True))
                end = rf"(?=[.,!?]|$| (?:{self.NEXT})\b)"
                if before:  # to be mad at *
                    self.rules.append((re.compile(rf"\b({verbs}) {before} ({noun}|{plain}){end}", re.I), heads, new[3:]))
                elif not after:  # to take <exam>
                    self.rules.append((re.compile(rf"\b({verbs}) ({noun}|{plain})(?![\w'-])", re.I), heads, new[3:]))
                else:
                    self.rules.append((re.compile(rf"\b({verbs}) ({noun}|{plain}{'' if kind else '|' + self.PRON}) {after}(?![\w'-])", re.I), heads, new[3:]))
                    self.rules.append((re.compile(rf"\b({verbs}) {after} ({noun}|{plain}){end}", re.I), heads, new[3:]))
            elif old.startswith("to ") and new.startswith("to "):
                verb, _, rest = old[3:].partition(" ")
                rest = re.escape(rest).replace("\\ ", " ").replace("\\-ing", "([a-z]+ing)").replace("someone's", "(my|your|his|her|our|their)").replace("someone", self.SOME).replace("one's", "(my|your|his|her|our|their)")
                if verb == "be" and new.startswith("to be "):
                    self.rules.append((re.compile(rf"(?<=[a-z]) {rest}(?![\w'-])", re.I), None, new[6:]))
                elif verb == "be":
                    self.rules.append((re.compile(rf"\b(am|is|are|was|were|be|been|being)((?: not| really| very| always| already| still)*) {rest}(?![\w'-])", re.I), "be", new[3:]))
                    self.rules.append((re.compile(rf"\b(am|is|are|was|were) (I|you|he|she|it|we|they|(?:the|my|your|his|her) [a-z]+) {rest}(?![\w'-])", re.I), "asked", new[3:]))
                else:
                    heads = {self.form(verb, form): form for form in ("part", "past", "ing", "s", "base")}
                    self.rules.append((re.compile(rf"\b({'|'.join(sorted(heads, key=len, reverse=True))}) {rest}(?![\w'-])", re.I), heads, new[3:]))
            else:
                self.rules.append((re.compile(rf"(?<![\w'-]){re.escape(old)}(?![\w'-]){'' if new else ' ?'}", re.I), None, new))

    def form(self, verb, form):
        if verb == "be":
            return {"base": "be", "s": "is", "past": "was", "part": "been", "ing": "being"}[form]
        if verb == "have" and form == "s":
            return "has"
        if form == "base":
            return verb
        if form in ("past", "part") and verb in self.irregular:
            return self.irregular[verb][form == "part"]
        soft = verb.endswith("e") and not verb.endswith("ee")
        twice = bool(re.fullmatch("(?:[^aeiou]|qu)*[aeiou][^aeiouwxy]", verb)) or verb in ("begin", "admit", "refer", "prefer", "commit", "regret", "forget", "omit")
        if form == "ing":
            return (verb[:-1] if soft else verb + verb[-1] * twice) + "ing"
        if form == "s":
            return verb[:-1] + "ies" if re.search("[^aeiou]y$", verb) else verb + ("es" if re.search("(s|x|z|ch|sh|o)$", verb) else "s")
        return verb[:-1] + "ied" if re.search("[^aeiou]y$", verb) else verb + ("d" if soft else verb[-1] * twice + "ed")

    def swap(self, text):
        for pattern, kind, new in self.rules:
            text = pattern.sub(lambda m: self.one(m, kind, new, text), text)
        text = swap(r"\b(do|does|did)(?:n't| not) be\b", lambda m: {"do": "are", "does": "is", "did": "was"}[m[1].lower()] + " not", text)
        return swap(r"  +", " ", text)

    def one(self, m, kind, new, text):
        if kind is None:
            lead = " " if m[0].startswith(" ") else ""
            new = lead + new
            return new[0].upper() + new[1:] if new and m[0][0].isupper() and m.start() == 0 else new
        verb, _, rest = new.partition(" ")
        if "*" in new:
            said = f"{self.form(verb, kind.get(m[1].lower(), 'base'))} {rest.replace('*', m[2])}"
            return said[0].upper() + said[1:] if m[0][0].isupper() and m.start() == 0 else said
        some = m.groups()[1:] if kind not in ("be", "asked") else m.groups()[2:]
        if some and some[-1]:
            word = some[-1]
            if word.endswith("ing") and rest.endswith("to"):
                word = next((b for b, f in self.forms(word.lower()) if f == "ing"), word)
                rest = f"{rest} {word}"
            elif rest or verb:
                rest = swap(r"\bsomeone\b|\bone\b", self.ONE.get(word, word) if "'s" in m.re.pattern or word in self.ONE else word, rest)
                if new == "want to":
                    rest = f"to {word}"
        head = m[1].lower()
        if kind == "asked":
            form, helper = self.BE[head], {"am": "do", "are": "do", "is": "does"}.get(head, "did")
            said = f"{helper} {m[2]} {verb}"
        elif kind == "be":
            between = m[2]
            if "not" in between:
                said = f"{({'am': 'do', 'are': 'do', 'is': 'does'}.get(head, 'did'))} not{between.replace(' not', '')} {verb}"
            else:
                said = f"{between.strip()} {self.form(verb, self.BE[head])}".strip()
        else:
            form = kind.get(head, "base")
            said = self.form(verb, form)
            if verb == "be" and form == "base":
                before = re.search(r"(\S+)(?: (?:really|always|often|usually|never|still|already))? $", text[:m.start()])
                said = {"i": "am", "we": "are", "you": "are", "they": "are", "he": "was", "she": "was", "it": "was"}.get(before[1].lower() if before else "", "be")
        said = f"{said} {rest}".strip()
        return said[0].upper() + said[1:] if m[0][0].isupper() and m.start() == 0 else said


class Clock(int):
    """An hour with minutes after it."""
    minutes = 0


def clock(minutes, hour):
    """Half past five, ten to six."""
    h = HOURS.get(hour) or int(hour)
    return f"clock-{h}-{minutes}" if minutes >= 0 else f"clock-{(h - 1) or 12}-{60 + minutes}"


LANGUAGES = "English|German|French|Spanish|Italian|Portuguese|Dutch|Russian|Polish|Greek|Latin|Arabic|Hebrew|Turkish|Chinese|Japanese|Korean|Hindi|Swedish|Danish|Norwegian|Finnish|Hungarian|Czech|Ukrainian|Romanian|Thai|Vietnamese|Icelandic|Irish|Welsh|Persian|Berber|Kabyle|Tamazight|Esperanto|Latis"
# Where someone is from, for names like Canadian: a word for the country, and its number says which one.
ORIGIN = dict(one.split(":") for one in ("Algerian:Algeria American:America Arab:Arabia Argentine:Argentina Argentinian:Argentina Asian:Asia African:Africa Australian:Australia Austrian:Austria Belgian:Belgium "
                                        "Berber:Berberia Brazilian:Brazil British:Britain Bulgarian:Bulgaria Canadian:Canada Chilean:Chile Chinese:China Colombian:Colombia Croatian:Croatia Cuban:Cuba "
                                        "Czech:Czechia Danish:Denmark Dutch:Holland Egyptian:Egypt English:England Ethiopian:Ethiopia European:Europe Finnish:Finland French:France Georgian:Georgia German:Germany "
                                        "Greek:Greece Hungarian:Hungary Icelandic:Iceland Indian:India Indonesian:Indonesia Iranian:Iran Iraqi:Iraq Irish:Ireland Israeli:Israel Italian:Italy Jamaican:Jamaica "
                                        "Japanese:Japan Kabyle:Kabylia Kenyan:Kenya Korean:Korea Kurdish:Kurdistan Lebanese:Lebanon Libyan:Libya Lithuanian:Lithuania Malaysian:Malaysia Mexican:Mexico "
                                        "Mongolian:Mongolia Moroccan:Morocco Nigerian:Nigeria Norwegian:Norway Pakistani:Pakistan Palestinian:Palestine Persian:Persia Peruvian:Peru Polish:Poland "
                                        "Portuguese:Portugal Romanian:Romania Roman:Rome Russian:Russia Saudi:Arabia Scottish:Scotland Serbian:Serbia Spanish:Spain Swedish:Sweden Swiss:Switzerland Syrian:Syria "
                                        "Thai:Thailand Tunisian:Tunisia Turkish:Turkey Ukrainian:Ukraine Vietnamese:Vietnam Welsh:Wales").split())
PEOPLES = {"Kurd": "Kurdistan", "Spaniard": "Spain", "Turk": "Turkey", "Pole": "Poland", "Swede": "Sweden", "Dane": "Denmark", "Finn": "Finland", "Scot": "Scotland", "Brit": "Britain", "Englishman": "England", "Frenchman": "France", "Irishman": "Ireland"}
ABOUT_LANGUAGE = set("dictionary language word class lesson accent pronunciation speaker test exam homework textbook grammar sentence phrase translation translator alphabet letter course vocabulary verb noun name poem proverb expression subtitle dialect".split())


def early(text):
    """Whole phrases that are clearer in other words, before anything else is read."""
    for phrase, one in EARLY:
        text = swap(phrase, one, text)
    return text


SURMISE = "think|suppose|suspect|assume|presume|guess|bet|gather|figure|figured|reckon|imagine|suspected|assumed|presumed|supposed|gathered"
WHOSE = r"(?:I|you|he|she|it|we|they|there|this|that|these|those|the|a|an|my|your|his|her|our|their|some|most|all|no|nobody|everyone|someone|[A-Z][a-z]+)"
NAMED = r"[A-Z][a-z]+"
COMMON = [
    (r"\b(is|are|am|was|were|'s|'re|'m) gonna\b", r"\1 going to"), (r"\bgonna\b", "going to"), (r"\bwanna\b", "want to"), (r"\bgotta\b", "have to"), (r"\b(have|has|'ve|'s) have to\b", "must"),
    (r"\b(Mom|Mommy|Mummy)\b", "Mum"), (r"\b(mom|mommy|mummy|momma)(s|'s)?\b", r"mum\2"), (r"\b[Dd]ude\b", "man"), (r"\byou guys\b", "you"), (r"\bYou guys\b", "You"), (r"\bguys\b", "men"), (r"\bguy\b", "man"),
    (r"\bfor (?:quite )?a (?:long |good )?while now\b", "for a long time"), (r"\b(?:for )?quite (?:a while|some time)\b", "for a long time"), (r"\bfor a (?:little |short )?while\b", "for some time"), (r"\bfor a (?:long|good) while\b", "for a long time"),
    (r"\bevery once in a while\b|\bonce in a while\b|\bfrom time to time\b|\bevery now and then\b|\bnow and then\b|\bevery so often\b", "sometimes"), (r"\bafter a while\b", "later"), (r"\bin a (?:little )?while\b", "soon"), (r"\ba (?:little |short )while ago\b", "recently"),
    (r"\b(will|would|'ll|'d) (?:most |very )?likely\b", r"\1 probably"), (r"\b(won't|wouldn't) (?:very )?likely\b", r"probably \1"), (rf"\b(is|are|am|'s|'re|'m) (?:very |most |more than )?likely to\b", "will probably"),
    (r"\b(isn't|aren't|'s not|'re not|'m not|is not|are not|am not) (?:very )?likely to\b|\b(?:is|are|'s|'re) unlikely to\b", " will probably not"), (r"\b(was|were) (?:very |most )?likely to\b", "would probably"), (r"\b(wasn't|weren't) (?:very )?likely to\b|\bw(?:as|ere) unlikely to\b", "would probably not"),
    (r"\b(is|are|was|were|am|'s|'re) (?:most |very )?likely\b(?! that)", r"\1 probably"), (r"^[Mm]ost likely,? (\w)", lambda m: "Probably " + m[1]),
    (r"^((?:Where|What|Who|How|When|Which|Whose|Why|Is|Are|Do|Does|Did|Was|Were)\b.*?),? please\?", r"\1?"),
    (rf"\b(I|I'd|[Ww]e|[Yy]ou|[Hh]e|[Ss]he|[Tt]hey|{NAMED}) ((?:also |always |never |don't |didn't |just |can |can't |could )?)(suspect|assume|presume|bet|gather|figure|reckon|imagine)(s|ed|d)? (?:that )?(?={WHOSE} (?!(?:and|or|of|in|on|at|for|to|from|with)\b)[a-z']+)", lambda m: f"{m[1].removesuffix(chr(39) + 'd')} {m[2]}" + ("think" if not m[4] else "thinks" if m[4] == "s" else "thought") + " that "),
    (r"\bdoubt (?:very |quite )?(?:seriously|much|strongly) (?:that )?", "doubt that "), (r"\bdoubt very much if\b|\bdoubt if\b|\bdoubt whether\b", "doubt that"),
    (r"(?<=[a-z])(,? either)(?=[.!])", " too"), (r"\b[Ww]ould either of you like\b", "Do you want"), (r"\b[Ww]ould you guys like\b", "Do you want"),
    (r"\b(know|understand|see|wonder|ask|asked|asking|knew|understood|knows|me|him|her|us|them|you|explain|explained|remember|say|said) (?:the reason )?why(?=[.,!?]|$)", r"\1 the reason"), (r"\b(the|this|that|main|only|real|one) reason why\b", r"\1 reason"),
    (rf"\b(is|are|was|were|am|'s|'re|'m) (?:absolutely|completely|totally|utterly|extremely|incredibly|terribly|awfully) (?=[a-z])", r"\1 very "), (r"\babsolutely (?=no\b|nothing\b|nobody\b|none\b|every)", ""), (r"\bvery,? very\b", "very"),
    (rf"\b(I|You|[Hh]e|[Ss]he|[Tt]hey|[Ww]e|you|{NAMED}|{NAMED} and {NAMED}) (isn't|aren't|'m not|'re not|'s not|wasn't|weren't|am not|is not|are not|was not|were not) (?:exactly |quite |really |at all |very |entirely |completely |absolutely |so |too )?(?:sure|certain) (?=(?:whether|if|what|who|where|when|why|how|which)\b)", lambda m: f"{m[1]} {'did' if 'w' in m[2] else 'does' if m[2] in ('is not', chr(39) + 's not') or m[2].startswith('isn') else 'do'} not know "),
    (r"\b(I|[Hh]e|[Ss]he|[Ww]e|[Tt]hey|[Yy]ou)('m|'s|'re) not (?:exactly |quite |really |at all |very |entirely |completely |absolutely |so |too )?(?:sure|certain) (?=(?:whether|if|what|who|where|when|why|how|which)\b)", lambda m: f"{m[1]} {'does' if m[2][1] == 's' else 'do'} not know "),
    (r"\b[Ii]'m not (?:really |so |too |very |entirely |at all )?(?:sure|certain|convinced) (?:that )?(?=" + WHOSE + ")", "I do not think that "),
    (r"\b(whether [^.,?!]+?) or not(?=[.,!?]|$)", r"\1"), (r"\bwhether or not\b", "whether"), (r"^((?:Am|Is|Are|Was|Were|Do|Does|Did|Can|Could|Will|Would|Has|Have|Should) [^.,?]+?),? or not\?", r"\1?"),
    (r"^Who do(es)? (\w+) (like|love|trust|prefer|hate|believe|respect|need)(?: (?:more|better|most))?, (\w+) or (\w+)\?", r"Do\1 \2 \3 \4 or \5 more?"),
    (r"^How much (?:is|are) (?!there\b)((?:the|this|that|these|those|a|an|your|my|it|they)\b[^?]*)\?", lambda m: f"What do{'' if m[1].split()[0] in ('these', 'those', 'they') or m[1].split()[-1].endswith('s') and not m[1].endswith('ss') and m[1].split()[0] not in ('this', 'a', 'an') else 'es'} {m[1]} cost?"),
    (r"\b([Hh])ow much (?=(?:did|do|does|will|would|should|must|can) [^?]*\b(?:pay|spend|earn|owe|make|lose|lend|borrow|charge)\b)", r"\1ow much money "), (r"\bhow much (?=(?:I|you|he|she|we|they) (?:paid|spent|earned|owe|owed|earn|earns|pay|spend|lost)\b)", "how much money "),
    (r"\b(?:something|things|anything|a thing|stuff) like (?:that|this)\b", "that"), (r"\b[Ss]uch a thing\b", lambda m: "That" if m[0][0] == "S" else "that"), (r"\bSuch things\b", "Those things"), (r"\bsuch things\b", "those things"), (r"\b(do|does|did|doing|done) so(?=[.,!?]| and\b| but\b| because\b| when\b| if\b| in\b| again\b)", r"\1 that"), (r"^To do so\b", "To do that"),
    (r"\b(live|lives|lived|in|to|from|around|near) (?:in )?the ([A-Z][a-z]+) area\b", r"\1 near \2"), (r"\b(in|to|from|around|near) near\b", "near"),
    (r"\b(in|from|to|at|near|of|of|visited|left) ([A-Z][a-z]+), ([A-Z][a-z]+)(?=[.,!?]|$)", r"\1 \2 in \3"),
    (r"\b(see|sees|saw) no reason (?:why |for )?(I|you|he|she|we|they|[A-Z][a-z]+) should(?:n't| not)\b", lambda m: f"think{'s' if m[1] == 'sees' else ''} that {m[2]} can"), (r"\b(see|sees) no reason (?:why |for )?(I|you|he|she|we|they|[A-Z][a-z]+) should\b", lambda m: f"think{'s' if m[1] == 'sees' else ''} that {m[2]} {'does' if m[2] in ('he', 'she') or m[2][0].isupper() and m[2] != 'I' else 'do'} not have to"),
    (r"\b(regard|consider|see|view)(s|ed)? (the [a-z]+|this|that|it|him|her|them|me|myself|himself|herself|[A-Z][a-z]+|my [a-z]+|his [a-z]+|her [a-z]+) (?:as |to be )(?=(?:a|an|the|my|his|her|our|very|too|serious|important|dangerous|necessary|impossible|stupid|good|bad|safe|unfair)\b)", lambda m: m[0] if m[1] in ("see", "view") and m[2] is None and False else f"think{ {'s': 's', 'ed': ''}.get(m[2], '') }".replace("think", "thought" if m[2] == "ed" else "think") + f" that { {'him': 'he', 'her': 'she', 'them': 'they', 'me': 'I', 'myself': 'I', 'himself': 'he', 'herself': 'she'}.get(m[3], m[3]) } {'are' if m[3] in ('them',) or m[3].endswith('s') and m[3][:3] == 'the' and not m[3].endswith('ss') else 'am' if m[3] in ('me', 'myself') else 'is'} "),
    (r"\b(ask|tell|asked|told|see|saw|help|helped|show|know|say|said|do|did|does|done|doing|heard|hear) (him|her|them|us|me|that|this|it) (?:my|your|him|her|our|them)sel(?:f|ves)(?=[.,!?]|$)", r"\1 \2 alone"),
    (r"\b[Mm]ay God ", lambda m: "I hope that God will "), (r"^May (the [a-z ]+?|you|your [a-z]+|he|she|they|we|all [a-z ]+?) (?=(?:be|have|rest|win|live|find|always|never|come|get|see|bless|give|help)\b)", r"I hope that \1 will "),
    (r"\b([Ii])n there\b", lambda m: "There" if m[1] == "I" else "there"), (r"\b[Ii]n here\b", "here"), (r"\b(?:around|round|over) here\b", "here"), (r"(?<!^)\b(?:over|up|down|out) there\b", "there"), (r"\b(?:somewhere )?(?:close by|nearby)(?=[.,!?]|$)", "near here"), (r"\bnot (?:too |very |so |that )far (?:away )?from\b", "near"),
    (r"\b(look|looks|looked|looking|go|goes|went|throw|threw|jump|jumped|climb|climbed|lean|leaned|gaze|gazed|glanced|staring|stared|run|ran|walk|walked|get|got|came|come)((?: [a-z]+)?) out (?=(?:the|a|my|his|her|our|their) (?:[a-z]+ )?(?:window|door|room|house|car|train|bus|gate)\b)", r"\1\2 out of "),
    (r"\bwhat(?:'s| is) going on\b", "what is happening"), (r"\bWhat(?:'s| is) going on\b", "What is happening"), (r"\bwhat was going on\b", "what was happening"), (r"\bwhat had been going on\b", "what had happened"),
    (r"\b(I|We|we) wish (you|him|her|them|everyone) (?=(?:a|an|the|good|all|every|much|many|success|happiness)\b)", r"\1 hope that \2 will have "),
    (r"\b([Ii])t (doesn't|does not|didn't|did not) (?:really )?matter to (?:me|us|him|her|them|you)\b", r"\1t \2 matter"),
    (r"\ba couple (?=(?!of\b)[a-z]+s\b)", "a couple of "), (r"\ba (?:little )?bit too\b", "too"), (r"\b(?:a (?:little )?bit) (?=more\b|less\b|[a-z]+er\b)", ""), (r"\b(is|are|was|were|am|'s|'re|'m|be|been|feel|feels|felt|look|looks|looked|seem|seems|seemed|sounds|got|get|getting) (?:a (?:little )?bit|kind of|sort of|kinda|somewhat|a little) (?=(?!of\b|too\b|the\b|a\b|an\b|than\b|more\b|better\b|worse\b|time\b|some\b|enough\b)[a-z]+)", r"\1 "),
    (r"\b(a|an) (?:pretty|fairly|quite|rather) (?=[a-z]+ [a-z]+)", "a "), (r"\bquite an? (?=[a-z]+ [a-z]+)", "a "), (r"\bpretty (often|well|much|soon|fast|quickly|badly|early|late|hard)\b", lambda m: {"much": "almost"}.get(m[1], m[1])), (r"\b(some) pretty (?=[a-z]+ [a-z]+s\b)", r"\1 "), (r"\b(?:like|enjoy)(?:s|d|ed)? (?:it |that )?quite\b", "like"),
    (r"\bLet's go (?=(?!to\b|home\b|out\b|and\b|for\b|in\b|on\b|back\b|there\b|now\b|together\b|outside\b|inside\b|with\b|by\b|down\b|up\b|away\b|[a-z]+ing\b)[a-z]+ )", "Let's "), (r"\b(will|can|could|to|must|should|I'll|please|'ll) go (?=(?:see|get|find|ask|help|tell|check|talk|look|buy|do|eat|have|visit|watch|play|wash)\b)", r"\1 "),
    (r"^(?:To tell (?:you )?the truth|To be honest|To put it bluntly|To be frank|Honestly|Frankly|To be fair|Strictly speaking|Generally speaking|In fact|As a matter of fact|You know,|Look|Listen|Hey|Well|OK|Okay|Oh|Wow|Hi|Hello|Actually|Luckily for us|Basically),? (?=[A-Za-z])", ""),
    (r",? (?:to tell (?:you )?the truth|to be honest|in fact|as a matter of fact|honestly|by the way)(?=[.,!?])|, you know(?=[.,!?])", ""), (r"\b(?:actually|honestly|basically|literally) (?=[a-z])", ""), (r"(?<=[a-z]),? (?:actually|though|basically|altogether|at all|whatsoever|after all)(?=[.!?]|$)", ""),
    (r"\b(not|n't|never|no longer)\b([^.,?!]*?) any ?(?:more|longer)(?=[.,!?]| because\b| since\b| and\b| but\b| when\b|$)", r"\1\2 now"), (r"\b(?:someday|some day|one of these days)\b", "one day"), (r"\b(?:at )?any ?time soon\b", "soon"), (r"\banytime\b", "always"), (r"\b(?:sometime|some time) (?=(?:next|this|tomorrow|soon|in|on|before|after)\b)", ""),
    (r"\b(someone|somebody|anyone|nobody|everybody|everyone) else's\b", "other people's"), (r"\b[Uu]pon\b", "on"), (r"\bwherever (?=" + WHOSE + ")", "everywhere where "), (r"\be-mail", "email"), (r"\b(?:all right|alright|okay)\b(?! if\b)", "good"), (r"\b[Aa]nyways?,? ", ""), (r"\b(?:damn|damned|freaking|fucking|bloody) (?=[a-z])", ""),
    (r"\b[Ii]t(?:'s| is| was) (\w+er|(?:more|less) \w+) (here|there|(?:in|at|by|near|on) [^.,?!]+?) than (?:it is )?(here|there|(?:in|at|by|near|on) [^.,?!]+)(?=[.,!?])", lambda m: (one := {"here": "this place", "there": "that place"}.get(m[2]) or m[2].split(" ", 1)[1])[0].upper() + one[1:] + (" are " if one.endswith("s") else " is ") + m[1] + " than " + ({"here": "this place", "there": "that place"}.get(m[3]) or m[3].split(" ", 1)[1])), (r"\b(hide|stay|live|sit|stand|sleep|wait|play|grow|rest|park)(s|d|ed)? where (?=[a-z]+ )", r"\1\2 in the place where "), (r"\b(an?|the|old|deep|gold|salt|iron|silver|diamond) mine\b", r"\1 coal-mine"), (r"\b(is|was|are|were) (?:all )?over(?=[.!?,]|$| when\b| and\b| but\b)", lambda m: {"is": "ends", "are": "end"}.get(m[1], "ended")), (r"\bsun ((?:had |has )?(?:already )?)set\b", lambda m: f"sun {m[1]}{'gone' if m[1] else 'went'} down"), (r"\bsun sets\b", "sun goes down"), (r"\bso as (not )?to\b", lambda m: (m[1] or "") + "to"), (r"\bwith a (?:\w+ )?view (?:of|over) (?=(?:the|a|an|my|our)\b)", "that sees "), (r"\b(the (?:first|last)) to (?=[a-z]+\b)(?!the\b|my\b)", r"\1 person to "), (r"\b(answer(?: to [^.!?]+)?) (is|was) no(?=[.!?])", r"\1 \2 false"), (r"\b(answer(?: to [^.!?]+)?) (is|was) yes(?=[.!?])", r"\1 \2 true"), (r"\b((?:[Pp]hoton|[Ss]unshine|[Ll]aser|[Rr]adiation)s? (?:is|are)) light\b", r"\1 the light"), (r"\band both (?=(?:are|were|is|was|have|had|[a-z]+(?:ed|ep|pt|me|nt))\b)(?!the\b)", "and the two "), (r"\bBoth of (them|us|you)\b", lambda m: {"them": "The two people", "us": "We", "you": "You two"}[m[1]]), (r"\b(?:to )?both of (us|you)\b", r"\1"), (r"\bboth of them\b", "the two"), (r"\ball of (you|us|them|it|this|that)\b", r"\1"), (r"\bAll of (you|us|them)\b", lambda m: {"you": "You all", "us": "We all", "them": "They all"}[m[1]]),
    (r"\b(come|came|comes|coming|go|goes|went|get|got|gets) (home|back) (?=(?:from|to|at|in|on|before|after|until|late|early)\b)", r"\1 \2 "), (r"\bdon't get home until\b", "come home"),
    (r"\b(had|have|has) (?:absolutely )?no idea\b(?: (?=(?:what|who|where|when|why|how|whether|if|which|that)\b))?", lambda m: {"had": "did not know ", "have": "do not know ", "has": "does not know "}[m[1]]), (r"\b(don't|doesn't|didn't) have (?:any idea|a clue|the slightest idea|the faintest idea)\b(?: of)?", r"\1 know"),
    (r"\b(was|were|got|get|gets|been|be) (?:fired|sacked|laid off)(?=[.,!?]|$| (?:from|by|for|because|yesterday|last|today)\b)", lambda m: {"was": "lost the job", "were": "lost the job", "got": "lost the job", "get": "lose the job", "gets": "loses the job", "been": "lost the job", "be": "lose the job"}[m[1]]), (r"\b(fired|sacked) (?=(?:me|him|her|us|them|you|[A-Z][a-z]+|the [a-z]+|my [a-z]+|his [a-z]+)\b)", "dismissed "),
    (r"\b(hand|hands|handed|pass|passed) (me|him|her|us|them|you|[A-Z][a-z]+) (?=(?:a|an|the|my|his|her|your|some|this|that|their|our) )", lambda m: {"hand": "give", "hands": "gives", "handed": "gave", "pass": "give", "passed": "gave"}[m[1]] + f" {m[2]} "), (r"\bhanded (it|them|over|the [a-z]+) ", r"gave \1 "),
    (r"\b(is|are|was|were|am|'s|'re|'m) headed (?:to|for|towards?)\b", r"\1 going to"), (r"\bheading (?:to|for|towards?)\b", "going to"), (r"\b(head|heads|headed) (?:to|for|towards?) (?=(?:the|a|my|his|her|our|their|work|school|[A-Z]))", lambda m: {"head": "go", "heads": "goes", "headed": "went"}[m[1]] + " to "), (r"\b(is|are|was|were|be) based on\b", lambda m: ("came" if m[1] in ("was", "were") else "comes" if m[1] == "is" else "come") + " from"),
    (r"\b(figure|figures|figured|figuring) (?:it |that |this )?out\b", lambda m: {"figure": "understand", "figures": "understands", "figured": "understood", "figuring": "understanding"}[m[1]]), (r"\b(is|are|was|were|am|'s|'re|'m|been|started|start) dating\b", lambda m: {"started": "began to love", "start": "begin to love", "been": "been together with"}.get(m[1], m[1] + " together with")),
    (r"\bsooner or later\b", "one day"), (r"\bno sooner\b", "just"), (r"\bsooner\b", "earlier"), (r"\b[Ee]specially\b,?", "most of all"), (r"\bfully\b", "completely"), (r"\bapart from\b", "except"), (r"\b(fall|falls|fell|falling) apart\b", lambda m: {"fall": "break", "falls": "breaks", "fell": "broke", "falling": "breaking"}[m[1]]), (r"\bahead of time\b", "early"), (r"\bahead of\b", "before"), (r"\b[Gg]o ahead\b", "Begin"), (r"\bthroughout\b", "during"),
    (r"\blots and lots of\b|\ba whole lot of\b|\b(?:hundreds|thousands|millions|dozens) (?:and (?:hundreds|thousands|millions) )?of\b", "many"), (r"(?:\b(?:is|was|are|were|am|got|gets?)|'m|'s|'re) married to\b", lambda m: (" " if m[0][0] == "'" else "") + "married"), (r"\ba whole lot\b|\blots\b(?! of)", "a lot"), (r"\b(?:the )?whole lot\b", "everything"), (r"\ba lot (?=(?:more|less|better|worse|[a-z]+er)\b)", "much "), (r"\b[Ww]hat else\b", lambda m: m[0][0] + "hat more"), (r"\b(nothing|something|anything|everything) else\b", lambda m: {"nothing": "no other thing", "something": "another thing", "anything": "another thing", "everything": "all other things"}[m[1]]), (r"\b[Ss]omewhere else\b|\belsewhere\b", "in another place"), (r"\bnowhere else\b", "in no other place"), (r"\banywhere else\b", "in another place"), (r"\banywhere\b", "somewhere"), (r"\b(?:someplace|somewhere) else\b", "in another place"), (r"\bsomeplace\b", "somewhere"), (r"\bor else\b", "otherwise"), (r"\bafterwards?\b", "later"), (r"\bbeforehand\b", "before"), (r"\bper (day|week|month|year|hour)\b", r"every \1"), (r"\bactual (?=[a-z])", "real "), (r"\bcolored\b", "coloured"), (r"\bmerely\b", "only"), (r"\brepeatedly\b", "often"), (r"\bincreasingly\b", "more and more"), (r"\b(?:whilst|whereas)\b", "while"), (r"\bvia\b", "through"), (r"\bregarding\b", "about"), (r"\bamongst\b", "among"), (r"\bunderneath\b", "under"), (r"\blet alone\b", "and also not"), (r"\bgood-bye\b", "goodbye"), (r"\bthe (fifth|sixth|seventh|eighth|ninth|tenth) (?=[a-z]+)", lambda m: "number-" + m[1] + " ") if False else (r"\bgoodnight\b", "good night"),
    (r"\b(get|gets|got|getting) rid of\b", lambda m: {"get": "throw away", "gets": "throws away", "got": "threw away", "getting": "throwing away"}[m[1]]), (r"\b[Rr]ather than\b", "and not"), (r"\bmore ([a-z]+) than ([a-z]+)(?=[.!?]|$)", lambda m: m[0] if m[2] in ("before", "usual", "ever", "me", "you", "him", "her", "us", "them", "mine", "yours", "expected", "that", "this", "now", "necessary", "money", "enough", "most", "others", "one", "normal", "people") or m[2].endswith("s") or m[2] in NUMBERS else f"not {m[2]}, but {m[1]}"),
    (r"^Since when (do|does|did|have|has|is|are) ", r"How long \1 "), (r"\b([Ii])n spite of\b", lambda m: "Despite" if m[1] == "I" else "despite"), (r"\bin order (?:not )?to\b", lambda m: "so as not to" if "not" in m[0] else "to"),
    (r"\b(is|are|was|were|am|be|'s|'re|'m) willing to do\b", lambda m: f"{'would' if m[1][0] == 'w' else ' will'} do"),
    (r"\b(is|are|was|were|am|'s|'re|'m) supposed to\b", lambda m: "should" if m[1][0] != "w" else "had to"), (r"\b(is|are|was|were) able to\b", lambda m: "can" if m[1][0] != "w" else "could"),
]

EARLY = [
    (rf"\b(?:a little|a bit of|some|good|fluent) (?=(?:{LANGUAGES})(?=[.,!?]| and\b| at\b| in\b| from\b| with\b))", ""),
    (r"\b(?:a little|a bit|slightly) (?=(?:better|worse|[a-z]+ier|older|younger|taller|smaller|bigger|larger|longer|shorter|warmer|colder|cheaper|faster|slower|higher|lower|weaker|stronger|louder|quieter|darker|lighter|hotter|cooler|thinner|fatter|nicer|harder|more [a-z]+)\b)", ""),
    (r"\b(I|[Hh]e|[Ss]he) felt ((?:much )?)better\b", r"\1 was \2healthier"), (r"\b([Hh]e|[Ss]he) feels ((?:much )?)better\b", r"\1 is \2healthier"),
    (r"^(?:Could|Can|May) (I|we) (?:please )?(?:have|get) ([^?]+?)(?:,? please)?\?", r"\1 would like \2."),
    (r"(?<=[a-z,] )([Ii])t (looks|looked) like (rain|snow)\b", lambda m: f"{'M' if m[1] == 'I' else 'm'}aybe it {'will' if m[2] == 'looks' else 'would'} {m[3]}"),
    (r"\b(?:this|that|the) ([a-z]+) in a (larger|bigger|smaller) size\b", r"a \2 \1"),
    (r"\b[Ii]t (is|was) ((?:almost |nearly )?)closing time\b", r"the shop \1 \2closed"),
    (r"\b(are|were) (?:both )?the same age(?! as)\b", r"\1 equally old"),
    (r"\b(am|is|are|was|were) the same age as\b", r"\1 as old as"),
    (r"\b(a woman|a man|someone|somebody|[Hh]e|[Ss]he|I|[Ww]e|[Tt]hey) (have|has|had) been (friends|married|neighbours|a couple|enemies)([^.,?!]*?) since (?=(?:I|he|she|we|they|you) (?:was|were)\b)", r"\1 became \3\4 when "),
    (r"\b([Ww])e(?:'ve) been (friends|married|neighbours|enemies)([^.,?!]*?) since (?=(?:I|he|she|we|they|you) (?:was|were)\b)", r"\1e became \2\3 when "),
    (r"\bwhen (I|he|she|we|they|you) (was|were) (six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|\d+)(?=[.,!?])", r"when \1 \2 \3 years old"),
    (r"\blay(?:ing)? (eggs|an egg)\b", lambda m: ("making " if "ing" in m[0] else "make ") + m[1]), (r"\blays (eggs|an egg)\b", r"makes \1"), (r"\blaid ((?:[a-z]+ )?eggs?)\b", r"made \1"),
    (r"\b(I|[Yy]ou|[Hh]e|[Ss]he|[Ww]e|[Tt]hey) (am|is|are|was|were) (completely |totally |really |)worn out\b", r"\1 \2 exhausted"),
    (r"\b(is|are|was|were) (?:completely |totally |)worn out\b", r"\1 old and broken"),
    (r"\b(spen[dt]s?) (more|less) time ([a-z]+ing) than ([a-z]+ing)\b", lambda m: (does := {"spent": "did", "spends": "does"}.get(m[1], "do")) and ", but ".join(f"{does} {'' if much else 'hardly '}{'catch fish' if one == 'fishing' else 'BASE:' + one}{' a lot' if much else ''}" for one, much in ((m[3], m[2] == "more"), (m[4], m[2] == "less")))),
    (r"\b(lost|lose|loses)\b([^.,?!]*) by (one|two|three|four|five|six|seven|eight|nine|ten|\d+) (goals?|points?)(?=[.,!?])", r"\1\2, and the difference was \3 points"),
    (r"\b(win|won|wins|lose|lost|loses|play|played|reach|reached) the final(?=[.,!?]| and| against| on| in)", r"\1 the last match"),
    (r"\b[Hh]ow many times (?:a|an|per|each|every) (day|week|month|year) ([^?]+)\?", r"How often \2 every \1?"),
    (r"\bgo running\b", "run"), (r"\bgoes running\b", "runs"), (r"\bwent running\b", "ran"),
    (r"\bhalf an hour\b", "thirty minutes"),
    (r"\b([Ee]very|[Ll]ast|[Tt]his|[Nn]ext) Christmas\b", r"\1 winter at the holiday"),
    (r"\b(at|over|for|before|after|until) Christmas\b", r"\1 the winter holiday"), (r"\bChristmas\b(?! \w+s?\b)", "the winter holiday"),
    (r"\b(pay|pays|paid|paying)\b([^.,?!]*?) in cash\b", r"\1\2 with cash"), (r"\bby (?:credit |debit |bank )?card\b", "with a credit-card"),
    (r"\bthan the last one\b", "than the previous one"),
    (r"\b(has|have) never been (?:out|outside)(?: of)? (?=[A-Z])", r"\1 never left "), (r"\bhad never been (?:out|outside)(?: of)? (?=[A-Z])", "had never left "),
    (rf"\b(my|your|his|her|our|their|the) ({LANGUAGES}) (homework|lesson|lessons|teacher|class|exam|test|book)\b", r"\1 language \3"),
    (r"\b(was|were) going to ([a-z]+ [^.?!]*?),? but\b", lambda m: f"wanted to {m[2]}, but"),
    (r"\b(called|calls|call) to (?=(?:thank|say|ask|tell|invite|complain|apologize|congratulate|wish)\b)", lambda m: {"called": "phoned", "calls": "phones", "call": "phone"}[m[1]] + " to "),
    (r"\bthe finish(?:ing)? line\b", "the end of the race"), (r"\b(cross|crosses|crossed) the end of the race\b", lambda m: {"cross": "reach", "crosses": "reaches", "crossed": "reached"}[m[1]] + " the end of the race"),
    (r"\ball the way(?=[.,!?])", "all the time"),
    (r"\b(visit\w*|help\w*)( [^.,?!]*?)\b(him|her|them)\b([^.,?!]*) and (do|does|did) (?:his|her|their) (shopping|homework|laundry|cooking|cleaning)\b", r"\1\2\3\4 and \5 the \6 for \3"),
    (r"\b(gave|give|gives) (me|you|him|her|us|them) (two|three|four|five|six|seven|eight|nine|ten|\d+)(?=[.,!?]| and\b| but\b)", r"\1 \3 to \2"),
    (r"\b(live|lives|lived|is|are|was|were) (two|three|four|five|six|a few|\d+) (streets|houses|doors) (?:away )?from (me|us)\b", lambda m: f"{m[1]} near {m[4]}, and there {'were' if m[1] in ('lived', 'was', 'were') else 'are'} {m[2]} {m[3].replace('doors', 'houses')} between us"),
    (r"^((?:All |Many |Most )?[A-Z]?[a-z]+s) (are|were) ([a-z]+er|more [a-z]+) ((?:at|in|on) (?:the|a) [a-z]+) than (?=(?:at|in|on) (?:the|a) [a-z]+[.!])", lambda m: f"{m[1]} {m[4]} {m[2]} {m[3]} than {m[1][0].lower()}{m[1][1:]} that {m[2]} "),
    (rf"(?<=\w)( is| are| was| were| am| be| been|'s|'m|'re| isn't| aren't| wasn't| weren't)((?: not| also| half| really| probably| actually)?) ({'|'.join(ORIGIN)})(?=[.,!?]|$| and\b| but\b| or\b| because\b| by birth\b)", lambda m: f"{m[1]}{m[2]} from {ORIGIN[m[3]]}"),
    (rf"^((?:Is|Are|Was|Were|Am) (?:(?:the|my|your|his|her|our|their|this|that) [a-z]+|[A-Za-z]+)) ({'|'.join(ORIGIN)})(?=\?)", lambda m: f"{m[1]} from {ORIGIN[m[2]]}"),
    (r"\b(feel|feeling|feels|felt) all ?right\b", r"\1 well"),
]


MULTI = [(rf"half past ({OCLOCK})", lambda m: clock(30, m[1])), (rf"(?:a )?quarter past ({OCLOCK})", lambda m: clock(15, m[1])), (rf"(?:a )?quarter to ({OCLOCK})", lambda m: clock(-15, m[1])),
         (rf"(five|ten|twenty|twenty-five)(?: minutes)? past ({OCLOCK})", lambda m: clock(HOURS[m[1]], m[2])), (rf"(?<=at )(five|ten|twenty|twenty-five) to ({OCLOCK})", lambda m: clock(-HOURS[m[1]], m[2])),
         (r"(\d\d?):(\d\d)", lambda m: clock(int(m[2]), m[1])),
         (rf"(page|room|chapter|number|lesson|floor|platform|gate|bus|step|table|line|seat|exercise|question|level|channel) ({OCLOCK}|\d+)", r"\1 rank-\2"),
         (r"would (you|he|she|they) rather ([a-z]+(?: [a-z]+)*?) or ([a-z]+[^?]*)(?=\?)", r"do \1 want to \2 or \3"),
         (r"one after (?:another|the other)(?=[.,!?]|$)", "in a row"), (r"(but|and) (I|you|he|she|it|we|they) never (did|do|does)(?=[.,!?]|$)", r"\1 \2 \3 not"),
         (r"not only did (I|you|he|she|it|we|they) ([^,]+), (?:but )?(I|you|he|she|it|we|they) also", r"\1 did \2, and \3 also"), (r"than ever(?: before)?(?=[.,!?]|$)", "than before"),
         (r"(turn|turns|turned|turning) ((?:the|a|an|my|your|his|her|our|their) (?:[a-z]+ )?[a-z]+|me|him|her|it|them|us) into(?= (?:a|an|stone|gold|ice|water|wine|dust|birds|frogs|animals)\b)", lambda m: {"turn": "make", "turns": "makes", "turned": "made", "turning": "making"}[m[1].lower()] + f" {m[2]} become"),
         (r"the best way to ([^,.?!]+?) is to ([^,.?!]+)", r"if you want to \1, it is best to \2"),
         (r"((?:[a-z]+ )?[a-z]+s) need ([a-z]+(?:(?:,| and|, and) [a-z]+)*) to (grow|live|survive|breathe)", r"\1 can not \3 without \2"), (r"((?:the|a|an|every) (?:[a-z]+ )?[a-z]+) needs ([a-z]+(?:(?:,| and|, and) [a-z]+)*) to (grow|live|survive|breathe)", r"\1 can not \3 without \2"),
         (rf"by (a|{OCLOCK}|\d+) goals?", r"by \1 points"), (r"(fire|fires|fired|firing)(?= (?:half|most|all|some|many|two|three|\d+|the|a|an|his|her|its|their|my|our)(?: of)?(?: (?:the|his|her|its|their|my|our))?(?: [a-z]+)? (?:workers?|employees?|staff|people|manager|cook|teacher|driver|secretary)\b)", lambda m: {"fire": "dismiss", "fires": "dismisses", "fired": "dismissed", "firing": "dismissing"}[m[1].lower()]),
         (r"(go|goes|went|gone|going|come|comes|came|drive|drives|drove|walk|walks|walked|get|gets|got) to work(?=[.,!?]|$| (?:by|on|at|every|because|today|yesterday|with|in|early|late)\b)", r"\1 to the workplace"),
         (r"((?:the|a|an|my|your|his|her|our|their) [a-z]+) (?:himself|herself|myself|yourself|themselves|ourselves)(?=[.!?]|$)", r"\1 alone"),
         (r"(name|names|named) ((?:the|a|an|my|your|his|her|our|their) (?:ship|boat|street|city|town|village|island|star|planet|school|hospital|bridge|mountain|river|flower)) after ((?:a|an|the|his|her|my|their|our) (?:[a-z]+ )?[a-z]+)(?=[.,!?]|$)", lambda m: f"{({'name': 'give', 'names': 'gives', 'named': 'gave'})[m[1].lower()]} {m[3]}'s name to {m[2]}"),
         (r"(look|looks|looked|looking) for work", r"\1 for a job"), (r"one by one(?=[.,!?]|$)", "in a row"),
         (r"(rise|rises|rose|fall|falls|fell|heat|heats|heated|boil|boils|boiled|melt|melts|melted|freeze|freezes|froze|burn|burns|burned) (at|to) ((?:[a-z]+ ){1,3}|[\d.]+ )degrees", r"\1 \2 \3heat-units"), (r"hardworking", "hard-working"),
         (r"((?:[a-z]+ed|took|lost|sold|stole|gave away|broke|found) )everything (I|you|he|she|we|they) (?:owned|had|have|has|own|owns|possessed)(?=[.,!?]|$)", lambda m: m[1] + "all " + {"I": "my", "you": "your", "he": "his", "she": "her", "we": "our", "they": "their"}[m[2]] + " things"),
         (r"(prevented|stopped|kept|prevents|stops|keeps|(?:will|would|can|could) (?:prevent|stop|keep)) ((?:(?:the|a|an|my|your|his|her|our|their) )?[a-z]+(?: [a-z]+)??) from (?=[a-z]+ing\b)([a-z]+)", lambda m: (m[1].split()[0] + " not" if " " in m[1] else "does not" if m[1].endswith("s") else "did not") + (f" allow her to BASE:{m[3]}" if m[2] == "her" else f" let {m[2]} BASE:{m[3]}")),
         (r"had (I|you|he|she|it|we|they) (known|seen|heard|asked|told|been|had|come|listened|waited|gone)( [^,]+)?,(?= (?:I|you|he|she|it|we|they) )", r"if \1 had \2\3,"), (r"if only (I|you|he|she|we|they|it) (could|had|were|was|knew)", r"I wish \1 \2"),
         (r"there(?:'s| is| was) no (?:point|use|sense) in (?=[a-z]+ing\b)([a-z]+)", r"it is useless to BASE:\1"), (r"(insists|insisted|insist) on (?=[a-z]+ing\b)([a-z]+)", lambda m: {"insists": "wants", "insisted": "wanted", "insist": "want"}[m[1].lower()] + f" very much to BASE:{m[2]}"),
         (rf"on the ([a-z-]+) of (January|February|March|April|May|June|July|August|September|October|November|December)", r"on the \1 day of \2"), (r"must be at work", "is certainly at work"), (r"someone else(?!')", "another person"), (r"something else", "another thing"), (r"(nobody|no one) else", "nobody"),
         (r"(?:has |have |had )?(?:dried|dries|dry|drying) up", lambda m: "becomes dry" if "dries" in m[0].lower() else "became dry" if "dried" in m[0].lower() else "become dry"),
         (rf"(lasted|lasts|last) (?:for )?((?:about |only |almost )?(?:a|an|{OCLOCK}|\d+|many|several|a few|a long)(?: [a-z]+)? ?(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?|time))", lambda m: {"lasted": "continued", "lasts": "continues", "last": "continue"}[m[1].lower()] + f" for {m[2]}"),
         (rf"it took (?:me|you|him|her|us|them) ((?:about |only |almost )?(?:a|an|{OCLOCK}|\d+|many|several|a few|a long)(?: [a-z]+)? ?(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?|time))(?=[.!]|$)", r"it continued for \1"),
         (r"(play|plays|played|sing|sings|sang|cook|cooks|cooked|dance|dances|danced|speak|speaks|spoke|run|runs|ran|swim|swims|swam|draw|draws|drew|write|writes|wrote|know|knows|knew|drive|drives|drove) ((?:[a-z]+ ){0,3})better than (?:anyone|anybody|everyone|everybody)(?: else)?", r"\1 \2best"),
         (r"there (seems|seemed) to be", lambda m: "maybe there " + ("is" if m[1] == "seems" else "was")), (r"(?:hardly|scarcely|barely) (?:anyone|anybody)", "few people"), (r"(?:nearly|almost) all(?: of)? the", "most of the"),
         (r"((?:roof|ceiling|bridge|wall|tunnel|house)(?: of (?:the|a|an|my|our|their|his|her) (?:[a-z]+ )?[a-z]+)?) (?:fell|falls|has fallen|had fallen) (?:in|down)", r"\1 collapsed"),
         (r"(a|an|the|his|her|my|your|their|our) ((?:[a-z]+ )?(?!is |are |was |were |been |it |be )[a-z]+) made (?:out )?of (gold|silver|wood|stone|glass|paper|steel|iron|leather|plastic|ice|wool|clay|snow|metal)", r"\1 \3 \2"),
         (r"over there", "there"), (r"(?<=thing )will be (?:fine|all right|alright|okay|ok)", "will be good"), (r"why (?:don't we|do we not|do not we) ([^?]+)(?=\?)", r"LETUS \1"), (r"(is not|isn't|are not|aren't) (mine|yours|hers|his|ours|theirs), it(?:'s| is)", r"\1 \2, and it is"),
         (r"the (Romans|Greeks|Germans|Americans|Italians|Egyptians|Russians|Vikings|Indians|Africans|Europeans|Turks|Arabs|Persians|Spaniards)", "the people"),
         (r"how much (I|you|he|she|it|we|they|(?:the|my|your|his|her|our|their) [a-z]+) (love|loves|loved|like|likes|liked|hate|hates|hated|miss|misses|missed|need|needs|needed|trust|trusts|trusted|enjoy|enjoys|enjoyed|respect|respects|respected|admire|admires|admired)", r"whether \1 howmuchly \2"),
         (r"how much (do|does|did) (I|you|he|she|it|we|they|(?:the|my|your|his|her|our|their) [a-z]+) (love|like|hate|miss|need|trust|enjoy|respect|admire)", r"\1 \2 howmuchly \3"),
         (r"(listen|listens|listened|listening) to (me|you|him|her|us|them|(?:the|my|your|his|her|our|their) [a-z]+)(?= (?:play|sing|talk|speak|breathe|snore|laugh|argue)(?:ing)?\b)", lambda m: {"listen": "hear", "listens": "hears", "listened": "heard", "listening": "hearing"}[m[1].lower()] + f" {m[2]}"),
         (r"(turn|turns|turned|turning) back(?=[.,!?]|$| (?:and|but|because|before|when|to)\b)", lambda m: {"turn": "go", "turns": "goes", "turned": "went", "turning": "going"}[m[1].lower()] + " back"), (r"(my|your|his|her|our|their) own life", r"\1 life"),
         (rf"(children|people|kids|boys|girls|men|women|adults|visitors|students) (under|below|over|above) ({OCLOCK}|sixteen|eighteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|\d+)", lambda m: f"{m[1]} who are {'less' if m[2] in ('under', 'below') else 'more'} than {m[3]} years old"), (r"(travel|travels|enter|enters|eat|eats|swim|swims|go in|get in) (?:for )?free(?=[.,!?]|$)", r"\1 without paying"),
         (r"(have|has|had) nothing to (eat|drink|wear|do|sell|read|say) (?:but|except) ([a-z]+(?: and [a-z]+)?)", r"\1 only \3 to \2"),
         (r"(police|officials|the (?:[a-z]+ )?[a-z]+) (said|announced|reported) on (Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) that", lambda m: f"on {m[3]} {m[1].lower()} said that"), (r"(take|takes|took|taking) (me|you|him|her|us|them) away", lambda m: {"take": "lead", "takes": "leads", "took": "led", "taking": "leading"}[m[1].lower()] + f" {m[2]} away"),
         (r"(tell|tells|told|telling)((?: me| him| her| us| them| you)?) (?:a lie|lies)", lambda m: {"tell": "lie", "tells": "lies", "told": "lied", "telling": "lying"}[m[1].lower()] + (" to" + m[2] if m[2] else "")),
         (r"(a|the|his|her|my|your|their|no|some|these|big|white|such) (lie|lies)", lambda m: f"{m[1]} falsehood{'s' if m[2] == 'lies' else ''}"),
         (r"(a|an) ((?:[a-z]+ )*?)([a-z]+) of (mine|yours|hers|ours|theirs|his)(?=[.,!?]| )", lambda m: {"mine": "my", "yours": "your", "hers": "her", "ours": "our", "theirs": "their", "his": "his"}[m[4].lower()] + f" {m[2]}{m[3]}"),
         (r"it (?:is|was) the first time(?: that)?(?= (?:I|you|he|she|it|we|they) (?:have|has|had)\b)", "for the first time"), (r"feel better(?=[.,!?]| soon| now)", "become healthier"), (r"feels better(?=[.,!?]| now)", "becomes healthier"), (r"felt better(?=[.,!?])", "became healthier"),
         (r"feeling better(?=[.,!?]| now)", "becoming healthier"), (r"(sing|dance|swim|cook|play|speak|drive|run|write|draw|paint|read|sings|dances|swims|cooks|plays|speaks|drives|runs|writes|draws|paints|reads|sang|danced|swam|cooked|played|drove|ran|wrote|sleep|sleeps|slept) as well as", r"\1 as skillfully as"),
         (r"how far is it to", "how far is"), (r"how far is it from ([^?]+?) to ([^?]+)", r"how far is \2 from \1"),
         (r"(go|goes|went|gone|going) camping", lambda m: {"go": "camp", "goes": "camps", "went": "camped", "gone": "camped", "going": "camping"}[m[1].lower()]), (r"ever since(?=[.,!?]|$)", "since then"), (r"(?:since|from) then(?: on)?(?=[.,!?]|$)", "now"),
         (r"(make|makes|made|making) a (?:phone )?call", lambda m: {"make": "call", "makes": "calls", "made": "called", "making": "calling"}[m[1].lower()] + " someone"),
         (r"(them|us|you) all(?=[ .,!?])", r"\1"), (r"(that (?:[a-z]+ ){1,4})(?:myself|yourself|himself|herself|ourselves|themselves)(?=[.,!?])", lambda m: m[1] + "alone"), (r"(offer|offers|offered|give|gives|gave|given|need|needs|needed) ((?:[a-z]+ )?)a lift", r"\1 \2a ride"),
         (r"with joy(?=[.,!?]|$)", "happily"), (r"at first", "at the beginning"), (r"since then", "after that"), (r"(name|names|named) ((?:[a-z]+ )?[a-z]+) after(?= (?:a|an|the|his|her|my|their|our) )", lambda m: {"name": "give", "names": "gives", "named": "gave"}[m[1].lower()] + f" {m[2]} the name of"), (r"all (my|your|his|her|our|their) (?:life|lives)", r"since \1 birth"), (r"speak up", "speak louder"), (r"out of order", "broken"), (r"in case", "because maybe"), (r"all of (us|them|you)", lambda m: {"us": "we", "them": "they", "you": "you"}[m[1]] + " all"),
         (r"(two|three|four|some|many|most|one|none|all|both) of (?:which|whom)", r"and \1 of them"), (r"(do|does|did|doing|done) the (?:dishes|washing-up)", lambda m: {"do": "wash", "does": "washes", "did": "washed", "doing": "washing", "done": "washed"}[m[1].lower()] + " the dishes"),
         (r"whose turn is it to ([^?.!,]+)", r"who must \1 now"), (r"it(?:'s| is) (my|your|his|her|our|their) turn to ([^?.!,]+)", lambda m: {"my": "I", "your": "you", "his": "he", "her": "she", "our": "we", "their": "they"}[m[1].lower()] + f" must {m[2]} now"),
         (r"(took|take|takes|for|in) ((?:me |you |him |her |us |them )?)ages", r"\1 \2a long time"), (r"the way to work", "the way to the workplace"), (r"(?:'d| would) love to", " would like to"),
         (r"(is|was|are|were|be|been) missing(?! [a-z])", r"\1 absent"), (r"yet(?= (?:which|what|where|who|how|whether|if) )", ""), (r"((?:have|has|had) (?:no|any) \w+) left", r"\1"), (r"(run|runs|ran|running) after(?= (?:him|her|them|it|me|us|you|the|a|an)\b)", lambda m: {"run": "chase", "runs": "chases", "ran": "chased", "running": "chasing"}[m[1].lower()]), (r"(get|gets|got|gotten|getting) lost", lambda m: {"get": "lose", "gets": "loses", "getting": "losing"}.get(m[1].lower(), "lost") + " the way"), (r"hide and seek", "hide-and-seek"),
         (r"(put|puts|bring|brings|brought|take|takes|took) (the [a-z]+|it|them|that|this) back where", r"\1 \2 back to the place where"),
         (r"(I|you|he|she|it|we|they|someone|somebody|something|(?:the|my|your|his|her|our|their) [a-z]+) must have(?= [a-z]+(?:en|ed|ne|ade|ot|ost|ent|ept|old|aid|ft|ought|aught|un|it|ut)\b)", r"\1 has certainly"),
         (r"(I'll|you'll|he'll|she'll|it'll|we'll|they'll|will|won't|be|am|is|are|was|were|I'm|he's|she's|we're|they're|you're) back(?= in [a-z0-9]+ (?:second|minute|hour|day|week|month|year)s?| soon| now| tomorrow| tonight| by |[.!?,]|$)", r"\1 here again"),
         (r"(I'll|you'll|he'll|she'll|it'll|we'll|they'll|will|won't) be back(?= in [a-z0-9]+ (?:second|minute|hour|day|week|month|year)s?| soon| now| tomorrow| tonight| by |[.!?,]|$)", r"\1 be here again"),
         (r"(more|less|fewer)( [a-z ]+?)? than (?:before|earlier|in the past)", r"\1\2 now"), (r"([a-z]+er) than (?:before|earlier|in the past)", r"\1 now"),
         (r"(every|each) time(?= (?:I|you|he|she|it|we|they|someone|somebody|the|my|your|his|her|our|their|a|an)\b)", "whenever"),
         (r"a (?:little )?bit more(?= [a-z])", "some more"), (r"a little more(?= [a-z])", "some more"), (r"all over(?= (?:the|my|your|his|her|our|their|it)\b)", "everywhere in"), (r"for all of (us|you|them)", r"for \1"),
         (r"(pull|pulled|pulling|pulls) down", lambda m: {"pull": "demolish", "pulled": "demolished", "pulling": "demolishing", "pulls": "demolishes"}[m[1].lower()]),
         (r"(tear|tore|torn|tearing) down", lambda m: {"tear": "demolish", "tearing": "demolishing"}.get(m[1].lower(), "demolished")), (r"indoors", "inside"), (r"(ran|walked|flew|jumped|climbed|run|walk|fly|jump|climb|runs|rushed) in(?= and\b|[.,!?]|$)", r"\1 inside"), (r"outdoors", "outside"),
         (r"(my|your|his|her|our|their) late(?= (?:wife|husband|father|mother|brother|sister|son|daughter|uncle|aunt|friend|grandfather|grandmother)\b)", r"\1 dead"),
         (r"there (?:is|was|are) no need(?= to )", "nobody has"), (r"the one(?= who )", "the person"), (r"(break|breaks|broke|broken|breaking) in(?:to| to)(?= (?:the|a|an|my|your|his|her|our|their) (?:\w+ )?(?:house|shop|flat|apartment|car|office|bank|museum|building|garage|school|store|room|home|cafe|factory)\b)", lambda m: {"break": "burgle", "breaks": "burgles", "breaking": "burgling"}.get(m[1].lower(), "burgled")),
         (r"(smell|smells|smelled|look|looks|looked|sound|sounds|sounded|feel|feels|felt) like(?= (?:someone|somebody|something|it|he|she|they|we|you|I|the \w+|my \w+|his \w+|her \w+) (?:is|are|was|were|has|had|have|will)\b)", r"\1 as if"), (r"(as if (?:I|he|she|it|they|we|you)) were", lambda m: m[1] + (" am" if m[1].endswith("I") else " is" if m[1].split()[-1] in ("he", "she", "it") else " are")),
         (r"there used to be", "in the past there was"), (r"any of(?= (?:them|us|you|these|those)\b)", ""),
         (r"which of (?:these|those|the|my|your|his|her|our|their) ([a-z]+?)(?:(?<=[sxh])es|s) (is|was|did|do|does)", r"which \1 \2"),
         (r"in the middle of nowhere", "very far away"),
         (r"lies(?= (?:are|were|can|will|do|hurt)\b)", "falsehoods"),
         (r"what time it (is|was)", r"the time"), (r"(am|is|are|was|were|be|been|get|got|gets|getting|become|became)( not)? used to", r"\1\2 accustomed to"),
         (r"(am|is|are|was|were|be|been|not|nor [a-z ]+? was) on time", r"\1 punctual"), (r"on time(?=[.,!?]| and\b|$)", "punctually"), (r"(told|asked|ordered) (him|her|me|us|them|you) to(?=[.,?!]|$)", r"ordered \2"),
         (r"(has|have|had) ([^,.;?!]+?),? but no(?= [a-z])", r"\1 \2, but \1 no"), (r"(have|has|had) just(?= [a-z])", r"\1 recently"), (r"not ([^,.;?!]+?) yet(?=[.,!?]|$)", r"not \1 now"), (r"yet(?=\?)", "already"),
         (r"(nobody|nothing|never|no-one|not) ([^,.;?!]+?) (?:any ?more|any longer)(?=[.,!?]|$)", r"\1 \2 now"),
         (r"out of", "out-of"), (r"in front of", "in-front-of"), (r"next to|close to|by the side of|at the side of", "near"), (r"on top of", "above"), (r"because of", "because-of"), (r"instead of", "without"), (r"as soon as", "when"),
         (r"even though", "although"), (r"even if", "if"), (r"in order to", "to"), (r"so that", "so-that"), (r"each other|one another", "each-other"), (r"no one", "nobody"), (r"(?:a lot|lots|plenty|a great deal|a number|dozens|hundreds|thousands|millions|billions) of", "many"), (r"(?:go|goes|went|gone|going|come|came|ran|run) out(?! of| to)", lambda m: m[0][:-3] + "outside"), (r"a (?=lot\b)", "a-"),
         (r"a few", "few"), (r"a little bit|a bit", "a-bit"), (r"a little(?=[.,!?]|$)", "a-little"), (r"at last|in the end", "at-last"), (r"at once|right away|immediately", "now"), (r"as well as", "and"), (r"as well", "also"), (r"what an?", "a"), (r"not only ([^,.;]+?),? but(?: also)?(?= [a-z])", r"\1 and also"), (r"(?:looks?|looking|looked) forward to(?= (?:the|a|an|my|your|his|her|our|their|it|this|that)\b)", "hope for"),
         (r"which ones?(?! of)", "which thing"), (r"right now", "now"), (r"(go|goes|went|gone|going) for a (swim|walk|run|drive|ride|hike|jog)", r"\1 to \2"), (r"except (?:on|in|at|for)", "without"), (r"(do|does|did) not mind", r"\1 not hate"),
         (r"never ([^.?!,]+?) before(?=[.?!,]|$)", r"never \1"), (r"straight (?:on|ahead)", "straight"),
         (r"(?:hand|pass) (me|him|her|us|them)", r"give \1"), (r"(?:handed|passed) (me|him|her|us|them)", r"gave \1"), (r"turn (left|right)", r"turn to the \1-side"), (r"turned (left|right)", r"turned to the \1-side"),
         (r"(on|to) the (left|right)(?: side)? of", r"on the \2-side of"), (r"(on|to) the (left|right)(?: side)?(?=[.,!?]| and\b|$)", r"\1 the \2-side"), (r"(left|right)(?= (?:hand|foot|leg|arm|eye|ear|side|shoulder|knee)\b)", r"\1-side"),
         (r"(?:about|around|roughly|approximately|nearly|almost)(?= (?:an?|\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|half) [a-z]+)", "anearly"), (r"how much (?:does|do|did) ([^?]+?) cost", r"what is the price of \1"), (r"anywhere", "in any place"), (r"somewhere", "in some place"),
         (r"goes up(?=[.,!?]| again| by| to)", "rises"), (r"go up(?=[.,!?]| again| by| to)", "rise"), (r"went up(?=[.,!?]| again| by| to)", "rose"), (r"gone up(?=[.,!?]| again| by| to)", "risen"), (r"going up(?=[.,!?]| again| by| to)", "rising"),
         (r"goes down(?=[.,!?]| again| by)", "falls"), (r"go down(?=[.,!?]| again| by)", "fall"), (r"went down(?=[.,!?]| again| by)", "fell"), (r"gone down(?=[.,!?]| again| by)", "fallen"),
         (r"at (\w+) (?:in|on) the (morning|evening)", r"in the \2 at \1"), (r"at (\w+) every (morning|day|evening|night)", r"every \2 at \1"), (r"(fall|falls|fell|fallen|falling) in love with", r"\1 for"),
         (r"(?:can|could) not (?:stand|bear)(?= (?:him|her|it|them|you|me|the|that|this|his|my|your|to|[a-z]+ing)\b)", "hate"), (r"next door to", "near"), (r"next door", "near us"), (r"(a|the|some|two|three|several|many) nearby", r"\1 near"), (r"the ([a-z]+) nearby", r"the near \1"), (r"nearby", "near us"), (r"far away", "far"),
         (r"gives? up(?= [a-z]+ing\b)", "stop"), (r"(?:gave|given) up(?= [a-z]+ing\b)", "stopped"), (r"(anyone|anybody|anything|everyone|everybody) else", r"\1"),
         (r"(?<=more )than (?:anyone|anybody|anything|everyone|everything)(?: (?:does|do|did|is|was|can|has))?", ""), (r"(?<=er )than (?:ever before)(?: (?:does|do|did|is|was|can|has))?", ""),
         (r"with ((?:[a-z]+ ){1,3})(?:in|on) it", r"that has \1"), (r"(?:lots|plenty) of", "many"), (r"so (do|does|did|can|could|will|is|are|was|were|am) (I|you|he|she|we|they|it|(?:the|my|his|her|our|your|their) [a-z]+)(?=[.,!]|$)", r"\2 \1 too"),
         (r"(?:neither|nor) (do|does|did|can|could|will|is|are|was|were|am) (I|you|he|she|we|they|it|(?:the|my|his|her|our|your|their) [a-z]+)(?=[.,!]|$)", r"\2 \1 not"),
         (r"(?:am|is|are) able to", "can"), (r"(?:was|were) able to", "could"), (r"used to(?= [a-z])", "USED"), (r"once upon a time|a long time ago|long ago|long,? long ago", "long-ago"), (r"would like", "want"), (r"no longer|not any ?more", "no-longer"), (r"been to(?= (?:the|a|an|my|your|his|her|our|their|[A-Z]))", "gone to"), (r"leads? to", lambda m: "goes to" if "s" in m[0].lower() else "go to"), (r"led to", "went to"), (r"consists? of|consisted of", "is made of"),
         (r"(?:take|takes|taking) care of", "look-after"), (r"(?:took|taken) care of", "looked-after"), (r"on purpose|intentionally|deliberately", "on-purpose"), (r"by accident|accidentally|by mistake", "by-accident"),
         (r"of course", "indeed"), (r"for example", "indeed"), (r"no more", "no"), (r"all day long", "all day"), (r"none of|neither of", "none-of"), (r"how many", "how-many"), (r"how much", "how-many"), (r"how long", "how-long"), (r"how often|how many times", "how-often"), (r"(?:more than|over)(?= (?:\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|a hundred|a thousand|one)(?:-[a-z]+)?\b)", "over-n"), (r"(?:less than|fewer than|under)(?= (?:\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|a hundred|a thousand|one)(?:-[a-z]+)?\b)", "under-n"), (r"at least(?= (?:\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|a hundred|a thousand|one)(?:-[a-z]+)?\b)", "least-n"), (r"(?:at most|up to|no more than)(?= (?:\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|a hundred|a thousand|one)(?:-[a-z]+)?\b)", "most-n"), (r"(at least|at most)", ""),
         (r"let's|(?<![a-z] )let us|(?<=\b(?:and|but) )let us|(?<=\bso )let us|(?<=\bplease )let us", "LETUS"), (r"(all|some|many|most|both|few|half|any) of(?= (?:the|my|your|his|her|its|our|their|these|those)\b)", r"\1"), (r"(all|both|half|any) of(?= (?:them|us|you)\b)", r"\1"), (r"no matter", "although"), (r"whether or not", "whether"), (r"(look|looks|looked|seem|seems|seemed|sound|sounds|sounded|feel|feels|felt) (?:as if|as though)", r"\1 like"), (r"as if|as though", "as-if"),
         (r"(turn|turns|turned|turning|switch|switches|switched|switching) ((?:the|my|your|his|her|our|their|this|that) [a-z]+|it|them) (on|off)", r"\1 \3 \2"), (r"(?<!the )(?<!a )(?<!of )lights?(?= (?:the|a|his|her|my|your|our|their|it)\b)", "ignite"),
         (r"(some|many|most) ([a-z]+) ((?:[a-z]+ )*)(?:the )?others", r"\1 \2 \3other \2"), (r"(?:he|she|it|they|you|we|I|the [a-z]+|[A-Z][a-z]+) (?:looks|look|seems|seem|sounds|sound) (?:like|as if|as though)(?= (?:he|she|it|they|you|we|I|there)\b)", "perhaps"),
         (r"(?:he|she|it|they|you|we|I|the [a-z]+|[A-Z][a-z]+) (?:looked|seemed|sounded) (?:like|as if|as though)(?= (?:he|she|it|they|you|we|I|there)\b)", "perhaps"), (r"never to(?= [a-z])", "not to"), (r"except for|except|apart from|other than", "without"), (r"it (?:seems|appears|seemed|appeared) that", "perhaps"), (r"at what time|what time", "when"), (r"in return|in exchange", "therefore"), (r"o'clock|(?<=\d) ?(?:am|pm)", ""), (r"(?:come|go) in(?=[.,!?]| and\b|$)", "enter"), (r"(?:comes|goes) in(?=[.,!?]| and\b|$)", "enters"),
         (r"(?:came|went) in(?=[.,!?]| and\b|$)", "entered"), (r"would (I|you|he|she|we|they) like", r"do \1 want"), (r"look like", "resemble"), (r"looks like", "resembles"), (r"looked like", "resembled"),
         (r"get(?= (?:there|here|home)\b)", "arrive"), (r"got(?= (?:there|here|home)\b)", "arrived"), (r"gets(?= (?:there|here|home)\b)", "arrives"), (r"(?<!is )(?<!are )(?<!was )(?<!were )(?<!not )(?<!be )as long as", "if"), (r"(?<=sun )sets", "sinks"), (r"(?<=sun )set", "sank"),
         (r"the others", "the other people"), (r"others", "other people"), (r"(?<=new )kind of|(?<=rare )kind of|(?<=different )kind of|(?<=strange )kind of", "group of"), (r"(?<=new )kinds of|(?<=different )kinds of|(?<=many )kinds of|(?<=all )kinds of|(?<=two )kinds of|(?<=three )kinds of", "groups of"), (r"kinds? of", "")]


BOUNDS = {"over-n": "over", "under-n": "under", "least-n": "least", "most-n": "most"}  # more than twenty people
MONTHS = set("january february march april may june july august september october november december".split())
DAYS = set("monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december".split())


class Node:
    def __init__(self, **told):
        self.__dict__.update(told)

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return None

    def but(self, **told):
        return type(self)(**{**self.__dict__, **told})

    def __repr__(self):
        return f"{type(self).__name__}({', '.join(f'{k}={v!r}' for k, v in self.__dict__.items() if v not in (None, [], ''))})"


class Np(Node):
    """Someone or something: words, number, det, owner, name, pron, rels, pps, or items with a conj."""


class Clause(Node):
    """Someone does something: subj, verb, obj, to, comp, inner, pps, advs, neg, tense, modal, degree."""


class Group(Node):
    """Several clauses: conj is "and" or "or"."""

    def but(self, **told):
        flip = {"conj": "and"} if told.get("neg") and self.conj == "or" else {}
        return Group(**{**self.__dict__, **flip, "items": [c.but(**told) for c in self.items]})


class Join(Node):
    """Two claims and a word like because: kind, main, sub."""


GAP = Np(gap=True)
AFRAID = set("afraid scared frightened happy sad glad ready able unable eager willing hungry thirsty tired proud ashamed anxious sorry delighted pleased free".split())  # only someone can be, so "it" is someone


def rule(f):
    """Remembers what a rule finds at a place, and keeps only the cheapest for each end."""
    def run(self, i, *more):
        key = f.__name__, i, more
        if key not in self.memo:
            self.memo[key], best = [], {}
            for end, cost, node in f(self, i, *more):
                best.setdefault(end, []).append((cost, node))
            self.memo[key] = [(end, cost, node) for end, some in best.items() for cost, node in sorted(some, key=lambda s: s[0])[:KEEP]]
        return self.memo[key]
    return run


class English:
    def __init__(self, vocabulary):
        self.words = vocabulary
        self.known = {**{n: n for n in vocabulary.kind}, **vocabulary.same}
        kinds = {}
        for part in (HERE / "english/english.txt").read_text().split("\n\n")[1:]:
            name, _, words = part.partition(":")
            kinds[name.strip()] = set(words.split())
        self.adjectives, self.both, self.only_verbs = kinds["adjectives"], kinds["adjectives and nouns"], kinds["only verbs"]
        self.verbs = {n for n in self.known if vocabulary.topic.get(self.known[n]) in ("Doing", "Verbs", "More verbs", "Even more verbs")} | THAT | TOVERBS | INGS | MAKE | set((
            "mock tease detest pester retrieve conceive refrain inhabit coordinate foster reign intimidate thaw decay growl hum squeak rattle flicker dazzle glare murmur flush hatch splash limp idle triple mop plow plough "
            "turn-down turn-up break-down ski skate fall-for give-up get-up find-out own rest put-on take-off "
            "do ignite require absorb adapt adjust adopt advertise advise announce annoy appeal appear approach approve arise arrest ask assign avoid awaken bark become "
            "begin behave believe belong betray bite bleed bless blink blush boast boil bounce burn cancel care carve cause change cheat climb clothe "
            "collapse come communicate complicate confess confirm confront conquer consider consume contribute convince cool cooperate cope crave "
            "criticize cure curse dare debate decorate defeat demand depart depend deserve destroy die differ digest disappear discourage dismiss "
            "dissolve distort distribute disturb divide donate doubt download drift drip drop dwell edit elaborate emerge emit enable encourage end "
            "endure engage enjoy enrol erase erupt escalate escape establish estimate evacuate exaggerate exist expand expect expire explode explore "
            "export extinguish faint fall fear feel fetch find flirt flow forget forgive freeze fulfil gaze get give go grow hate have heal hear heat "
            "hibernate hold hope howl imagine inherit invade invest keep know last lay learn leave lie like live lose love make marry meditate melt "
            "migrate multiply need obtain perish persuade predict punish rain realize recognize recommend regret remain remember repeat reproduce reside "
            "respect rise roar sacrifice say seduce see seem set( shut sink sit-down sleep snow speak stand-up start stay storm suggest suppose swell "
            "take talk think thunder touch hurt translate trust turn upload use vanish vomit vote wake wake-up want worry wound | ").split())
        self.verbs |= self.only_verbs | set("camp look-after address bargain charge dare exercise fade hire handle heap knot laugh load march match pack paste pause pile pin plug print promise react reflect "
                                         "request research reverse rub shave shelter shift shock sigh slice spell spread stain sting strip support swell threat treat twist urge venture voyage weigh whip whistle wreck bow-down perform offer slide pray".split())
        self.verbs |= GIVE | LINKS | CALL | ASKS | set(TOWARDS)
        self.verbs |= set("""photograph burgle acknowledge acquire admire apply assume attract award bother calculate chop comment concentrate consist consult contain cough design dine dislike distract express fit flash forecast grate
            inject itch mention overcome pat produce protest provide publish race recover recycle refer rent reward risk scrub sneeze sprint tour transport tug tumble whine wriggle zip""".split())
        self.verbs |= {"cost", "sign", "double", "tear-up", "tear", "ache", *PHRASES.values(), *BARE.values()}
        self.verbs |= set("""despise pity relish loathe ponder retain utter assert lack tiptoe torment access accompany advance ambush anticipate assess charm cling commute compensate compose compromise conclude craft cripple dangle
            daydream delegate delight dictate dip discipline disguise dread emphasize ensure equip evolve exhibit fascinate foresee frown fuse analyze irritate evaluate retry dodge deprive enroll pardon prick distrust disobey disapprove halve
            lecture quote envy quiz coach honour litter pant slaughter crack-it exceed extract forge groan highlight interfere merge mumble nag obsess overhear persecute pierce plunge regulate revive revolve
            smuggle soothe specify stagger sue supervise sustain testify thrive vary verify sprout exploit accelerate hail""".split())
        self.irregular, self.respelling = {}, False
        self.idioms = Idioms(HERE / "english/idioms.txt", self.forms)
        for entry in IRREGULAR.split():
            verb, past, *part = entry.split(":")
            self.irregular.setdefault(past, []).append((verb, "past"))
            self.irregular.setdefault(part[0] if part else past, []).append((verb, "part"))
        self.names, self.cache, self.numbers, self.derived = set(), {}, NUMBERS, {}
        self.families, self.no_family = [], set()
        self.people = set()  # first names: Mark left, but mark the page
        for line in (HERE / "english/families.txt").read_text().splitlines():
            if line.startswith("not family:"):
                self.no_family |= set(line.partition(":")[2].split())
            elif line and not line.startswith("#"):
                name, ends, root, says = [part.strip() for part in line.split("|")]
                self.families += [(name, *end.split("-"), root, says) for end in ends.split()]

    # ---- Words ----

    def word(self, base):
        """The Latis word for an English one, or None."""
        base = SAME.get(base, base)
        return base if base in self.known or self.derive(base) else None

    def derive(self, word):
        """A word that the dictionary doesn't have, made by the rules in families.txt: washable, unafraid, rewrite."""
        if word in self.derived or word in self.no_family or not re.fullmatch(r"[a-z]{5,}", word):
            return self.derived.get(word)
        self.derived[word] = None  # so that it can't go in a circle
        for name, front, back, kind, says in self.families:
            stem = word[len(front):len(word) - len(back)]
            if not (word.startswith(front) and word.endswith(back) and len(stem) > 2):
                continue
            roots = [stem]
            if back:  # washable, usable, runner, carrier
                roots += [stem + "ble"] * (back == "bility") + [stem + "e"] + [stem[:-1]] * (stem[-1] == stem[-2]) + [stem[:-1] + "y"] * stem.endswith("i")
            if back in ("ation", "ion"):  # exploration, creation, concentration
                roots += [stem + "ate"]
            if back in ("ence", "ance", "ency", "ancy", "cy") and kind == "adjective":  # absence, absent
                roots += [stem + back[0] + "nt", stem + "t"]
            if kind == "participle":
                roots = [verb for verb, form in self.forms(stem) if form == "part"]
            for root in roots:
                made = self.word(root)
                if name in ("not", "undone", "undoing", "badly", "again", "too much") and (self.derived.get(root) or ("can be done",))[0] not in ("can be done", "full of", "making so"):
                    continue  # discovery isn't "not covery"
                if not made or kind in ("verb", "participle") and not self.is_verb(root) or kind == "adjective" and not self.is_adjective(root) or kind == "noun" and not self.is_noun(root):
                    continue
                two = self.words.is_a(made, "two")
                self.words.kind[word], self.words.topic[word] = {"two"} if two and name not in ("can be done", "can't be done") else set(), "families"
                self.known[word], self.derived[word] = word, (name, says.replace("W", made))
                if name in ("again", "too much", "making so", "undoing", "badly"):
                    self.verbs.add(word)
                    self.only_verbs.add(word)
                elif name not in ("who does it", "the same"):
                    self.adjectives.add(word)
                return self.derived[word]
        return None

    def is_verb(self, base):
        return base in self.verbs or f"{base}-it" in self.known

    def is_done(self, word):
        """Whether it's only a past participle: gone, seen, and also left or lost."""
        forms = [f for b, f in self.forms(word) if self.is_verb(b)]
        return word in ("been", "had", "left", "lost", "found", "met", "gone", "seen") or "part" in forms and "base" not in forms or "past" in forms and "base" not in forms

    def spent(self, m):
        """He spent the day reading: he read all day."""
        base = next((b for b, f in self.forms(m[3]) if f == "ing" and self.is_verb(b)), None)
        if base is None:
            return m[0]
        form = {"spent": "past", "spends": "s", "spend": "base"}[m[1]]
        return f"{self.idioms.form(base, form)}{m[4]} for {m[2].removeprefix('all ') if not m[2].startswith('all ') else 'the whole ' + m[2][4:].removeprefix('of the ')}"

    def unwind(self, word):
        """Driving: drive."""
        return next((b for b, f in self.forms(word.lower()) if f == "ing" and self.is_verb(b)), word)

    def had_done(self, m):
        """I had my hair cut: I made someone cut it."""
        base = next((b for b, f in self.forms(m[3]) if f in ("part", "past", "base") and self.is_verb(b)), None)
        make = {"had": "made", "got": "made", "has": "makes", "gets": "makes", "having": "making", "getting": "making"}.get(m[1], "make")
        return f"{make} someone {base} {m[2]}" if base else m[0]

    def forms(self, w):
        """What a word can be a form of: (word, form)."""
        if w in self.cache:
            return self.cache[w]
        out = []

        def add(base, form):
            if (self.word(base) or f"{base}-it" in self.known) and (base, form) not in out and (w, base) != ("number", "numb"):
                out.append((base, form))
        for base, form in self.irregular.get(w, []):
            add(base, form)
        for front in ("re", "over"):  # rewrote, overslept
            if w.startswith(front) and w[len(front):] in self.irregular and w not in self.known:
                for base, form in self.irregular[w[len(front):]]:
                    add(front + base, form)
        if w == "looked-after":
            out += [("look-after", "past"), ("look-after", "part")]
        if w in ODD:
            add(ODD[w], "ing")
        if w in PLURAL:
            add(PLURAL[w], "s")
        if w.endswith("men") and w not in PLURAL:  # fishermen
            add(w[:-3] + "man", "s")
        if w in COMPARE:
            add(*COMPARE[w])
        add(w, "base")
        for end, puts, some in (("ies", ["y"], ["s"]), ("es", ["", "e"] if w[:-2].endswith(("s", "x", "z", "ch", "sh", "o")) else ["e"], ["s"]), ("s", [""], ["s"]), ("ied", ["y"], ["past", "part"]),
                                ("ed", ["", "e"], ["past", "part"]), ("ing", ["", "e"], ["ing"]), ("iest", ["y"], ["est"]), ("est", ["", "e"], ["est"]), ("ier", ["y"], ["er"]), ("er", ["", "e"], ["er"]),
                                ("ily", ["y"], ["ly"]), ("ly", ["", "le", "ll"], ["ly"]), ("iness", ["y"], ["ness"]), ("ness", [""], ["ness"])):
            if w.endswith(end) and len(w) > len(end) + 1 and not (end == "s" and w.endswith("ss")):
                stem = w[: -len(end)]
                for base in [stem + put for put in puts] + ([stem[:-1]] if len(stem) > 2 and stem[-1] == stem[-2] and end not in ("s", "es") else []):
                    if base not in self.known:
                        self.derive(base)
                    if end in ("ed", "ing") and base == stem and re.fullmatch("[^aeiou]*[aeiou][^aeiouwxy]", stem) and self.is_verb(stem + "e"):  # hoped is from hope: hop would be hopped
                        continue
                    if end in ("ed", "ied", "ing") and not self.is_verb(base) or end in ("er", "ier", "est", "iest", "ly", "ily", "ness", "iness") and not self.is_adjective(base):
                        continue
                    for form in some:
                        add(base, form)
        self.cache[w] = out
        if not out and not self.respelling:  # British or American: recognise, color, traveler
            for one, other in (("is(?=e|ing|ation)", "iz"), ("iz(?=e|ing|ation)", "is"), ("ys(?=e|ing)", "yz"), ("yz(?=e|ing)", "ys"), ("our", "or"), ("or", "our"), ("ll(?=e|ing)", "l"), ("l(?=e[drs]|ing)", "ll"), ("re$", "er"), ("er$", "re"), ("ogue$", "og"), ("ence$", "ense"), ("ense$", "ence"), ("grey", "gray"), ("aeroplane", "airplane")):
                if (spelled := swap(one, other, w)) == w or len(w) < 5:
                    continue
                self.respelling = True  # only once, or it would go in circles
                some = self.forms(spelled)
                self.respelling = False
                if some:
                    self.cache[w] = out = some
                    break
                self.cache.pop(spelled, None)
        return out

    def is_adjective(self, base):
        return base in self.adjectives or base in self.both

    def is_noun(self, base):
        return base not in self.adjectives and base not in self.only_verbs and self.word(base) is not None

    @staticmethod
    def closed(w):
        return w in PRONOUNS or w in SELF or w in OWNERS or w in DETS or w in MODALS or w in BE or w in HAVE or w in DO or w in PREPS or w in SUBS or w in OFTEN or w in NUMBERS or w.isdigit() \
            or w in ("and", "or", "but", "not", "who", "what", "which", "whom", "whose", "where", "why", "how", "whether", "than", "there", ",", ";", ":", "USED", "LETUS", "be", "been", "being", "having", "does", "anearly", *BOUNDS, "how-often", "each-other",
                     "either", "neither", "nor", "none-of", "whoever", "whatever", "how-many", "how-long", "yes", "very", "a-lot", "ago", "please", "one", "when", "long-ago", "on-purpose", "by-accident", "no-longer", "extremely", "howmuchly", "really", "quite", "rather", "hardly", "a-bit", "slightly", "barely")

    def readings(self, i):
        """Every way to read the words from here on as one: (end, word, form, cost)."""
        key = "readings", i
        if key not in self.memo:
            out, t = [], self.t
            for size in (3, 2):  # words of the dictionary that English writes as two
                some = t[i:i + size]
                if len(some) < size or any(not re.fullmatch(r"[a-z'-]+", w) for w in some) or self.closed(some[0]) or some[-1] in ("a", "an", "the", "of", "and", "it"):
                    continue
                rest = "-".join(some[1:])
                if self.word("-".join(some)) and not any(base == some[0] for base, _ in self.forms(some[0])):  # living room
                    out.append((i + size, "-".join(some), "base", -0.3))
                for base, form in self.forms(some[0]):
                    if self.word(f"{base}-{rest}") and (form == "base" or self.is_verb(base)):
                        out.append((i + size, f"{base}-{rest}", form, -0.3))
                if size == 2:
                    after = t[i + 2] if i + 2 < len(t) else ","
                    for base, form in self.forms(some[0]):
                        if (base, some[1]) in BARE and (after in (",", "and", "but", "or", "now", "again", "here", "early", "late", "soon", "home") or after in SUBS or after in PREPS or after.endswith("ly") or self.is_time_word(after)):
                            out.append((i + 2, BARE[base, some[1]], form, -0.2))
                        elif (base, some[1]) in PHRASES and (after not in (",", "and", "but") or form in ("part",)):
                            out.append((i + 2, PHRASES[base, some[1]], form, -0.15))
                for base, form in self.forms(some[-1]):
                    if form == "s" and self.word("-".join([*some[:-1], base])):
                        out.append((i + size, "-".join([*some[:-1], base]), form, -0.3))
            w = t[i] if i < len(t) else ","
            if re.fullmatch(r"[a-z'-]+", w) and (not self.closed(w) or w in ("like", "only", "near", "past", "little", "half", "lay", "most", "outside", "inside", "enough", "do", "does", "did", "done", "doing")):
                out += [(i + 1, base, form, 0) for base, form in self.forms(w)]
            self.memo[key] = out
        return self.memo[key]

    def common(self, text):
        """The commonest turns of phrase in everyday English, in words that the rules below can read."""
        for phrase, one in COMMON:
            text = swap(phrase, one, text)
        base = lambda word: next((b for b, f in self.forms(word) if f == "ing" and self.is_verb(b)), word)
        text = swap(r"\b(plan|plans|planned|planning|intend|intends|intended) on ([a-z]+ing)\b", lambda m: f"{m[1]} to {base(m[2])}", text)
        text = swap(r"\b(look|looks|looked|looking) forward to ([a-z]+ing)\b", lambda m: {"look": "want", "looks": "wants", "looked": "wanted", "looking": "hoping"}[m[1]] + f" to {base(m[2])}", text)
        text = swap(r"\b(advis\w+|decid\w+) (?:(me|you|him|her|us|them) )?against ([a-z]+ing)\b", lambda m: f"{m[1]}{' ' + m[2] if m[2] else ''} not to {base(m[3])}", text)
        return text

    def tokens(self, text):
        text = self.common(early(text))
        text = swap(r"\b((?:[Dd]oes|[Dd]id) [^.?!]*?)\bhurt(?=[?]| (?:when|if|a lot|much|now|today)\b)", r"\1ache", text)
        low = text.lower()
        self.compared = set() if re.search(r"\bthan\b|^the \w+er\b", low) else {b for w in re.findall(r"\b[a-z]+er\b", low) for b, f in self.forms(w) if f == "er"} | {"good" for w in re.findall(r"\bbetter\b", low)} | {"bad" for w in re.findall(r"\bworse\b", low)} | set(re.findall(r"\bmore ([a-z]+)\b", low))
        text = text.replace("’", "'").replace("—", ", ").replace(" - ", ", ")
        text = swap(r"\b(can)not\b", r"\1 not", text)
        text = swap(r"\bcan't\b", "can not", swap(r"\b(wo)n't\b", "will not", swap(r"\bshan't\b", "shall not", text, flags=re.I), flags=re.I), flags=re.I)
        text = swap(r"(\w)n't\b", r"\1 not", text)
        text = swap(r"\blet's\b", "let us", text, flags=re.I)
        soon = r"((?: (?:never|already|just|always|recently|only|not|ever|also|finally|probably|really|even))*)"
        text = swap(rf"(?<=\w)'d{soon} ([a-z]+)\b", lambda m: f" had{m[1]} {m[2]}" if self.is_done(m[2]) else m[0], text)  # she'd already left
        text = swap(rf"\b(he|she|it|that|there|who|what|where|\w+)'s{soon} (been|got|gone|become|had)\b", r"\1 has\2 \3", text, flags=re.I)
        text = swap(rf"\b(he|she|it|who|what)'s{soon} ([a-z]+)(?= (?:a|an|the|my|your|his|her|our|their|its|it|them|me|him|us|you|no|some|any|two|three|all|everything|nothing|something)\b)", lambda m: f"{m[1]} has{m[2]} {m[3]}" if self.is_done(m[3]) else m[0], text, flags=re.I)  # he's lost his key
        text = swap(r"\b(have|has|'ve|had)( not)? got(?: any\b|(?<=not got) an?\b)?(?= (?!to\b|better|worse|used|lost|married|old|up|off|on|home|there|here|ready|dressed|divorced|away|back|into|out|rid)[a-z0-9])", lambda m: {"have": "have", "has": "has", "'ve": " have", "had": "had"}[m[1]] + (" no" if m[2] else ""), text)
        text = swap(r"\b((?:the|my|your|his|her|our|their) [a-z]+)'s ([a-z]+)(?=[.,!?]|$| and | but | because | when | in | on | at | to )", lambda m: f"{m[1]} is {m[2]}" if self.is_adjective(m[2]) and not self.is_noun(m[2]) or m[2].endswith("ing") and any(f == "ing" and self.is_verb(b) for b, f in self.forms(m[2])) else m[0], text, flags=re.I)  # the cat's hungry
        text = swap(r"\b((?:have|has|had|'ve)\b(?:(?!\bnever\b)[^.,;!?])*?) before(?=[.,!?]|$)", lambda m: m[0] if m[1].endswith(" than") else m[1] + ("" if " not" in m[1] else " already"), text, flags=re.I)  # we have met before
        text = swap(r"\b(have|has|'ve)( not)? got to\b", lambda m: ("do not have to" if m[1] != "has" else "does not have to") if m[2] else "has to" if m[1] == "has" else " have to", text)
        text = swap(r"\b(Have|Has|have|has) (I|you|he|she|it|we|they|(?:the|my|your|his|her|our|their) \w+) got\b", lambda m: f"{'Do' if m[1][1:] == 'ave' else 'Does'} {m[2]} have", text)
        for short, full in (("'re", " are"), ("'ll", " will"), ("'ve", " have"), ("'m", " am"), ("'d", " would")):
            text = swap(rf"(?<=\w){short}\b", full, text)
        text = swap(r"\b(he|she|it|that|there|who|what|where|how|here)'s\b", r"\1 is", text, flags=re.I)
        text = swap(r"(?<=[a-z]s)' (?=[a-z])", "'s ", text)
        text = swap(r"^(?:Thank you|Thanks)( very much| so much| a lot)?(?=[.!?]| for |$)", lambda m: "I thank you" + (" very much" if m[1] else ""), text, flags=re.I)
        text = swap(r"^How (\w+) of (you|him|her|them)\b", lambda m: f"{({'you': 'You are', 'him': 'He is', 'her': 'She is', 'them': 'They are'})[m[2]]} very {m[1]}", text, flags=re.I)
        text = swap(r"^What (?:is|'s) (.+?) like(?= today| now| here| there|[.?]|$)", lambda m: m[0] if m[1].lower() in ("he", "she") or self.is_folk(m[1].split()[-1]) else f"How is {m[1]}", text, flags=re.I)
        text = swap(r"^What (was|were|are) (.+?) like(?= yesterday| today| then|[.?]|$)", lambda m: m[0] if m[2].lower() in ("he", "she", "they", "you") or self.is_folk(m[2].split()[-1]) else f"How {m[1]} {m[2]}", text, flags=re.I)
        text = swap(r"^(?:Is|Would) it (?:be )?(?:ok|OK|okay|all right|alright|fine) if (I|we) ([a-z]+)", lambda m: f"Can {m[1]} " + next((b for b, f in self.forms(m[2]) if f == "past"), m[2]), text)
        text = swap(r"\b(lights?|lamp|radio|television|TV|computer|heating|oven|stove|engine|machine|fan|tap)( in the \w+)? (is|are|was|were) (still )?(on|off)(?=[.,!?]|$| and| so| but| when| all)", lambda m: f"{m[1]}{m[2] or ''} {m[3]} {m[4] or ''}turned {m[5]}", text)
        text = swap(r"^How (\w+)!", r"It is very \1!", text, flags=re.I)
        text = swap(r"^How (\w+) ((?:the|my|your|his|her|our|their|this|that|these|those) [\w ]+|he|she|it|they|you|we) (is|are|was|were)!", lambda m: f"{m[2].capitalize()} {m[3]} very {m[1]}!", text, flags=re.I)
        text = swap(r"\b(think|hope|believe|thought|hoped|say|said) so(?=[.,!?]|$)", r"\1 that", text, flags=re.I)
        text = swap(r"\b(would (?:like|love)|want|wants|wanted)( very much)? to(?=[.,!?]|$)", lambda m: ("want" if m[1][:5] == "would" else m[1]) + " that", text, flags=re.I)
        text = swap(r"^(?:Neither|Nor) (do|does|did|can|could|will|would) (I|he|she|we|they|(?:the|my|your|his|her|our|their) \w+)(?=[.!?]|$)", lambda m: f"{m[2][0].upper() + m[2][1:]} also {m[1]} not do that", text, flags=re.I)
        text = swap(r"^So (do|does|did|can|could|will|would) (I|he|she|we|they|(?:the|my|your|his|her|our|their) \w+)(?=[.!?]|$)", lambda m: f"{m[2][0].upper() + m[2][1:]} also {m[1] if m[1] in ('can', 'could', 'will', 'would', 'did') else ''} do{'es' if m[1] == 'does' else ''} that", text, flags=re.I)
        text = swap(r"^See you (?=\w)", "I will see you ", text, flags=re.I)
        text = swap(r"^That is why ", "Because of that, ", text, flags=re.I)
        text = swap(r"\b(had|has|have|having|get|got|gets|getting) ((?:my|your|his|her|our|their|the) (?!to\b)\w+) (cut|\w+ed|built|made|done)(?=[.,!?]|$| (?:by|yesterday|today|tomorrow|last|next|before|in|on|at|every)\b)", self.had_done, text)
        text = swap(r"\b(name|names|named|call|called) ((?:the|my|your|his|her|our|their|a) \w+) after (me|you|him|her|us|them)(?=[.,!?]|$| and\b| but\b)", lambda m: f"{'gave' if m[1].endswith('d') else 'gives' if m[1].endswith('s') else 'give'} {m[2]} {({'me': 'my', 'you': 'your', 'him': 'his', 'her': 'her', 'us': 'our', 'them': 'their'})[m[3]]} name", text)
        text = swap(r"\b(am|is|are|was|were|be|been|'m|'s|'re) back (?=(?:at|on|in the|in my|in his|in her|in our)\b)", r"\1 again ", text)
        text = swap(r"\b(the|a|his|her|my|their|our) stand(?=[.,!?]|$| (?:and|in|on|at|near|was|is)\b)", r"\1 market-stall", text)
        text = swap(r"\bwindow ?sill\b", "windowsill", text)
        text = swap(r"\bfor all of (us|you|them)\b", r"for \1", text)
        text = swap(r"\b(?:each|all) of (us|you|them)(?= (?:a|an|the|some|two|three|his|her|my|our|their)\b)", r"\1", text)
        text = swap(r"(?<!\bis )(?<!\bwas )(?<!\bare )(?<!\bwere )(?<!\bnot )\bhis(?=[.,!?]|$| and\b| but\b)", "his thing", text)
        text = swap(r"\bbooked\b", "reserved", text)
        who = r"((?:the|my|your|his|her|our|their) [a-z]+|I|you|he|she|it|we|they)"
        text = swap(r"\b(look|looks|looked) ((?:much|a lot|far) )?better\b(?! than (?:me|him|her|you|the|my|your|his|our|their)\b)", r"\1 \2healthier", text)
        text = swap(r"\b(quit|quits|quitting) (?=[a-z]+ing\b)", lambda m: {"quit": "stopped" if re.search(r"\b(?:he|she|it|yesterday|last|ago)\b", text, re.I) and not re.search(r"\b(?:to|will|must|should|can|did|does|not) quit\b", text) else "stop", "quits": "stops", "quitting": "stopping"}[m[1]] + " ", text)
        text = swap(r"\b(tooth|teeth|head|back|leg|legs|arm|arms|foot|feet|knee|knees|stomach|ear|ears|eye|eyes|throat|neck|shoulder|shoulders|hand|hands|finger|toe|it|everything|tummy|belly)((?: still| really| often| always| never| has been| have been| is| are| was| were)*) (hurt|hurts|hurting)\b(?! (?:me|him|her|us|them|you|my|his|the|a|by)\b)",
                      lambda m: f"{m[1]}{m[2]} " + ({'hurt': 'ached' if m[1] not in ('teeth', 'legs', 'arms', 'feet', 'knees', 'ears', 'eyes', 'shoulders', 'hands') or re.search('yesterday|last', text) else 'ache', 'hurts': 'aches', 'hurting': 'aching'}[m[3]]), text)
        text = swap(r"\bwhat to (?:call|name) ((?:the|my|your|his|her|our|their) [a-z]+)", r"the name of \1", text)
        text = swap(r"\b((?i:children|kids|people|adults|boys|girls|men|women|anyone|everyone)) (under|over) ([a-z]+|\d+)(?=[.,!?]|$| (?!people|years|euros|dollars)[a-z])", lambda m: f"{m[1]} who {'is' if m[1] in ('anyone', 'everyone') else 'are'} {'younger' if m[2] == 'under' else 'older'} than {m[3]}" if m[3] in NUMBERS or m[3].isdigit() else m[0], text)
        text = swap(r"^((?:The|My|Your|Our) (?:[a-z]+ )?([a-z]+)) (is|are|was|were) ((?:much )?(?:[a-z]+er|more [a-z]+)) (at|in|on) ((?:the|my|our|a) [a-z]+) than (at|in|on) ((?:the|my|our|a) [a-z]+)(?=[.!?])", r"\1 \5 \6 \3 \4 than the \2 which \3 \7 \8", text)
        text = swap(r"^((?:An?|One|Two|Three|Four|Five|Six|Some) (?:(?!\b(?:is|are|was|were)\b)[^,.!?])+?), please(?=[.!]|$)", lambda m: f"I want {m[1][0].lower()}{m[1][1:]}", text)
        text = swap(r"\b(change|changes|changed|changing) (train|buse|plane|tram|ferrie)s\b", lambda m: {"change": "take", "changes": "takes", "changed": "took", "changing": "taking"}[m[1]] + f" another {m[2].replace('buse', 'bus').replace('ferrie', 'ferry')}", text)
        text = swap(r"\b(the|a|my|our|his|her) ((?:wrong |next |last |nearest |right |first )?)(?:bus |tram )?stop(?=[.,!?]|$| (?:and|is|was|near|in|on|at)\b)", lambda m: f"{m[1]} {m[2]}bus-stop" if m[2] or "bus stop" in m[0] or "tram stop" in m[0] else m[0], text)
        text = swap(r"\b(move|moves|moved|moving) to (?=(?:a|an|another|the|our|their|his|her|my) (?:\w+ )?(?:city|town|village|country|flat|apartment|house|island|farm|coast|countryside)\b)", lambda m: {"move": "live", "moves": "begins to live", "moved": "began to live", "moving": "living"}[m[1]] + " in ", swap(r"\b(am|are|is|was|were|'re|'m|'s) moving to\b(?! (?:her|him|it|them)\b)", r"\1 going to move to", text))
        text = swap(r"\b(owe|owes|owed) (me|you|him|her|us|them|(?:the|my|his|her) [a-z]+) (?=(?:[a-z-]+|\d+) (?:dollar|euro|pound|cent|coin)s?\b|(?:some |a lot of |much )?money\b)", lambda m: {"owe": "must pay", "owes": "must pay", "owed": "had to pay"}[m[1]] + f" {m[2]} ", text)
        text = swap(r"\b(work|works|worked|working|study|studies|studied|studying|train|trains|trained|training|practise|practised|practice|practiced|try|tries|tried|trying|fight|fought) ((?:very |so |too |really )?)hard(?=[.,!?]|$| (?:and|but|all|every|for|to|because|in|at|today|that)\b)", lambda m: f"{m[1]} {({'so ': 'so much', 'too ': 'too much'}).get(m[2], 'a lot')}", text)
        text = swap(r"\bstuck in (?:a )?(traffic|the snow|the mud)(?: jam)?\b", r"unable to move in \1", text)
        text = swap(r"\b(want|wants|wanted) ([a-z-]+|\d+) (dollars|euros|pounds) for (it|them|the [a-z]+)\b", r"\1 to sell \4 for \2 \3", text)
        text = swap(r"\b(There (?:was|were|is|are)) ([^,.]+? (in|on|under) (it|them)), but no ([a-z]+)(?=[.!])", lambda m: f"{m[1]} {m[2]}, but there {'was' if 'w' in m[1] else 'is'} no {m[5]} {m[3]} {m[4]}", text)
        text = swap(r"\bit (is|was) ((?:(?:my|his|her|our|your|their|the) )?[A-Za-z]+)'s(?=[.,!?]|$)", lambda m: f"it {'belongs' if m[1] == 'is' else 'belonged'} to {m[2]}", text)
        text = swap(r"\bthe (day|week|month|year|night|evening) before(?=[.,!?]|$| to\b)", r"the previous \1", text)
        text = swap(r"^Since then,? ([^.]+)", lambda m: f"{m[1][0].upper()}{m[1][1:]} ever since", text)
        text = swap(r"\b(is|are|was|were|be|much|far|a lot|even) lighter(?=[.,!?]| than\b)", r"\1 less heavy", text)
        text = swap(r"\b(take|takes|took|taking|taken) (?:(?:some|many|a lot of|lots of|a few|a|another) )?(?:photo|picture|photograph)s? of\b", lambda m: self.idioms.form("photograph", {"take": "base", "takes": "s", "took": "past", "taking": "ing", "taken": "past"}[m[1]]), text)
        text = swap(r"\b(photographed (?:(?!\band\b)[^,.])+?),? and ([a-z]+) (it|them)\b", lambda m: f"{m[1]} and {m[2]} the picture{'s' if m[3] == 'them' else ''}", text) if re.search(r"\bphotographed\b", text) else text
        folk = r"((?:a|an|my|our|his|her|their|your|the|some) (?:old |former |good )?(?:friend|friends|classmate|colleague|teacher|neighbour|neighbor|cousin|uncle|aunt|boss|student|brother|sister|doctor|girlfriend|boyfriend|ex)|him|her|them|you|[A-Z][a-z]+)"
        text = swap(rf"\b(bump|bumps|bumped|run|runs|ran) into {folk}\b", lambda m: ("met" if m[1] in ("bumped", "ran") else "meet" if m[1] in ("bump", "run") else "meets") + f" {m[2]} by chance", text)
        text = swap(r"\b(train\b.*?) (tracks?)\b", lambda m: f"{m[1]} rails", text)
        text = swap(r"\b([Tt]he) (\w+er) ((?:the|my|our|your|his|her|their|a) [a-z]+) (?:gets|grows|becomes), the ", r"\1 \2 \3 is, the ", text)
        text = swap(r"\b(put|puts|putting) (it|them|the [a-z]+) back together\b", lambda m: self.idioms.form("repair", {"put": "past" if re.search(r"\b(?:he|she|we|they|I|it) (?:then )?put\b", text) and not re.search(r"\b(?:to|can|will|must) put\b", text) else "base", "puts": "s", "putting": "ing"}[m[1]]) + f" {m[2]}", text)
        text = swap(r"\bhow to ([a-z]+) (the [a-z]+) and ([a-z]+) (?:it|them)\b", r"how to \3 \2", text)
        text = swap(r"\b(put|puts|threw|dropped|pushed) (it|them) in(?=[.,!?])", r"\1 \2 inside", text)
        text = swap(r"\b(key|keys|door|entrance|lid) to (?=(?:the|my|our|your|his|her|their|this|that) [a-z]+(?:[.,!?]|$| (?:is|was|are|were|and|in|on|under)\b))", r"\1 of ", text)
        text = swap(r"\b(fall|falls|fell|fallen|falling) off (?=(?:the|a|an|my|your|his|her|our|their|its)\b)", r"\1 from ", text)
        text = swap(r"\b(buy|bought|buys|rent|rented|own|owns|owned|sold|have|has|had|want|wants|need|needs|looking for|found) (an?|the) ((?:[a-z]+ )?(?:farm|house|flat|apartment|room|bag|car|garden|hotel|shirt|dress|coat|cottage|table|box|boat|cake)) with (?=(?:an?|two|three|four|five|six|seven|eight|nine|ten|twelve|twenty|thirty|forty|fifty|many|no|some|big|small) )", r"\1 \2 \3 that has ", text)
        text = swap(r"\b(do not|does not|did not|don't|doesn't|didn't) (taste|look|smell|sound|sing|work|swim|run|cook|feel) as (good|well|nice|big|strong|fast)(?=[.,!?]|$)(?! as)", r"\2 less \3", text) if not re.search(r"\b(?:he|she|it) (?:does not|doesn't)", text) else text
        text = swap(r"\bhow much (it|they|the [a-z]+|that) (was|were|is|are|cost|costs)(?=[.,!?]|$)", lambda m: f"what {({'it': 'its', 'that': 'its', 'they': 'their'}).get(m[1], m[1] + chr(39) + 's')} price {'was' if m[2] in ('was', 'were', 'cost') else 'is'}", text)
        text = swap(r"\b([Tt]he|my|your|his|her|our|their) third (?!ones?\b)(?=[a-z]+)", lambda m: f"{m[1]} third-one ", text)
        if (m := re.fullmatch(r"(.+?),? instead of ([a-z]+ing)\b([^,]*)([.!])", text)) and not re.search(r"\b(?:can|could|will|would|should|must|may|might|do|does|did|to|let|please)\b", m[1], re.I) and (b := next((b for b, f in self.forms(m[2]) if f == "ing"), None)):
            first = m[1].split()  # we stayed with friends instead of going to a hotel
            if any(f == "past" for w in first[1:4] for _, f in self.forms(w)):
                text = f"{m[1]} and did not {b}{m[3]}{m[4]}"
        text = swap(r"\b(my|your|his|her|our|their) (name|age|phone number) and address\b", r"\1 \2 and \1 address", text)
        text = swap(r"\b(has|have|had) (a (?:\w+ )?(?:hole|tear|crack|stain|mark|button)|holes|cracks|stains) in (?:it|them)\b", r"\1 \2", text)
        text = swap(r"\bfresh air\b", "clean air", text)
        text = swap(r"\b(all three|all four|all five|all two)(?=[.,!?]|$)", lambda m: f"the {m[1].split()[1]}", text)
        text = swap(r"\b(him|her|them|us|you) both\b", lambda m: "them" if m[1] in ("him", "her") else m[1], text)
        text = swap(r"(?<=[a-z]),? anyway(?=[.!]|$)", "", text)
        text = swap(r"\bevery other (day|week|month|year)\b", r"every two \1s", text)
        text = swap(r"\bonce an? (day|week|month|year)\b", r"every \1", text)
        text = swap(r"\b(?:these days|nowadays)\b", "now", swap(r"^(?:These days|Nowadays),? (\w)(.*?)(?=[.!?]|$)", lambda m: f"{m[1].upper()}{m[2]} {'today' if m[2].endswith(('less', 'more')) else 'now'}", text))
        text = swap(r"^The other day,? (\w)", lambda m: f"Recently {m[1]}", text)
        text = swap(r"\bthe other day(?=[.,!?]|$)", "recently", text)
        text = swap(rf"^From now on,? {who} will\b", lambda m: f"{m[1][0].upper()}{m[1][1:]} will always", text)
        text = swap(rf"^It is (?:about |high )?time {who} ([a-z]+)\b", lambda m: f"{m[1][0].upper()}{m[1][1:]} must {b}" if (b := next((b for b, f in self.forms(m[2]) if f == "past" and self.is_verb(b)), None)) else m[0], text)
        text = swap(r"(?<=[a-z]) at the same time(?=[.!?]|$| (?:every|each|as)\b)", lambda m: " at the same hour" if re.search(r"\b(get|gets|got|arrive|arrives|start|starts|open|opens|close|closes|wake|wakes|go|goes|eat|eats|leave|leaves|come|comes)\b", text) else m[0], text)
        text = swap(r"\bright (?=(?:after|before) )", "soon ", text)
        text = swap(rf"^The (last|first|next) time {who} ([^,]+), ", r"When \2 \3 for the \1 time, ", text)
        text = swap(r"\b([Ee])ver since(?= \w)", lambda m: "Since" if m[1] == "E" else "since", text)
        text = swap(r"\bopposite (?=(?:the|my|our|your|his|her|their|a|us|me|him|them)\b)", "in front of ", text)
        text = swap(r"\bby (?:my|him|her|your|our|them|it)sel(?:f|ves)\b", "alone", text)
        text = swap(r"\b(it|them|everything) (?:my|your|him|her|our|them)sel(?:f|ves)(?=[.,!?]|$| and\b)", r"\1 alone", text)
        text = swap(r"\b[Hh]elp (?:yourself|yourselves) to\b", lambda m: "Take" if m[0][0] == "H" else "take", text)
        text = swap(r"^Whatever you do, do not ", "Never ", text)
        text = swap(rf"^(?:However|No matter how) (\w+) {who} ([^,]+), ", r"Although \2 \3 very \1, ", text)
        text = swap(rf"^(?:Whatever|No matter what) {who} ([^,]+), ", r"If \1 \2 something, ", text)
        text = swap(rf"^(?:Wherever|No matter where) {who} ([^,]+), ", r"If \1 \2 somewhere, ", text)
        text = swap(r"^It looks like rain\b", "It will probably rain", text)
        text = swap(r"^(?:It turned out|It turns out) that (\w)", lambda m: m[1].upper(), text)
        text = swap(r"^The reason (?:why |that )?(.+?) (?:is|was) (?:that|because) ", lambda m: f"{m[1][0].upper()}{m[1][1:]} because ", text)
        text = swap(rf"\b(?<!\bIn )(?<!\bin )(the|The) (day|night|year|week|morning|evening|summer|winter) (?={who} (?!had\b|have\b|has\b|will\b)[a-z]+ed\b|(?:I|you|he|she|we|they) met\b)", r"\1 \2 when ", text)
        text = swap(r"\b(get|gets|got|getting) to (?=(?:work|school|town|the (?:station|airport|office|top|hospital|house|shop|party|beach|city|village|end))\b)", lambda m: self.idioms.form("arrive", {"get": "base", "gets": "s", "got": "past", "getting": "ing"}[m[1]]) + " at ", text)
        text = swap(r"\b([Nn])eedn't\b|\bneed not\b", "do not have to", text)
        text = swap(r"\b(can|could) not help ([a-z]+ing)\b", r"\1 not stop \2", text)
        text = swap(r"\b[Ii]t (is|was) no use ([a-z]+ing)\b", lambda m: f"It {m[1]} useless to " + next((b for b, f in self.forms(m[2]) if f == "ing"), m[2]), text)
        text = swap(r"\b(is|are|was|were|be) (?:well )?worth ([a-z]+ing)\b", lambda m: f"{m[1]} good to " + next((b for b, f in self.forms(m[2]) if f == "ing"), m[2]), text)
        text = swap(r"\b(?:would|had) rather not (?=[a-z])", "do not want to ", text)
        text = swap(r"^(?:How|What) about ([a-z]+ing)\b", lambda m: "Let us " + next((b for b, f in self.forms(m[1]) if f == "ing"), m[1]), text)
        text = swap(r"^(?:How|What) about (an?|some|another) ", r"Do you want \1 ", text)
        text = swap(r"^How much (?:does|do) (.+?) weigh(?=\?| now| today)", lambda m: f"How heavy {'are' if m[1] in ('you', 'they', 'we') or m[1].endswith('s') and not m[1].endswith('ss') else 'am' if m[1] == 'I' else 'is'} {m[1]}", text)
        text = swap(r"^What (size|colour|color|shape|age|height|length) (is|are|was|were) ((?:the|my|your|his|her|our|their|this|that|these|those) [^?]+|it|they)\?", lambda m: f"What {'is' if m[2] in ('is', 'are') else 'was'} the {m[1]} of {({'it': 'it', 'they': 'them'}).get(m[3], m[3])}?", text)
        text = swap(r"^Where (is|are|was|were|am) (.+?) from\?", lambda m: f"Where {({'is': 'does', 'are': 'do', 'am': 'do'}).get(m[1], 'did')} {m[2]} come from?", text)
        text = swap(r"\bbooking (?=(?:a|an|the|two|three|my|our|your|his|her|their|some|tickets|it|them)\b)", "reserving ", text)
        text = swap(r"\b(to|will|can|could|must|should|would|not|I|you|we|they|please|and|let us) book (?=(?:a|an|the|two|three|my|our|your|his|her|their|some|tickets|it|them)\b)", r"\1 reserve ", text)
        text = swap(r"\b(all|everything|everyone|both|whole)\b([^.,!?]*) at once\b", r"\1\2 together", text)
        text = self.idioms.swap(text)
        some = r"((?:(?:The|My|Your|His|Her|Our|Their|This|That|the|my|your|his|her|our|their|this|that) (?:[a-z-]+ ){0,2}?[a-z]+|It|it))"
        text = swap(rf"^{some} is (?:only |just )?an? ([a-z]+|\d+)-(minute|hour|day) (walk|drive|ride|flight|swim|climb)(?: away)?( from .+?)?(?=[.!?])",
                      lambda m: f"It takes {m[2]} {m[3]}{'' if m[2] in ('one', '1') else 's'} to {'fly' if m[4] == 'flight' else m[4]}{m[5] or ' from here'} to {m[1][0].lower() + m[1][1:]}" if m[2] in NUMBERS or m[2].isdigit() else m[0], text)
        text = swap(r"\b((?:is|are|am|was|were|will) )?(turn|turns|turned|turning) ([a-z-]+|\d+)(?=[.,!?]|$| (?:today|tomorrow|yesterday|last|next|this|in|on|soon)\b)",
                      lambda m: f"{'will be' if m[1] else {'turned': 'was', 'turns': 'is now'}.get(m[2], 'be')} {m[3]} years old" if m[3] in NUMBERS or m[3].isdigit() else m[0], text)
        text = swap(r"\bas (\w+) as (?:(?:I|you|he|she|it|we|they) (?:can|could)|possible)(?=[.,!?]|$| and\b| but\b)", r"very \1", text)
        text = swap(r"\bnot as (\w+) as (?:I|you|he|she|it|we|they) (?:used to be|once (?:was|were)|(?:was|were) before)(?=[.,!?]|$)", r"less \1 than before", text)
        text = swap(r"\bthan (?:I|you|he|she|it|we|they) (?:used to be|once (?:was|were)|(?:was|were) before)(?=[.,!?]|$)", "than before", text)
        text = swap(r"\b([Ii]s|[Aa]re) ((?:the|my|your|his|her|our|their) \w+|you|he|she|they) feeling\b", lambda m: f"{'Does' if m[1].lower() == 'is' else 'Do'} {m[2]} feel", text)
        text = swap(r"\b(open|opened|opens|opening|close|closed|lift|lifted|under|shut) the hood\b", r"\1 the bonnet", text)
        text = swap(r"\b(hood|bonnet) of (the|my|your|his|her|our|their|a) (car|truck|van|engine)\b", r"bonnet of \2 \3", text)
        text = swap(r"\b(a|the|this|no|some|what a) ((?:nice|big|great|lovely|little|bad|nasty|real|wonderful|pleasant|terrible|small|old|red) )?surprise(?=[.,!?]|$| (?:for|was|is|to|and|near|there)\b)", r"\1 \2unexpected-thing", text)
        text = swap(r"\bsurprises\b(?! (?:me|him|her|us|them|you|the|my|his|it)\b)", "unexpected-things", text)
        text = swap(r"\b(take|took|takes|taking) (it|the exam|the test) again\b", lambda m: f"{ {'take': 'do', 'took': 'did', 'takes': 'does', 'taking': 'doing'}[m[1]]} {m[2]} again", text) if re.search(r"\b(exam|test|course)s?\b", text) else text
        text = swap(r"\bany (better|worse|bigger|smaller|faster|easier|harder|louder|longer|older|younger|closer|further)\b", r"\1", text)
        text = swap(r"^According to ((?:the|my|your|his|her|our|their|a) (?:[a-z-]+ )?[a-z]+|him|her|them), ", lambda m: f"{({'him': 'He says', 'her': 'She says', 'them': 'They say'}).get(m[1]) or m[1][0].upper() + m[1][1:] + (' say' if m[1].endswith('s') and not m[1].endswith(('ss', 'news')) else ' says')} that ", text)
        text = swap(r"^Nothing makes (me|you|him|her|us|them) (\w+er) than (.+?)(?=[.!?])", lambda m: f"{m[3][0].upper() + m[3][1:]} makes {m[1]} {m[2][:-1]}st", text)
        text = swap(r"\b([Ii]s|[Ww]as) (this|that|the) (seat|chair|table|place) (?:taken|occupied)\b", r"\1 someone using \2 \3", text)
        text = swap(r"\b(this|that|the) (seat|chair|table|place) (is|was) (?:taken|occupied)\b", r"someone \3 using \1 \2", text)
        text = swap(r"\b(bill|total|cost|price|sum) (?:came|comes) to (?=(?:about |over |almost )?(?:[a-z-]+|\d+) \w+)", r"\1 was ", text)
        text = swap(r"\bwatches(?=[.,!?]|$| (?:for|in|at|from|and|as)\b)", lambda m: "wristwatches" if re.search(r"\b(?:and|clocks|sells|repairs|makes|two|three|many|some)\W+$", text[:m.start()]) else m[0], text)
        text = swap(r"\b(stand|stood|sleep|slept|sit|sat|cry|cried|talk|talked|laugh|laughed|sing|sang|argue|argued) all the way home\b", r"\1 on the way home", text)
        text = swap(r"\b(is|are|am|was|were) ((?:very |quite |really )?\w+) (at|in|to|with|for|about) (\w+) but ((?:very |quite |really )?)(\w+) (at|in|to|with|for|about)\b",
                      lambda m: f"{m[1]} {m[2]} {m[3]} {m[4]} but {m[1]} {m[5]}{m[6]} {m[7]}" if self.is_adjective(m[6]) else m[0], text)
        text = swap(r"(?<=[a-z]) at first\b(?! (?:light|sight|glance|[a-z]+))", " in the beginning", text)  # not angry at someone
        text = swap(r"\b(look|looks|looked|sound|sounds|sounded|is|was|are|were|be|smell|smells|taste|tastes) just like\b", r"\1 exactly like", text)
        text = swap(r"\bon (?:the|my|your|his|her|our|their) way back\b(?! to\b)", "while returning", text) if re.search(r"^On \w+ way back\b", text) else text
        text = swap(r"\beither (on|in|at|by|with|to|from|for|under|near) ", r"\1 ", text)
        text = swap(r"\b(on|in|at|by|with|to|from|for|under|near) ((?:[\w'-]+ ){0,2}[\w'-]+) or \1 ", r"\1 \2 or ", text)  # on Monday or on Tuesday
        text = swap(r"\b(I|you|he|she|we|they|He|She|We|They|You|who|[A-Z][a-z]+|(?:the|my|your|his|her|our|their|The|My|Your|His|Her|Our|Their) [a-z]+) (am|is|are|was|were) the only one (who|that)\b", r"\1 \2 the only person who", text)
        text = swap(r"\b(charged|charges|charge) (me|you|him|her|us|them|(?:the|my|his|her|our|their) [a-z]+) (?=(?:[a-z-]+|\d+) (?:dollar|euro|pound|cent|coin)s?\b)", lambda m: f"{ {'charged': 'made', 'charges': 'makes', 'charge': 'make'}[m[1]]} {m[2]} pay ", text)
        text = swap(r"\b(is|was|were|are|got|been) (?:fired|sacked)\b", r"\1 dismissed", text)
        text = swap(r"\b(websites?|internet|network|server|system|site)( is| was| are| were) down\b", r"\1\2 broken", text)
        text = swap(r"\b(milk|meat|fish|food|cheese|cream|soup|yoghurt|yogurt|chicken|ham) (?:(has|have|had) )?(?:gone|went) (?:off|bad)\b", lambda m: f"{m[1]} {'was' if m[2] == 'had' else 'is' if m[2] else 'became'} rotten", text)
        text = swap(r"\b(alarm|alarm clock|bell)( has| had|) (?:went|gone) off\b", r"\1\2 rang", text)
        text = swap(r"\b(call|calls|called|calling) (?=(?:the|my|our|his|her|their|a) (?:[a-z]+ )?(?:company|station|office|shop|bank|hotel|restaurant|school|hospital|police|ambulance|agency|helpline|taxi|number)\b(?! (?:a|an|the)\b))", lambda m: m[1].replace("calling", "phoning").replace("called", "phoned").replace("calls", "phones").replace("call", "phone") + " ", text)
        text = swap(r"^((?:When|Where) did (?:I|you|he|she|it|we|they|(?:the|your|my|his|her|our|their) [a-z]+)) last ", r"\1 ", text)
        text = swap(r"\b(get|gets|got|getting|need|needs|needed) (?:some |more |enough |a little |a good )?rest(?=[.,!?]|$| (?:and|before|after|now|today|tonight)\b)", lambda m: {"get": "rest-up", "gets": "rests-up", "got": "rested-up", "getting": "resting-up"}.get(m[1], m[1] + " to rest-up").replace("rests-up", "relaxes").replace("rested-up", "relaxed").replace("resting-up", "relaxing").replace("rest-up", "relax"), text)
        text = swap(r"\b(return|returns|returned|returning) (?=(?:the|this|that|these|those|my|your|his|her|our|their|it|them|some)\b(?! (?:day|morning|evening|night|week|month|year|summer|winter|time|same)\b))", lambda m: {"return": "give back", "returns": "gives back", "returned": "gave back", "returning": "giving back"}[m[1]] + " ", text)
        text = swap(r"\b((?:wrong|right|correct|exact|small|loose|enough|any|some|your|the|my|his|her) )change(?=[.,!?]|$| (?:for|at|in|back|on)\b)(?! in)", r"\1change-money", text) if re.search(r"\b(?:gave|give|keep|kept|counted|wrong|exact|loose|have|got|cashier|coins?)\b[^.]*\bchange\b", text) else text
        text = swap(r"\b(can't|cannot|can not|couldn't|could not) (\w+) until (?=\w)", lambda m: f"{'can' if m[1].startswith('can') else 'could'} {m[2]} after ", text)
        text = swap(r"\b[Ii]t(?: is|'s| was) (?:getting|really|very|so) (cold|hot|dark|late|warm|windy)(?= in here| outside|[.,!?]|$)", lambda m: f"the weather {'was' if 'was' in m[0] else 'is'}{' getting' if 'getting' in m[0] else ' very'} {m[1]}" if m[1] in ("cold", "hot", "warm") and (" when " in text or "in here" in text) else m[0], text)
        text = swap(r"\b(rain(?:s|ed|ing)?|snow(?:s|ed|ing)?|blow(?:s|ing)?|blew)( so| very| too| really|) hard\b", lambda m: m[1] + {" so": " so much", " too": " too much"}.get(m[2], " a lot"), text)
        text = swap(r"\b(work|works|worked|working|study|studies|studied|train|trained|try|tried) harder(?: than (?:anyone|everyone|anybody|everybody) else)?\b", lambda m: m[1] + (" more than the others" if " than " in m[0] else " more" if text[m.end():].startswith(" than") else " a lot"), text)
        text = swap(r"^Do (I|we|you|they) need ((?:a|an|the|your|some) [a-z]+) to (?=[a-z]+ (?:the|a|this|in|to)\b)", r"Must \1 have \2 to ", text)
        text = swap(r"\b([Nn]eed|[Nn]eeds) ((?:a|an|the|your|some) [a-z]+) to (?=[a-z]+ (?:the|a|this|in|to)\b)", lambda m: f"must have {m[2]} to ", text) if not re.search(r"\bdoes\b", text, re.I) else text
        text = swap(r"\bacross from\b", "near", text)
        text = swap(r"\b(walk|walks|walked|walking|drive|drives|drove|driving|go|goes|went|run|ran) past(?= (?:the|a|an|my|your|his|her|our|their)\b)", lambda m: {"walk": "pass", "drive": "pass", "go": "pass", "run": "pass", "walks": "passes", "drives": "passes", "goes": "passes", "walking": "passing", "driving": "passing"}.get(m[1], "passed"), text)
        text = swap(r"\bparking (?:lot|space)\b", "parking-lot", text)
        text = swap(r"\blawn ?mower\b", "lawnmower", text)
        text = swap(r"\b(phone|computer|music|laptop|radio|cable|bluetooth|connect\w*)\b([^.?!]*) (speakers?)\b", r"\1\2 loud\3", text)
        text = swap(r"\b(like|likes|liked|love|loves|loved|hate|hates|hated|enjoyed) it (here|there)\b", lambda m: f"{m[1]} {'this' if m[2] == 'here' else 'that'} place", text)
        text = swap(r"\b([Ww]ho |[Ss]omeone |[Ss]omebody |I |[Hh]e |[Ss]he |[Ww]e |[Tt]hey |[Yy]ou )(?:left|leaves|leave) ((?:the|my|your|his|her) (?:lights?|oven|stove|TV|radio|heating|computer|tap|iron|engine|lamp))((?: [a-z]+){0,3}?) on\b", r"\1did not turn off \2\3", text)
        text = swap(r"\b(lose|loses|lost) ((?:the|a|an|every|our|their|his|her|this|that) (?:[a-z]+ )?(?:match|game|race|fight|final|war|battle|election|contest))\b", lambda m: {"lose": "did not win" if re.search(r"\b(?:we|they|I|you)\s*$", text[:m.start()]) else "not win", "loses": "does not win", "lost": "did not win"}[m[1]] + " " + m[2], text)
        text = swap(r"\b(act|acts|acted|look|looks|looked) (?:the same|alike)(?=[.,!?]|$)", lambda m: {"s": "is", "d": "were"}.get(m[1][-1], "are") + " similar" if m[1].startswith("look") else m[0], text)
        text = swap(r"\b(so |too |)(slow|old|weak|small|new|fast) to run (?=(?:this|that|the|my|new|any) )", r"\1\2 to use ", text)
        text = swap(r"(?<=[a-z]) both (?=[a-z]+(?:ed|ght|ew|id|nt)\b)", " ", text)
        if alone := re.match(r"Only (I|you|he|she|we|they) ([a-z]+)\b", text):  # only he remembered: he was the only person who did
            past = alone[2] in ("was", "were", "had", "did", "could") or any(form == "past" for _, form in self.forms(alone[2])[:1])
            be = ("were" if alone[1] in ("you", "we", "they") else "was") if past else {"I": "am", "he": "is", "she": "is"}.get(alone[1], "are")
            text = f"{alone[1][0].upper()}{alone[1][1:]} {be} the only person who {text[alone.start(2):]}"
        for phrase, one in MULTI:
            text = swap(rf"\b(?:{phrase})(?![\w'-])" if not phrase.startswith("a (?=") else rf"\b{phrase}", one, text, flags=re.I)
        text = swap(r"\bBASE:([a-z]+)", lambda m: next((b for b, form in self.forms(m[1]) if form == "ing"), m[1]), text)
        text = swap(r"\b(looks?|looking|looked) forward to ([a-z]+ing)\b", lambda m: f"{'hoped' if m[1] == 'looked' else 'hopes' if m[1] == 'looks' else 'hoping' if m[1] == 'looking' else 'hope'} to {next((b for b, f in self.forms(m[2]) if f == 'ing'), m[2])}", text)
        text = swap(r"\b(too [a-z]+) for ([a-z]+ing)\b", lambda m: next((f"{m[1]} to {b}" for b, f in self.forms(m[2]) if f == "ing" and m[2] not in self.known), m[0]), text)
        text = swap(r"\b(I|you|he|she|it|we|they) (am|is|are|was|were) (\w+ (?:at|with|of|for|about|in) [^,.]+?),? but (\w+ (?:at|with|of|for|about|in) )", lambda m: f"{m[1]} {m[2]} {m[3]}, but {m[1] if m[1] == 'I' else m[1].lower()} {m[2]} {m[4]}", text, flags=re.I)  # good at maths but bad at spelling
        text = swap(r"\b(more [a-z]+|[a-z]+er) than (?:anyone|anybody|anything|everyone|everybody|everything)(?: else)?\b", lambda m: "most " + m[1][5:] if m[1].startswith("more ") else next((w for b, f in self.forms(m[1]) if f == "er" for w in (m[1][:-2] + "est",)), m[0]), text)
        text = swap(r"\b(more [a-z]+|[a-z]+er) than any other \w+\b", lambda m: "most " + m[1][5:] if m[1].startswith("more ") else next((w for b, f in self.forms(m[1]) if f == "er" for w in (m[1][:-2] + "est",)), m[0]), text)
        text = swap(r"^(?:Excuse me|Sorry|I'm sorry|Pardon me|Well|Oh|Hey|Hello|Hi|Look|Listen), (?=\w+ \w)", "", text)
        text = swap(r", (?:is|are|was|were|do|does|did|has|have|had|can|could|will|would|should|am|ai)(?:n't| not)? (?:I|you|he|she|it|we|they|there)\?$", ".", text)  # it was good, wasn't it?
        text = swap(r"^it(?:'s| is| was| will be) (\w+er|more \w+) (today|tonight|this \w+|here) than (?:it (?:was|is) )?(?=\w+)", r"\2 is \1 than ", text, flags=re.I)  # it's colder today than yesterday
        text = swap(r"\b(as|than) (I|you|he|she|we|they) (?:do|does|did|am|is|are|was|were|can|could|have|has|had|will|would)(?=[.,!?]|$)", lambda m: m[1] + " " + {"I": "me", "he": "him", "she": "her", "we": "us", "they": "them"}.get(m[2], m[2]), text)
        text = swap(r"\b(costs?) twice as much as\b", lambda m: f"{'is' if m[1] == 'costs' else 'was'} twice as expensive as", text)
        text = swap(r"\b(twice|\w+ times) as (?:much|many)((?: [a-z]+)?) as\b", lambda m: f"{'two times' if m[1].lower() == 'twice' else m[1]} more{m[2]} than", text)
        text = swap(r"^How[- ]long (?:does|did|will|would) it take(?: (me|you|him|her|us|them))? to ", lambda m: f"How-long {re.search('does|did|will|would', m[0])[0]} {({'me': 'I', 'him': 'he', 'her': 'she', 'us': 'we', 'them': 'they'}.get(m[1], m[1]) or 'someone')} ", text, flags=re.I)
        text = swap(r"\b(?:do|would) you mind if (I|we) ([a-z]+)\b", lambda m: f"can {m[1]} " + next((b for b, f in self.forms(m[2]) if f == "past"), m[2]), text, flags=re.I)
        text = swap(r"^(I|You|He|She|It|We|They|(?:The|My|Your|His|Her|Our|Their) \w+) (\w+) (more|less) now(?=[.!?]|$)", r"\1 now \2 \3", text)  # he works more now
        text = swap(r"\b(pa(?:y|ys|id|ying)|got|get|gave|give|a \w+) (a|the|his|her|my|their) fine(?=[.,!?]|$| for | because | of )", r"\1 \2 fine-money", text)
        text = swap(r"\bfished\b", "caught fish", text)
        text = swap(r"\b(to|(?:could|can|do|does|did|will|would) not|could|can|will|would|we|they|you|I) fish(?=[.,!?]|$| (?:in|with|together|every|at|from|and|on|here|there)\b)", r"\1 catch fish", text)
        text = swap(r"\b(go|goes|went|going|gone) fishing\b", r"\1 to catch fish", text)
        text = swap(r"\b(is|was|are|were|been|like|likes|liked|love|loves|loved|enjoy|enjoys) fishing\b", r"\1 catching fish", text)
        text = swap(r"\b(pay|pays|paid|earn|earns|earned|spend|spends|spent|cost|costs)( me| you| him| her| us| them)? (very little|too little|little|a lot|very much|too much|so much|enough)(?=[.,!?]|$| for | and | but )", r"\1\2 \3 money", text)
        text = swap(r"\bbetween (\w+) and (\w+)(?=[.,!?]|$)", lambda m: f"after {m[1]} and before {m[2]}" if m[1] in HOURS and m[2] in HOURS else m[0], text)  # he comes between two and four
        text = swap(r"\b(spent|spends|spend) ((?:the|a|an|all|two|three|four|five|many|most|half)(?: (?:whole|entire|day|long|of the))? \w+) ([a-z]+ing)\b([^.,!?]*)", self.spent, text)
        text = swap(r"\b(the|my|your|his|her|our|their|a|an) (\d+(?:th|st|nd|rd)|[a-z]+(?:th|nd|st|rd)) ([a-z]+)\b", lambda m: f"{m[1]} {m[3]} rank-{ORDINALS[m[2]]}" if m[2] in ORDINALS and self.is_noun(m[3]) else m[0], text, flags=re.I)  # the fifth floor: floor five
        text = swap(r"\b(costs?) (?:(\w+ times) )?(?:(much|a lot|far) )?(more|less) than\b", lambda m: f"{'is' if m[1] == 'costs' else 'was'} {m[2] + ' ' if m[2] else ''}{'much ' if m[3] else ''}{m[4]} expensive than", text)
        text = swap(r"\b(the|my|your|his|her|our|their|good|low|high|better|more) pay(?= (?:is|was|will|went|has|had|and)\b|[.,!?]|$)", r"\1 salary", text, flags=re.I)
        text = swap(r"\b(I|You|He|She|We|They|he|she|you|we|they) ((?:must|might|may|can't|cannot) be|am|is|are|was|were) ((?:already |only |now )?(?:at[- ]least|at[- ]most|least-n|most-n|about|almost|nearly|over|under|not yet) )([a-z-]+|\d+)(?=[.,!?]|$)", lambda m: m[0] + " years old" if m[4] in NUMBERS or m[4].split("-")[0] in NUMBERS or m[4].isdigit() else m[0], text)
        text = swap(r"\b(broke|break|hurt|cut|burnt|burned|injured|sprained|twisted|lost|tore) (my|your|his|her|our|their) (\w+) (?=[a-z]+ing\b)", lambda m: f"{m[0]}while {({'my': 'I was', 'your': 'you were', 'his': 'he was', 'her': 'she was', 'our': 'we were', 'their': 'they were'})[m[2]]} ", text)  # he broke his arm playing football
        text = swap(r"\b(mov\w+|liv\w+|went|goes|go|going|driv\w+|drove|stay\w*|grew up|cottage|farm|house|holiday|weekend|day|life|walk\w*)((?: out)? (?:to|in|into)) the country(?=[.,!?]|$| and| with| for)", r"\1\2 the countryside", text)
        text = swap(r"\b((?:is|was|are|were) not|is|was|are|were|be|isn't|wasn't|aren't|weren't) his(?=[.,!?]|$| and| or| but)", lambda m: ("does not belong" if m[1] in ("isn't", "is not") else "do not belong" if m[1] in ("aren't", "are not") else "did not belong" if "n't" in m[1] or "not" in m[1] else {"is": "belongs", "are": "belong", "was": "belonged", "were": "belonged"}.get(m[1], "belong")) + " to him", text)
        text = swap(r"^((?:Please |Don't )?[A-Z]?[a-z]+ [^.,!?]*?) before you (hurt|break|fall|burn|lose|forget|cut|spill|drop|kill|catch|get)\b", lambda m: f"{m[1]} so that you do not {m[2]}" if m[1].split()[0].lower() in ("put", "stop", "please", "slow", "take", "go", "sit", "close", "turn", "move", "write", "hold", "be", "come", "leave") else m[0], text)
        text = swap(r"\b(I|you|he|she|it|we|they)(?:'d| had| would) better ", r"\1 should ", text, flags=re.I)
        text = swap(r"^((?:I|We) .*), please(?=[.!?]*$)", r"\1", text)
        if (m := re.match(r"((?!If\b)[A-Z][a-z]+)( [^,.?!]*|), (or|and) (you|we|he|she|it|they)(?: will|'ll) (.+)", text)) and any(f == "base" and self.is_verb(b) and not self.is_noun(b) or m[1] in ("Hurry", "Stop", "Help", "Work", "Study", "Call", "Turn", "Walk", "Drink", "Water") for b, f in self.forms(m[1].lower())):
            text = f"If you {'do not ' if m[3] == 'or' else ''}{m[1].lower()}{m[2]}, {m[4]} will {m[5]}"  # hurry up, or you'll be late
        text = swap(r"\b(?:would|do) you mind ([a-z]+ing)\b", lambda m: "please " + next((b for b, f in self.forms(m[1]) if f == "ing"), m[1]), text, flags=re.I)
        text = swap(r"\bsuch (an? )?(?=([a-z]+)\b)", lambda m: (m[1] or "") + ("very " if any(self.is_adjective(b) for b, f in self.forms(m[2])) else "similar "), text)
        text = swap(rf"\b((?:an?|the|one)(?: \w+)?) ({'|'.join(DAYS)}) (morning|evening|afternoon|night|day)\b", lambda m: f"{m[1]} {m[3]} {'in' if m[2].lower() in MONTHS else 'on'} {m[2]}", text, flags=re.I)  # a cold December evening
        text = swap(rf"\b(every|last|next|this|each|(?:a|an|one|that|the)(?: \w+)?) ({'|'.join(DAYS)})\b", lambda m: m[0].lower(), text, flags=re.I)
        out, lowered = re.findall(r"(?:clock|rank)-[\w-]+|[A-Za-z][A-Za-z'-]*|\d+|[,;:]", text), -9
        for i, word in enumerate(out):
            low, plain = word.lower(), word.removesuffix("'s")
            if word in ("USED", "LETUS", "anearly"):
                continue
            if word.startswith("named-") and word[6:7].isupper():
                self.names.add(word[6:].replace("-", " "))
                continue
            if i and word[0].isupper() and (out[i - 1] in ("the", "a", "an") or lowered == i - 1) and self.forms(low) and plain not in self.names:
                out[i], lowered = low, i  # the North Wind
                continue
            is_name = word[0].isupper() and low not in ("i", "god") and (plain in self.names or i == 0 and (self.someone(word, out[1:]) or self.alone(low, out[1:2]) or self.before_name(low, out[1:2])) or i == 0 and plain in self.people and not (out[1:2] and (out[1].lower() in DETS or out[1].lower() in OWNERS or out[1].lower() in PRONOUNS)) or (i > 0 and out[i - 1] not in (":", ";")) or not (self.forms(plain.lower()) or self.closed(low) or plain.lower().split("-")[0] in ("long",)))
            if is_name:
                self.names.add(plain)
            out[i] = word if is_name else low.replace(";", ",").replace(":", ",")
        whole = []
        for word in out:  # Billy Butcher is one person
            plain = word.removesuffix("'s")
            if whole and word[0].isupper() and word not in ("USED", "LETUS") and whole[-1][0].isupper() and not whole[-1].endswith("'s") and not {plain.lower().removesuffix("s"), whole[-1].lower().removesuffix("s")} & {day.lower() for day in DAYS} and "I" not in (plain, whole[-1]):
                whole[-1] += " " + word
                self.names.add(whole[-1].removesuffix("'s"))
            else:
                whole.append(word)
        return whole

    def alone(self, word, after):
        """An animal without "the" is someone's name: Wolf was kind."""
        return self.words.is_a(word, "animal") and word not in ("animal", "bird", "chicken", "duck", "goose", "turkey", "lamb") and bool(after) and any(self.is_verb(b) and form in ("s", "past") or b in ("is", "was", "has", "had") for b, form in [(after[0], ""), *self.forms(after[0])])

    def someone(self, word, after):
        """Whether a first word like Joy or Hope is a person here: Joy came home, but hope is good."""
        if word.removesuffix("'s") not in NAMELIKE or not after:
            return False
        if word.endswith("'s"):  # Star's owner slept
            return not after[0][0].isupper() and self.is_noun(after[0])
        while after[1:] and after[0] in ("never", "always", "often", "just", "really", "still", "also", "only", "will", "would", "can", "could", "did", "does", "doesn't", "didn't", "can't", "couldn't", "won't", "not"):
            after = after[1:]
        if after[0] == "and":
            return after[1:2] != [] and after[1][0].isupper()
        if after[0] in ("is", "was", "isn't", "wasn't"):
            rest = [w for w in after[1:] if w not in ("very", "not", "so", "too", "always", "still", "never")]
            return bool(rest) and (rest[0] in PERSONS or (rest[0] in DETS or rest[0] in OWNERS) and any(self.is_folk(b) for w in rest[1:3] for b, _ in self.forms(w)))
        bases = {b for b, _ in self.forms(after[0])}
        if after[0] in ("has", "had") and after[1:]:  # Joy has a dog
            return after[1] in ("a", "an", "two", "three") and any(self.words.topic.get(self.known.get(b)) in ("Life", "People", "Things", "Everyday") and b not in ("price", "cost", "value", "prize") or b in ("dog", "cat") for w in after[2:4] for b, _ in self.forms(w))
        if bases & {"come", "go"}:
            return after[1:2] != [] and after[1] in ("home", "back", "in", "to", "from", "with", "late", "early", "here", "over")
        return bool(bases & PERSONAL)

    def before_name(self, word, after):
        """Whether a first word is part of the name after it: Brave Wolf ran, but poor Rose cried."""
        if not after or not after[0][0].isupper() or after[0].lower() in DAYS or after[0].lower() == "i" or self.closed(word) or self.is_time_word(word) or word in ("yesterday", "today", "tomorrow", "tonight", "poor", "dear") or self.is_verb(word) or any(self.is_verb(b) for b, _ in self.forms(word)):
            return False
        return self.is_noun(word) or self.is_adjective(word) and after[0].removesuffix("'s") not in self.people

    # ---- Someone or something ----

    @rule
    def np(self, i):
        """One, or a list: "the lion, the wolf and the fox"."""
        t, both = self.t, None
        if t[i:i + 1] == ["only"] and t[i + 1:i + 2] not in (["a"], ["an"]) and not (t[i + 1:] and (t[i + 1] in NUMBERS or t[i + 1].isdigit())):  # only the king knew
            yield from ((end, c, np.but(words=[("single", ""), *np.words])) for end, c, np in self.np(i + 1) if np.words)
        if i < len(t) and t[i] in ("either", "neither", "both") and (t[i] != "both" or "and" in t[i:]):
            both, i = t[i], i + 1
        states = [(end, cost, [one]) for end, cost, one in self.one(i)]
        if both is None:
            yield from ((end, cost, some[0]) for end, cost, some in states)
        for _ in range(8):
            more = []
            for end, cost, some in states:
                if end >= len(t):
                    continue
                j, last = end, None
                if t[j] == ",":
                    j, last = j + 1, ","
                if j < len(t) and t[j] in ("and", "or", "nor"):
                    j, last = j + 1, t[j]
                if last is None or last != "," and both and last != {"either": "or", "neither": "nor", "both": "and"}[both]:
                    continue
                for end2, cost2, one in self.one(j):
                    if one.pron in ("this", "who") and both is None and last == ",":
                        continue
                    if one.words and not one.det and t[j] in ("thought", "left", "felt", "saw", "fell", "rose", "cut", "hit", "cast", "found", "ground") and some[0].det:  # he looked at the stars and thought of home
                        cost2 += 0.8
                    if last == ",":
                        more.append((end2, cost + cost2 + 0.15, [*some, one]))
                    else:
                        items = [*some, one]
                        if t[end] == "," and len(some) == 1 and one.pron in ("he", "she", "it", "we", "they", "i") and self.t[j] in ("he", "she", "it", "we", "they", "i"):  # he forgot the toast, and it burned
                            cost2 += 1.5
                        cost2 += 1.5 * (self.is_time(one) != self.is_time(some[0]))  # in the morning and tea
                        yield end2, cost + cost2 + 0.1, Np(items=items, conj="and" if last == "and" else "or", neg=last == "nor")
                        more.append((end2, cost + cost2 + 0.15, items)) if last == "and" else None
            states = sorted(more, key=lambda s: s[1])[:6]
            if not states:
                return

    @rule
    def one(self, i):
        for end, cost, np in self.plain(i):
            yield end, cost, np
            yield from self.after(end, cost, np)

    def after(self, i, cost, np, deep=0):
        """What comes after the noun: "of the king", "with the red hat", "who sleeps", "that he built"."""
        t = self.t
        if i >= len(t) or deep > 2:
            return
        found = []
        if t[i].startswith("rank-") and np.words:  # page ten
            w = t[i].removeprefix("rank-")
            found.append((i + 1, -0.5, np.but(rank=HOURS.get(w) or int(w))))
        if t[i].startswith("named-") and np.words:  # a man called Wolf
            found.append((i + 1, -0.5, np.but(rels=[*(np.rels or []), Clause(verb="name", obj=Np(name=t[i][6:].replace("-", " ")), subj=Np(gap=True), passive=True)])))
        if t[i] == "of" and not np.name and np.pron not in ("i", "he", "she", "it", "we", "you", "they"):
            found += [(end, c + (0.6 if owner.items and not owner.items[0].det and owner.items[-1].det == "a" else 0), np.but(owner=owner, of=True)) for end, c, owner in self.np(i + 1) if not np.owner]
        elif t[i] in PREPS and t[i] not in ("as", "like") and (not np.pron or np.pron in ("everyone", "someone", "nobody", "something", "nothing", "everything")):
            head = np.words[-1][0] if np.words else ""
            near = t[i] == "to" and head in ("way", "road", "ticket", "key", "answer", "door", "entrance", "bridge", "path", "trip", "journey") or t[i] == "with" and self.words.topic.get(self.known.get(head)) and self.edible(head)
            found += [(end, c + (0.35 if not near or t[i] == "with" and not (place.words and self.edible(place.words[-1][0])) else -0.08), np.but(pps=[*(np.pps or []), (t[i], place)])) for end, c, place in self.one(i + 1)]
        j = i + (t[i] == ",")
        if np.pron not in ("i", "it", "she") and not (np.pron in ("he", "they", "we", "you") and t[j:j + 1] == ["that"]):  # tell him that I'm waiting
            found += [(end + (j > i and end < len(t) and t[end] == ","), c + 0.3 * (j > i) - 0.01 * (end - j), np.but(rels=[*(np.rels or []), rel])) for end, c, rel in self.rel(j)
                      if not (j > i and rel.bare) and not (np.pron not in (None, "everything", "something", "nothing", "everyone", "someone", "nobody") and rel.bare)]
        if t[i] == "to" and not np.owner and (np.pron in ("something", "nothing", "everything", "someone", "nobody") or np.words and np.det in ("a", "", "no") and not self.is_time(np)):  # nothing to eat, a book to read
            found += [(end, c + 0.15, np.but(rels=[*(np.rels or []), vp.but(subj=GAP, passive=True, modal="can", obj=None, tense="")])) for end, c, vp in self.vps(i + 1, "base", True) if isinstance(vp, Clause) and vp.obj is GAP and not vp.inner]
        if t[i:i + 1] == ["as"] and any(w == "same" for w, _ in np.words or []):
            found += [(end, c - 0.1, np.but(pps=[*(np.pps or []), ("same-as", who)], words=[p for p in np.words if p[0] != "same"])) for end, c, who in self.np(i + 1)]
        if t[i] == "," and (np.words or np.name):  # Rex, the king's dog, slept
            for end, c, vp in self.pred(i + 1, False):
                if (end == len(t) or t[end] == ",") and not vp.lost and not vp.inner and len(vp.comp) == 1 and vp.comp[0][0] in ("is", "who") and not vp.comp[0][4:5] == (True,):
                    if vp.comp[0][0] == "is" or not (vp.comp[0][4].pron or vp.comp[0][4].name or vp.comp[0][4].items or vp.comp[0][4].asks):
                        found.append((end + (end < len(t)), c + 0.8, np.but(rels=[*(np.rels or []), vp.but(subj=GAP, bare=True)])))
        if t[i] == "," and np.words:  # a child, small and cold
            for end, c, item in self.what(i + 1):
                some, k = [item], end
                while t[k:k + 1] in (["and"], [","]):
                    more = [(e, one) for e, _, one in self.what(k + 1) if one[0] == "is" and not one[4]]
                    if not more:
                        break
                    k, one = more[0]
                    some.append(one)
                if all(one[0] == "is" and not one[4] and self.is_adjective(one[1]) for one in some) and (k == len(t) or t[k] == ","):
                    found.append((k + (k < len(t)), 0.3, np.but(words=[*[(one[1], one[2]) for one in some], *np.words])))
        for end, c, more in found:
            yield end, cost + c, more
            yield from self.after(end, cost + c, more, deep + 1)

    @rule
    def rel(self, i):
        """A relative clause. Whoever it's about is the GAP in it."""
        t = self.t
        if i >= len(t):
            return
        w = t[i]
        if w in ("who", "that", "which", "whom"):
            yield from ((end, c, vp.but(subj=GAP)) for end, c, vp in self.vps(i + 1, "fin", False))
            for end, c, who in self.np(i + 1):
                yield from ((end2, c + c2 + 0.05, vp.but(subj=who)) for end2, c2, vp in self.vps(end, "fin", True))
        elif w == "whose":
            for end, c, what in self.plain(i + 1):
                what = what.but(owner=GAP, det="the")
                yield from ((end2, c + c2, vp.but(subj=what)) for end2, c2, vp in self.vps(end, "fin", False))
                for end1, c1, who in self.np(end):  # whose book we are reading
                    yield from ((end2, c + c1 + c2, vp.but(subj=who, obj=what)) for end2, c2, vp in self.vps(end1, "fin", True) if isinstance(vp, Clause) and vp.obj is GAP)
        elif w in ("where", "when"):
            for end, c, claim in self.claim(i + 1) if w == "where" and i and t[i - 1] not in ("me", "him", "us", "them", "you", "it", "know", "ask", "tell") or i and self.is_time(Np(words=[(next((b for b, f in self.forms(t[i - 1]) if f in ("base", "s")), t[i - 1]), "")])) else ():
                yield end, c, claim.but(where=GAP)
        elif w in PREPS and t[i + 1:i + 2] and t[i + 1] in ("which", "whom"):
            for end, c, claim in self.claim(i + 2):
                yield end, c, claim.but(where=GAP) if w in ("in", "on", "at") else claim.but(pps=[(w, GAP), *(claim.pps or [])]) if isinstance(claim, Clause) else claim
        else:
            for form in ("part", "ing"):
                for end, c, vp in self.vps(i, form, False):
                    if isinstance(vp, Clause) and (end > i + 1 or form == "ing"):
                        yield end, c + 0.6, vp.but(subj=GAP, passive=form == "part", tense="past" if form == "part" else "", bare=True)
            if w in OWNERS or w in DETS or w in PRONOUNS and w not in ("me", "him", "us", "them") or w[0].isupper():
                for end, c, who in self.one(i):
                    if not who.rels:
                        yield from ((end2, c + c2 + 0.8, vp.but(subj=who, bare=True)) for end2, c2, vp in self.vps(end, "fin", True))

    @rule
    def plain(self, i):
        """Up to the noun itself: "my two old dogs", "the king's daughter", "she"."""
        t = self.t
        if i >= len(t):
            return
        w = t[i]
        if w in SELF:
            yield i + 1, 0, Np(pron=SELF[w], own=True)
        if w == "each-other":
            yield i + 1, 0, Np(pron="each-other")
        if w in ("mine", "yours", "hers", "ours", "theirs"):
            yield i + 1, 0, Np(words=[("thing", "")], owner=Np(pron=PRONOUNS[w]), det="the")
            return
        if w in PRONOUNS:
            np = Np(pron=PRONOUNS[w], many=w in ("we", "they", "these", "those", "us", "them") or None)
            yield i + 1, 0.3 if w in ("that", "this", "these", "those", "her") else 0, np
            if w in ("something", "someone", "nothing", "everything", "anything", "somebody", "nobody"):
                for end, base, form, c in self.readings(i + 1):
                    if form == "base" and self.is_adjective(base):
                        yield end, c + 0.1, np.but(words=[(base, "")])
        if w == "none-of":  # none of them: they, and not
            yield from ((end, c, who.but(none=True)) for end, c, who in self.plain(i + 1) if who.det == "the" or who.pron)
            return
        if w[0].isupper() and w.lower().removesuffix("s") in DAYS:  # on Sundays
            day = w.lower().removesuffix("s")
            yield i + 1, 0, Np(words=[(day + "-month" * (day in ("march", "may")), "")], det="")
            return
        if w in ORIGIN and t[i + 1:i + 2] and t[i + 1][0].islower() and self.is_noun(self.forms(t[i + 1])[0][0] if self.forms(t[i + 1]) else "") and not self.closed(t[i + 1]) and t[i + 1] not in ADVERBS | {"well", "better", "fast", "today"} or w[:-1] in ORIGIN | PEOPLES and w[-1] == "s":
            yield from self.nominal(i, Np(det=""), 0)  # Japanese food, Algerians
        if w[0].isupper():
            if w.endswith("'s"):
                yield from self.nominal(i + 1, Np(owner=Np(name=w[:-2]), det="the"), 0)
            else:
                yield i + 1, 0, Np(name=w, words=[("language", "")]) if w in LANGUAGES.split("|") and not (i + 1 < len(t) and self.is_noun(t[i + 1]) and not self.closed(t[i + 1]) and t[i + 1] not in ADVERBS | {"well", "better", "fast", "today"}) else Np(name=w)
            return
        if w == "what":  # what we see depends on what we know
            for end, c, who in self.np(i + 1):
                yield from ((end2, c + c2 + 0.6, Np(pron="something", rels=[vp.but(subj=who)])) for end2, c2, vp in self.vps(end, "fin", True))
            yield from ((end, c + 0.6, Np(pron="something", rels=[vp.but(subj=GAP)])) for end, c, vp in self.vps(i + 1, "fin", False))
        if w in ("whoever", "whatever", "anyone", "everyone", "everything"):
            who = Np(pron="everyone" if w in ("whoever", "anyone", "everyone") else "everything")
            some = i + 1 if w in ("whoever", "whatever") else i + 2 if t[i + 1:i + 2] in (["who"], ["that"]) else None
            if some:
                yield from ((end, c, who.but(rels=[vp.but(subj=GAP)])) for end, c, vp in self.vps(some, "fin", False))
                if w == "whatever":
                    for end, c, subject in self.np(some):
                        yield from ((end2, c + c2, who.but(rels=[vp.but(subj=subject)])) for end2, c2, vp in self.vps(end, "fin", True))
        if w == "which" and t[i + 1:i + 2] == ["of"]:  # which of the two roads
            yield from ((end, c, Np(asks=True, words=[("one-of", "")], owner=who, of=True) if who.words else Np(pron="who")) for end, c, who in self.np(i + 2))
        if w in ("who", "what", "whom"):
            yield i + 1, 0, Np(pron="who", thing=w == "what")
            if w == "what":  # what music do you like
                yield from ((end, c + (0.05 if i == 0 or self.t[i - 1] in PREPS else 0.5), np) for end, c, np in self.nominal(i + 1, Np(asks=True, det="the"), 0) if np.words)
            return
        if w == "whose":
            yield from self.nominal(i + 1, Np(owner=Np(pron="who"), det="the"), 0)
            return
        if w == "which" or w == "what":
            yield from self.nominal(i + 1, Np(asks=True, det="the"), 0)
            return
        if w == "how-many":
            yield from self.nominal(i + 1, Np(number="?", asks=True), 0)
            return
        np, start = Np(det=""), i
        while i < len(t):
            w = t[i]
            if np.owner and (w in OWNERS or w in SURE or w in ("a", "an", "another", "some", "any")):  # he bought her a ring
                break
            if w == "another" and t[i + 1:i + 2] == ["one"]:
                yield i + 2, 0, np.but(det="a", one=True, words=[("another", "")], ones=True)
            if w in ("a", "an", "another", "some", "any"):
                np = np.but(det="a", one=w in ("a", "an", "another") or None, number="some" if w == "some" else np.number, words=[("another", "")] if w == "another" else np.words)
            elif w in SURE:
                np = np.but(det="the", here=w == "this" or None)
            elif w in ("every", "each", "all"):
                np = np.but(det="every", whole=w == "all" or None, one=w != "all" or None)
            elif w == "no":
                np = np.but(det="no")
            elif w in BOUNDS:
                np = np.but(bound=BOUNDS[w])
            elif w == "anearly":
                np = np.but(words=[*(np.words or []), ("almost", "")])
            elif w == "only" and t[i + 1:i + 2] and (t[i + 1] in NUMBERS or t[i + 1].isdigit()):
                np = np.but(only=True)
            elif w in ("first", "last", "next") and np.det == "the" and t[i + 1:i + 2] and t[i + 1] in NUMBERS and t[i + 1] != "one":  # the first two chapters
                np = np.but(words=[*(np.words or []), (w, "")])
            elif w in OWNERS and t[i + 1:i + 2] and t[i + 1] in ("every", "each", "the", "a", "an", "this", "that", "his", "my", "your", "again", "to"):  # visited her every week
                break
            elif w in OWNERS:
                np = np.but(owner=Np(pron=OWNERS[w]), det="the")
            elif w == "most" and np.det == "the" and t[i + 1:i + 2] != ["of"]:  # the most beautiful woman
                break
            elif w in DEGREES and t[i + 1:i + 2] in (["many"], ["much"], ["few"], ["little"]):  # too much money
                np = np.but(number="few" if t[i + 1] in ("few", "little") else "many", very=DEGREES[w])
                i += 1
            elif w in ("many", "much", "most", "several", "more"):
                np = np.but(number="most" if w == "most" else "many", more=w == "more" or None, told=w in ("many", "much", "several") or None)
            elif w in ("few", "little", "less", "fewer") and not (w == "little" and i > start):
                np = np.but(number="few", more=w in ("less", "fewer") or None)
            elif w == "both":
                np = np.but(number=2, det="the")
            elif w in ("half", "enough"):
                np = np.but(words=[(w, "")])
            elif w in NUMBERS or w.isdigit() or i > start and w in ("hundred", "thousand"):
                n, i = self.count(i)
                np = np.but(number=n)
                continue
            else:
                break
            i += 1
        if i > start and not np.owner:
            alone = 0.6 if t[start:i] == ["all"] else 1.2 if np.number is not None or np.det == "every" else 9
            if alone < 9 and t[start] != "no":
                yield i, alone, np.but(pron="those" if np.det != "every" else "everything")
        yield from self.nominal(i, np, 0 if i > start else 0.02)

    def count(self, i):
        """Twenty-one, three hundred, 42."""
        n = 0
        while i < len(self.t):
            w = self.t[i]
            if w.startswith("clock-"):
                _, hour, minutes = w.split("-")
                n = Clock(hour)
                n.minutes = int(minutes)
                return n, i + 1
            parts = w.split("-")
            if w.isdigit():
                n += int(w)
            elif all(p in NUMBERS for p in parts):
                n += sum(NUMBERS[p] for p in parts)
            elif w in ("hundred", "thousand"):
                n = (n or 1) * (100 if w == "hundred" else 1000)
            else:
                break
            i += 1
        return n, i

    def nominal(self, i, np, cost):
        """Adjectives and then nouns, and an owner on the way: "the old king's daughter"."""
        t, stack = self.t, [(i, list(np.words or []), cost, False)]
        sure = np.det or np.owner or np.number is not None
        while stack:
            i, words, cost, noun = stack.pop()
            if i >= len(t):
                continue
            j, degree = i, ""
            if t[j] in DEGREES and not noun:
                degree, j = DEGREES[t[j]], j + 1
            if t[j:j + 1] in (["and"], [","]) and words and not noun and j > i - 1:
                for end, base, form, c in self.readings(j + 1):
                    if form == "base" and self.is_adjective(base):
                        stack.append((end, [*words, (base, "")], cost + c + 0.05, False))
            if j < len(t) and t[j].endswith("'s") and t[j][0].islower() and not degree:
                for base, form in self.forms(t[j][:-2]):
                    if form in ("base", "s") and self.is_noun(base):
                        yield from self.nominal(j + 1, Np(det="the", owner=np.but(words=[*words, (base, "")], number="many" if form == "s" and np.number is None else np.number)), cost)
            w0 = t[j] if j < len(t) else ""
            if w0[:1].isupper() and not degree and not noun and w0 not in ("USED", "LETUS", "I") and w0.lower().removesuffix("s") not in DAYS and w0 not in ORIGIN and w0.removesuffix("s") not in ORIGIN | PEOPLES and not w0.endswith("'s"):
                if np.det == "the" and not np.owner and not words and np.number is None:  # the Quran
                    yield j + 1, cost + 0.3, Np(name=w0)
                if j + 1 < len(t) and t[j + 1][0].islower() and not self.closed(t[j + 1]):  # a YouTube channel
                    for end, c, said in self.nominal(j + 1, np.but(words=words), cost + 0.3):
                        if said.words and not said.unknown:
                            yield end, c, said.but(pps=[*(said.pps or []), ("with", Np(name=w0))])
            if not degree and (w0 in ORIGIN or w0.removesuffix("s") in ORIGIN | PEOPLES):  # a Canadian company, two Canadians
                land = (ORIGIN | PEOPLES).get(w0) or (ORIGIN | PEOPLES)[w0.removesuffix("s")]
                if w0 in ORIGIN:
                    for end, c, said in self.nominal(j + 1, np.but(words=words), cost):
                        if said.words and said.words[-1][0] in ABOUT_LANGUAGE and w0 in LANGUAGES.split("|"):
                            yield end, c, said.but(pps=[*(said.pps or []), ("of-language", Np(name=w0, words=[("language", "")]))])
                        else:
                            yield end, c, said.but(pps=[*(said.pps or []), ("origin", Np(name=land))])
                if np.owner and w0 in LANGUAGES.split("|"):  # my French
                    yield j + 1, cost, np.but(words=[*words, ("language", "")], called=w0)
                if w0 not in ORIGIN or np.det and not np.owner:  # the Dutch, a Canadian
                    many = w0 not in ORIGIN and w0 not in PEOPLES or not np.one
                    yield j + 1, cost + (0 if w0 not in ORIGIN else 0.7), np.but(words=[*words, ("people" if many else "person", "")], many=many or None, number="many" if many and np.number is None and np.det != "every" else np.number, pps=[("origin", Np(name=land))])
                continue
            if words and not noun and not degree and t[j] in ("one", "ones"):  # the red one
                yield j + 1, cost, np.but(words=words, ones=True, number="many" if t[j] == "ones" and np.number is None else np.number)
            for end, base, form, c in self.readings(j):
                base = "single" if base == "only" else base
                c += cost
                if self.is_adjective(base) and form in ("base", "er", "est"):
                    mark = "most" if form == "est" else "excess" if form != "base" else degree
                    bare = base in self.both
                    if not noun:
                        stack.append((end, [*words, (base, mark)], c, False))
                    if np.det in ("the", "every") or np.number is not None:  # the poor
                        yield end, c + (0.3 if bare else 1), np.but(words=[*words, (base, mark)])
                    elif bare and form == "base" and not degree:
                        yield end, c + 0.4, np.but(words=[*words, (base, "")])
                    elif form == "base" and not words and not degree and not any(vars(np).values()) and (t[end:end + 1] or [""])[0] in ("is", "was", "means"):  # fast is not slow
                        yield end, c + 2, np.but(words=[(base, "")])
                    if bare and form == "base":
                        stack.append((end, [*words, (base, "")], c + 0.3, True))
                if degree or form in ("er", "est", "ly", "past"):
                    continue
                if form in ("part", "ing") and self.is_verb(base) and (base, "base") not in self.forms(t[j]):
                    if not noun:
                        stack.append((end, [*words, (base, "past" if form == "part" else "")], c + 0.5, False))
                    continue
                if form in ("base", "s") and self.is_noun(base) or form == "ness":
                    verb = self.is_verb(base) and form != "ness"
                    c += 0.5 if verb and not sure and not words else 0.1 if verb else 0
                    c += 1 if w0 in ("saw", "left", "felt", "found", "rose", "lay", "bore") and not sure and not words else 0
                    c += 0.4 if (base in self.both or base in ADVERBS) and not sure and not words else 0
                    c += 3 if form == "s" and np.one and np.number is None else 0  # a dogs
                    c += 0.3 if words and noun and self.is_verb(base) else 0  # the sun set
                    c += 1 if words and base in ("soon", "today", "tomorrow", "yesterday", "tonight", "early", "late", "together", "away", "now", "then", "again", "here", "there") else 0
                    if np.whole and np.det == "the" and form == "base" and base not in MANY and base != "time" and not any(w == "whole" for w, _ in words):
                        words = [("whole", ""), *words]  # all my bread
                    many = form == "s" or base in MANY
                    if np.number == "some" and not many:  # some bread
                        np = np.but(number=None)
                    said = np.but(words=[*words, (base, "")], many=many or base in SAMES and None, number="many" if form == "s" and np.number is None and np.det != "every" else np.number)
                    yield end, c + (0.1 if not (sure or many) and False else 0), said
                    if np.det == "the" and not many and t[end:end + 1] and t[end][0].isupper() and not t[end].endswith("'s") and t[end].lower() not in DAYS and self.folk(said):  # my brother Tom
                        yield end + 1, c + 0.2, said.but(called=t[end])
                    if form == "base" or end - j > 1:
                        stack.append((end, [*words, (base, "")], c + 0.05, True))
            w = t[j] if j < len(t) else ","
            if w not in ("out", "up", "off") and not self.closed(w) and not self.forms(w) and not degree and re.fullmatch(r"[a-z'-]+", w) and not w.endswith("'s"):
                self.strange.add(w)
                yield j + 1, cost + 4, np.but(words=words, unknown=w, many=w.endswith("s"))
                stack.append((j + 1, words, cost + 4.5, noun))

    # ---- What happens ----

    @rule
    def vps(self, i, form, gap):
        """One or more verbs with the same subject: "came, saw and won"."""
        t = self.t
        states = [(end, cost, [vp]) for end, cost, vp in self.vp(i, form, gap)]
        yield from ((end, cost, some[0]) for end, cost, some in states)
        for _ in range(5):
            more = []
            for end, cost, some in states:
                if end >= len(t):
                    continue
                j, last = end, None
                if t[j] == ",":
                    j, last = j + 1, ","
                if j < len(t) and t[j] in ("and", "or", "but", "nor", "then"):
                    j, last = j + 1, t[j]
                if j < len(t) and last and t[j] == "then":
                    j += 1
                if last is None:
                    continue
                for end2, cost2, vp in self.vp(j, form, gap):
                    items = [*some, vp]
                    more.append((end2, cost + cost2 + 0.25, items))
                    yield end2, cost + cost2 + (0.2 if last != "," else 0.6), Group(items=items, conj="or" if last == "or" else "and")
            states = sorted(more, key=lambda s: s[1])[:6]
            if not states:
                break
        for end, cost, vp in self.vp(i, form, gap):  # coffee in the morning and tea in the afternoon
            j = end + (t[end:end + 1] == [","])
            if isinstance(vp, Clause) and vp.obj and not vp.inner and (vp.pps or vp.times or vp.to) and t[j:j + 1] in (["and"], ["but"]) and not gap:
                for end2, c2, what in self.np(j + 1):
                    for end3, c3, more in self.rounds(end2, Clause(verb=vp.verb, obj=what), False):
                        if more.pps and vp.pps and more.pps[0][0] == vp.pps[0][0] or more.times and vp.times and not more.also:
                            yield end3, cost + c2 + c3 - 0.1, Group(items=[vp, more.but(tense=vp.tense, neg=vp.neg, modal=vp.modal)], conj="and")

    def little(self, i):
        """The small words before a verb: not, often, never, slowly."""
        t, told = self.t, {}
        yield i, 0, told
        while i < len(t):
            w = t[i]
            if w == "not":
                told = {**told, "neg": True}
            elif w == "all" and i + 1 < len(t):  # we will all die
                pass
            elif w == "only":
                told = {**told, "only": True}
            elif OFTEN.get(w, "").startswith("+") and w != "too":
                told = {**told, "advs": [*told.get("advs", []), (OFTEN[w][1:], "")]}
            elif w in OFTEN and (w not in ("much", "too", "both") or i + 1 < len(t) and w == "both"):
                way = OFTEN[w]
                told = {**told, **({"neg": True, "never": True} if way == "never" else {"modal": "can"} if way == "can" else {"degree": way} if way else {})}
            elif w in ("hardly", "barely", "really", "almost", "howmuchly"):
                told = {**told, "degree": DEGREES.get(w, "deficit")}
            elif any(form == "ly" for _, form in self.forms(w)):
                told = {**told, "advs": [*told.get("advs", []), (next(b for b, f in self.forms(w) if f == "ly"), "")]}
            elif w == "no-longer":
                told = {**told, "ended": True}
            elif w in ("on-purpose", "by-accident"):
                told = {**told, "meant": w == "on-purpose"}
            elif w in ("now", "once", "soon", "again"):
                told = {**told, "advs": [*told.get("advs", []), (w, "")]}
            else:
                return
            i += 1
            yield i, 0.02, told

    @staticmethod
    def add(vp, told):
        if isinstance(vp, Group):
            return vp.but(**told) if not told.get("advs") else Group(items=[English.add(v, told) for v in vp.items], conj="and" if told.get("neg") else vp.conj)
        told = dict(told)
        if told.pop("only", None) and vp.obj and vp.obj.words and vp.obj.number in (None, "many"):  # he only drinks water
            told["obj"] = vp.obj.but(words=[("single", ""), *vp.obj.words])
        if told.get("neg") and vp.neg:
            told["neg"] = False
        if "advs" in told:
            told["advs"] = [*told["advs"], *(vp.advs or [])]
        if told.get("modal") and vp.modal and told["modal"] != vp.modal:
            told["modal2"], told["modal"] = vp.modal, told["modal"]
        return vp.but(**told)

    @rule
    def vp(self, i, form, gap):
        """A verb with everything that belongs to it. The form is fin, base, ing or part."""
        t = self.t
        if form != "fin" and t[i:i + 1] == ["not"]:
            return  # it belongs to the verb before, and so to all that come after
        for j, c0, told in self.little(i):
            if j >= len(t):
                continue
            w = t[j]
            if w == "neither" and form in ("fin", "base"):  # neither ate nor slept
                for end, c, some in self.vps(j + 1, form, gap):
                    if isinstance(some, Group):
                        yield end, c0 + c, self.add(some, {**told, "neg": True})
            if form == "fin" and w in MODALS and (j + 1 == len(t) or t[j + 1:] == ["not"] or t[j + 1] in (",", "and", "but", "too", "also")):  # but I can
                no = t[j + 1:j + 2] == ["not"]
                yield j + 1 + no, c0 + 0.4, Clause(verb="do-so", neg=no or None, modal=MODALS[w])
            if form == "fin" and (w in MODALS or w == "USED"):
                k = j + 1 + (t[j + 1:j + 2] == ["to"])
                add = {"tense": "before"} if w == "USED" else {"modal": MODALS[w]}
                yield from self.helped(k, "base", gap, c0, {**told, **add})
            if form == "fin" and w in DO and (j + 1 == len(t) or t[j + 1:] == ["not"] or t[j + 1] in (",", "and", "but", "too", "also") or t[j + 1:j + 2] == ["not"] and (t[j + 2] in (",", "and", "but") or t[j + 2] in SUBS)):  # but my father did not
                no = t[j + 1:j + 2] == ["not"]
                yield j + 1 + no, c0 + 0.1, Clause(verb="do-so", neg=no or None, tense=DO[w], agree=ONE.get(w), fin=w)
            if form == "fin" and w in DO:
                yield from self.helped(j + 1, "base", gap, c0 + 0.1 * (t[j + 1:j + 2] != ["not"]), {**told, "tense": DO[w], "agree": ONE.get(w), "fin": w})
            if form == "fin" and w in HAVE or form == "base" and w == "have" or form == "ing" and w == "having":
                tense = "before" if w == "had" else "past"
                yield from self.helped(j + 1, "part", gap, c0, {**told, "tense": tense, "agree": ONE.get(w), "fin": w})
                if t[j + 1:j + 2] == ["to"]:
                    yield from self.helped(j + 2, "base", gap, c0, {**told, "modal": "must", "agree": ONE.get(w), "fin": w, **({"free": True} if form == "base" else {})})
                for end, c, claim in self.rest(j + 1, "have", gap):
                    yield end, c0 + c, self.add(claim, {**told, "tense": HAVE.get(w, ""), "agree": ONE.get(w), "fin": w})
            if form == "part" and w == "had":  # he has had a car
                for end, c, claim in self.rest(j + 1, "have", gap):
                    yield end, c0 + c, self.add(claim, told)
            if form == "fin" and w in BE or (form, w) in (("base", "be"), ("ing", "being"), ("part", "been")):
                tell = {**told, "tense": BE.get(w, ""), "agree": ONE.get(w), "fin": w}
                if w in ("being", "been", "be"):
                    tell.pop("tense"), tell.pop("agree"), tell.pop("fin")
                if t[j + 1:j + 2] == ["not"] and not gap:  # not fish, but mammals
                    for end, c, first in self.pred(j + 2, False):
                        k = end + (t[end:end + 1] == [","])
                        if t[k:k + 1] == ["but"] and first.comp and not first.lost:
                            for end2, c2, second in self.pred(k + 1, False):
                                if second.comp:
                                    yield end2, c0 + c + c2, Group(items=[self.add(first, {**tell, "neg": True}), self.add(second, tell)], conj="and")
                yield from self.helped(j + 1, "ing", gap, c0, {**tell, "doing": True})
                yield from self.helped(j + 1, "part", gap, c0 + 0.05, {**tell, "passive": True})
                yield from self.helped(j + 1, "pred", gap, c0, tell)
                for k, c1, more in self.little(j + 1):
                    if t[k:k + 2] in (["going", "to"], ["about", "to"]):
                        yield from self.helped(k + 2, "base", gap, c0 + c1, {**tell, **more, "modal": "will"})
                    elif t[k:k + 1] == ["to"]:
                        yield from self.helped(k + 1, "base", gap, c0 + c1 + 0.3, {**tell, **more, "modal": "must"})
            if not self.closed(w) and not self.forms(w) and re.fullmatch(r"[a-z'-]+", w) and w.endswith({"fin": ("s", "ed"), "ing": "ing", "part": "ed", "base": ""}[form]):
                self.strange.add(w)
                yield from ((end, c0 + c + 5, self.add(claim.but(verb=None), {**told, "tense": "past" if w.endswith("ed") else ""})) for end, c, claim in self.rest(j + 1, "find", gap))
            for end, verb, got, c in self.readings(j):
                if not self.is_verb(verb) or got not in {"fin": ("base", "s", "past"), "base": ("base",), "ing": ("ing",), "part": ("part",)}[form]:
                    continue
                agree = {"base": "base", "s": "s"}.get(got) if form == "fin" else None
                c += 0 if verb in self.verbs or self.is_adjective(verb) else 0.2 if got in ("past", "part", "ing") else 0.4
                for end2, c2, claim in self.rest(end, verb, gap):
                    yield end2, c0 + c + c2, self.add(claim, {**told, "tense": "past" if got == "past" else "", "agree": agree, "fin": t[end - 1] if agree and end == j + 1 else None, "base": verb})

    def helped(self, i, form, gap, cost, told):
        """The real verb after a helping one, with small words in between: "has never been"."""
        for j, c, more in self.little(i):
            if form != "pred":
                some = self.vps(j, form, gap)
            else:
                some = self.pred(j, gap)
            for end, c2, claim in some:
                tell = {**told, **more, "advs": [*told.get("advs", []), *more.get("advs", [])]}
                if told.get("tense") == "" and isinstance(claim, Clause) and claim.tense:
                    tell.pop("tense")
                if tell.get("tense") is None:
                    tell.pop("tense", None)
                if not tell["advs"]:
                    tell.pop("advs")
                yield end, cost + c + c2, self.add(claim, tell)

    # ---- After is ----

    @rule
    def pred(self, i, gap):
        """After "is": old, a dog, near the sea, older than him, as old as he is."""
        t = self.t
        if gap:
            yield from self.rounds(i, Clause(verb="be", comp=[GAP]), False)
            yield from self.rounds(i, Clause(verb="be", comp=[]), True)
        states = [(i, 0, [], "and")]
        for step in range(5):
            more = []
            for j, cost, some, conj in states:
                last = ""
                if some:
                    k = j
                    if t[k:k + 1] == [","]:
                        k, last = k + 1, ","
                    if t[k:k + 1] and t[k] in ("and", "or", "but", "nor"):
                        k, last = k + 1, t[k]
                    if not last and some[-1][:2] == ("is", "born") and t[j:j + 1] and t[j] not in PREPS:  # born free
                        last = "+"
                    if not last:
                        continue
                    j = k
                    if t[j:j + 1] == ["not"]:
                        continue
                j += t[j:j + 1] in (["either"], ["neither"], ["both"], ["also"])
                for end, c, item in self.what(j):
                    more.append((end, cost + c + (0.1 if some else 0) + (0.3 if last == "," else 0), [*some, item], "or" if last in ("or", "nor") else conj))
            states = sorted(more, key=lambda s: s[1])[:12]
            for j, cost, some, conj in states:
                if len(some) > 1 and some[-1][0] in ("more", "less"):  # smaller and colder than the earth
                    some = [("more", item[1], "", "", some[-1][4]) if item[0] == "is" and item[3] == "er" else item for item in some]
                claim = Clause(verb="be", comp=some, conj=conj, neg=t[i] == "neither" or None)
                if gap:
                    continue
                if t[j:j + 1] in (["and"], ["but"]):  # hungry and shaking with cold
                    yield from ((end, cost + c + 0.2, Group(items=[claim, vp], conj="and")) for end, c, vp in self.vps(j + 1, "ing", False) if isinstance(vp, Clause))
                if len(some) == 1 and isinstance(some[0], tuple):  # glad to see him, afraid that he left, so cold that it froze
                    yield from self.more_about(j, cost, claim, some[0])
                for end, c, full in self.rounds(j, claim, False):
                    yield end, cost + c, full
        if not gap:
            for end, c, full in self.rounds(i, Clause(verb="be", comp=[]), False):
                yield end, c + (2 if end == i else 1.5), full
            for end, c, claim in self.inner(i):
                yield end, c + 0.4, Clause(verb="be", comp=[], inner=claim)

    def more_about(self, j, cost, claim, item):
        t, word = self.t, item[1]
        if t[j:j + 1] == ["to"]:
            for end, c, deed in self.vps(j + 1, "base", False):
                yield end, cost + c, claim.but(inner=("too" if item[3] == "too" else "to", deed))
            yield from ((end, cost + c + 0.2, claim.but(inner=("to", deed), hole=True)) for end, c, deed in self.vps(j + 1, "base", True))
        if t[j:j + 1] == ["for"]:
            for end, c, who in self.one(j + 1):
                if t[end:end + 1] == ["to"]:
                    yield from ((end2, cost + c + c2, claim.but(inner=("too" if item[3] == "too" else "to", deed.but(subj=who)))) for end2, c2, deed in self.vps(end + 1, "base", False))
        that = t[j:j + 1] == ["that"]
        for end, c, deed in self.claim(j + that) if word else ():
            yield end, cost + c + (0 if that else 0.7), claim.but(inner=("so" if item[3] == "so" else "that", deed))

    @rule
    def what(self, i):
        """One thing that something can be: (kind, word, degree, how) for an adjective, or someone, or a place."""
        t = self.t
        if i >= len(t):
            return
        w, how, j = t[i], "", i
        if w in DEGREES or w == "pretty" and any(form in ("base", "part") and self.is_adjective(base) for _, base, form, _ in self.readings(i + 1)):
            how, j = w if w != "pretty" else "quite", i + 1
        if w in ("much", "far", "a-lot") and i + 1 < len(t):  # much heavier than that
            for end, c, item in self.what(i + 1):
                if isinstance(item, tuple) and item[0] in ("more", "less"):
                    yield end, c - 0.1, (item[0], item[1], "excess", *item[3:])
        for end, base, form, c in self.readings(j):
            if form == "part" and (t[j], "base") in self.forms(t[j]):
                continue
            if form == "part" and self.is_adjective(base) and base not in ("tire",) and f"{base}-it" not in self.known and base not in self.verbs:
                continue
            adjective = form != "part" and self.is_adjective(base) or base in ("awake", "asleep", "alone", "here", "there", "home", "away", "like") or form == "part" and self.is_verb(base)
            if not adjective and not (how and self.is_noun(base) and form == "base"):
                continue
            c += 0.35 if form == "part" else 0 if adjective else 1.5
            if base in self.both and not how:
                c += 0.02
            if form in ("base", "er", "est", "part"):
                degree = DEGREES.get(how, "most" if form == "est" else "excess" if form == "er" else "")
                yield end, c, ("is", base, degree, how or form, form == "part")
                if (form == "er" or how in ("more", "less")) and t[end:end + 1] == ["than"]:
                    for end2, c2, who in self.than(end + 1):
                        yield end2, c + c2 - 0.1, ("less" if how == "less" else "more", base, "", "", who)
        if w == "as":
            for end, base, form, c in self.readings(i + 1):
                if form == "base" and t[end:end + 1] == ["as"]:
                    for end2, c2, who in self.than(end + 1):
                        yield end2, c + c2, ("as", base, "", "", who)
        if w == "like" or w in PREPS and w not in ("to", "as"):
            yield from ((end, c + 0.05, ("at", w, "", "", place)) for end, c, place in self.np(i + 1))
        if w in ("here", "there", "home", "away", "alone", "together", "outside", "inside", "back", "up", "down", "everywhere"):
            yield i + 1, 0.02, ("is", w, "", "", False)
        if w in BOUNDS and t[i + 1:i + 2] and (t[i + 1] in NUMBERS or t[i + 1].isdigit()):
            _, end = self.count(i + 1)
            if t[end:end + 2] == ["years", "old"]:
                yield end + 2, 0, ("aged", Np(number=_, bound=BOUNDS[w]), "", "", None)
        if w in NUMBERS or w.isdigit():
            n, end = self.count(i)
            if t[end:end + 1] != ["of"]:  # she is one of my friends
                yield end, 0.5, ("count", n, "", "", None)
            if t[end:end + 1] in (["year"], ["years"]) and t[end + 1:end + 3] in (["older", "than"], ["younger", "than"]):  # two years older than me
                yield from ((end2, c, ("years-more" if t[end + 1] == "older" else "years-less", n, "", "", who)) for end2, c, who in self.than(end + 3))
            for unit in ("year", "years"):
                if t[end:end + 2] == [unit, "old"]:
                    yield end + 2, 0, ("aged", n, "", "", None)
            for unit in ("month", "week", "day", "hour"):
                if t[end:end + 2] in ([unit, "old"], [f"{unit}s", "old"]):
                    yield end + 2, 0, ("aged", n, unit, "", None)
        for end, c, who in self.one(i):
            if who.pron in ("each-other",):
                continue
            if t[end:end + 1] == ["than"] and who.words and len(who.words) > 1 and who.words[-2][1] == "excess" and not who.rels:  # a better swimmer than me
                base = who.words[-2][0]
                yield from ((end2, c + c2 - 0.1, ("more", base, "", "", other, who.but(words=[one for one in who.words if one[0] != base]))) for end2, c2, other in self.than(end + 1))
            yield end, c + (1 if who.pron in ("i", "he", "she", "we", "they") else 0.6 if who.pron == "you" else 0) + (0.01 if who.det or who.owner or who.name or who.pron else 0.05), ("who", "", "", "", who)

    def than(self, i):
        """Than him, than he is, than before."""
        for end, c, who in self.one(i):
            yield end, c, who
            if end < len(self.t) and (self.t[end] in BE or self.t[end] in DO or self.t[end] in HAVE):
                yield end + 1, c, who
            for k in (end, end + 1):  # than you think, than I had expected
                if k < len(self.t) and (k == end or self.t[end] in HAVE) and any(base in ("think", "expect", "believe", "imagine", "hope", "look") for base, _ in self.forms(self.t[k])):
                    yield k + 1, c - 0.3, who.but(thinks=True)

    # ---- After the other verbs ----

    @rule
    def rest(self, i, verb, gap):
        """What a verb takes, and what is around it."""
        for end, cost, claim, open_gap in self.takes(i, verb, gap):
            for end2, c2, full in self.rounds(end, claim, open_gap):
                yield end2, cost + c2, full

    def takes(self, i, verb, gap):
        t, bare = self.t, Clause(verb=verb)
        yield i, 0.15 if verb in ("give", "take", "make", "have", "put", "find", "see", "say") else 0.02, bare, gap
        if i >= len(t):
            if gap:
                yield i, 0, bare.but(obj=GAP), False
            return
        w = t[i]
        if verb in TOWARDS and w in TOWARDS[verb].split():  # looked at him
            yield from ((end, c - 0.05 + 0.5 * (self.is_time(who) and verb == "wait" and who.det != "the"), bare.but(obj=who), gap) for end, c, who in self.np(i + 1))
        if (verb, w) in (("put", "on"), ("take", "off")):
            yield from ((end, c - 0.1, claim.but(verb=f"{verb}-{w}"), g) for end, c, claim, g in self.takes(i + 1, verb, gap) if claim.obj and claim.obj.words and self.worn(claim.obj.words[-1][0]))
        if verb == "put" and w == "on":  # put on her coat
            yield from ((end, c + 0.05, claim, g) for end, c, claim, g in self.takes(i + 1, verb, gap) if claim.obj)
        if verb in PHRASAL and w in ("up", "out", "off", "down", "away", "together"):
            yield from ((end, c + 0.1, claim, g) for end, c, claim, g in self.takes(i + 1, verb, gap) if claim.obj)
        if gap and verb in CALL:  # the darkness he called night
            yield from ((end, c + 0.05, bare.but(obj=GAP, comp=[item]), False) for end, c, item in self.what(i) if item[0] in ("is", "who"))
        if gap:
            yield i, 2 if verb in ("go", "come", "arrive", "sleep", "live") else 0, bare.but(obj=GAP), False
            if verb in GIVE:
                yield from ((end, c + 0.1, bare.but(to=who, obj=GAP), False) for end, c, who in self.one(i))
            if w == "to" and verb in GIVE:
                yield from ((end, c, bare.but(to=who, obj=GAP), False) for end, c, who in self.np(i + 1))
        if w != "that" or not (verb in THAT):
            pass
        for end, c, who in self.np(i) if verb not in ("become", "turn-into") else ():
            if who.pron == "who" and not gap:
                c += 0.5
            c += 0 if self.folk(who) or who.pron or who.name else 0.02
            c += 0.4 if w == "her" and who.owner and verb in ("tell", "teach", "show", "give", "offer", "send", "bring", "ask") and end == len(t) else 0  # he told her funny stories
            c += 0.6 if w == "her" and who.owner and verb in ("make", "let", "see", "hear", "watch") and len(who.words or []) == 1 and self.is_verb(t[end - 1]) and t[end - 1] not in ("face", "hand", "book", "name", "picture", "dress", "work", "back", "bed", "room") else 0  # it made her cry
            if end < len(t) and (verb, t[end]) in PHRASES and not (t[end] in ("on", "in", "over") and end + 1 < len(t) and t[end + 1] not in (",", "and", "but") and t[end + 1] not in SUBS):  # give it back
                yield end + 1, c - 0.2, bare.but(verb=PHRASES[verb, t[end]], obj=who), gap
            c += 0.15 if verb in ("call", "name", "name-it") and len(who.words or []) > 1 else 0  # called the light day
            c += 0.3 if self.is_time(who) and verb not in ("love", "hate", "like", "see", "remember", "forget", "spend", "waste", "need", "want", "have", "call") else 0
            yield end, c + (1 if verb in ("sleep", "come", "arrive", "die", "exist", "live") and (not who.words or who.words[-1][0] != "life") else 0), bare.but(obj=who), gap
            if verb in GIVE | {"take"} and end < len(t) and (who.pron or who.name or who.items or self.folk(who)):
                yield from ((end2, c + c2 + (0.05 if not (who.pron and what.many) else -0.1), bare.but(to=who, obj=what), gap) for end2, c2, what in self.np(end) if not what.pron or what.pron in ("something", "nothing", "everything", "this") or t[end:end2] == ["one"])
                if gap:
                    yield end, c, bare.but(to=who, obj=GAP), False
            if verb in BUY and end < len(t) and (who.pron or who.name or who.items or self.folk(who)):  # he bought her a ring
                yield from ((end2, c + c2 + 0.05, bare.but(obj=what, pps=[("for", who)]), gap) for end2, c2, what in self.np(end) if (not what.pron or what.pron in ("something", "nothing", "everything")) and t[end:end2] not in (["asleep"], ["awake"], ["alone"], ["alive"], ["dead"], ["empty"]))
            if verb in CALL and end < len(t):
                for end2, c2, item in self.what(end):
                    if item[0] in ("is", "who"):
                        yield end2, c + c2 + (0.1 if item[0] == "is" else 0.05 if verb in ("call", "name", "name-it") else 0.4 if verb in ("make", "call", "name-it", "think", "consider", "choose") else 3), bare.but(obj=who, comp=[item]), gap
            if verb in MAKE and end < len(t):
                to = t[end] == "to"
                no = t[end:end + 2] == ["not", "to"]
                if to and verb not in ("see", "hear", "watch", "make", "let") or no or not to and verb in ("make", "let", "see", "hear", "watch", "help", "feel"):
                    for end2, c2, deed in self.vps(end + (2 if no else to), "base", False):
                        yield end2, c + c2 + (0.3 if isinstance(deed, Group) else 0.05), bare.but(obj=who, inner=("does", deed.but(subj=who, **({"neg": True} if no else {})))), gap
                if verb in ("see", "hear", "watch", "feel", "find", "notice"):
                    yield from ((end2, c + c2 + 0.1, bare.but(obj=who, inner=("does", deed.but(subj=who))), gap) for end2, c2, deed in self.vps(end, "ing", False))
            if verb in ("tell", "promise", "show", "warn", "teach", "ask", "remind", "convince", "persuade", "inform", "answer") and end < len(t):
                yield from ((end2, c + c2, bare.but(obj=who, inner=inner), gap) for end2, c2, inner in self.inner(end))
                if t[end] != "that" and verb in ("tell", "promise", "show", "warn"):
                    yield from ((end2, c + c2 + 0.3, bare.but(obj=who, inner=("that", claim)), gap) for end2, c2, claim in self.claim(end))
        if verb in THAT | ASKS and w == "to":  # said to the queen that he loved her
            for end, c, who in self.np(i + 1):
                yield from ((end2, c + c2, bare.but(obj=who, inner=inner), gap) for end2, c2, inner in self.inner(end + (t[end:end + 1] == [","])))
        if verb in THAT | ASKS:
            for end, c, inner in self.inner(i):
                if inner[0] == "that" and verb in THAT or inner[0] != "that" and verb in ASKS:
                    yield end, c, bare.but(inner=inner), gap
            if w != "that" and verb in THAT:
                yield from ((end, c + 0.15, bare.but(inner=("that", claim)), gap) for end, c, claim in self.claim(i))
            if gap:
                for end, c, who in self.np(i + (w == "that")):
                    yield from ((end2, c + c2 + 0.1, bare.but(inner=("that", deed.but(subj=who))), False) for end2, c2, deed in self.vps(end, "fin", True))
        if w == "to" and verb in TOVERBS and verb not in ("stop", "stop-it"):  # he stopped to buy flowers: that's what for
            for g in {gap, False}:
                yield from ((end, c, bare.but(inner=("to", deed)), gap and not g) for end, c, deed in self.vps(i + 1, "base", g))
        if t[i:i + 2] == ["not", "to"] and verb in TOVERBS:
            yield from ((end, c, bare.but(inner=("to", deed.but(neg=True))), gap) for end, c, deed in self.vps(i + 2, "base", False))
        if verb in INGS:
            yield from ((end, c + 0.05, bare.but(inner=("to", deed)), gap) for end, c, deed in self.vps(i, "ing", False))
        if verb in LINKS or w in ("free", "happy", "sad", "alone"):
            item_states = [(end, c, [item]) for end, c, item in self.what(i) if not (verb == "go" and item[1] not in ("bad", "mad", "crazy", "blind", "deaf", "wrong", "missing", "quiet", "dark", "cold", "red", "white", "pale")) and (item[0] in ("is", "more", "less", "as") and item[1] not in ADVERBS - {"enough", "high", "low", "far", "long", "late", "hard", "alone"} or verb in ("become", "turn-into") and item[0] == "who")]
            for end, c, some in item_states:
                yield end, c, bare.but(comp=some), gap
                if t[end:end + 1] in (["and"], ["or"], [","]):
                    k = end + 1 + (t[end] == "," and t[end + 1:end + 2] in (["and"], ["or"]))
                    yield from ((end2, c + c2 + 0.1, bare.but(comp=[*some, item], conj="or" if t[k - 1] == "or" else "and"), gap) for end2, c2, item in self.what(k) if item[0] == "is")

    def folk(self, np):
        """Whether it's someone, rather than something."""
        if np.items:
            return all(self.folk(one) for one in np.items)
        return bool(np.pron in ("i", "you", "he", "she", "we", "they", "someone", "everyone", "nobody", "who") or np.name or np.words and self.is_folk(np.words[-1][0]))

    def is_folk(self, word, deep=0):
        word = self.known.get(SAME.get(word, word), word)
        if word in PEOPLE or word in NO_PEOPLE:
            return word in PEOPLE
        return self.words.is_a(word, "folk")

    def is_time_word(self, w):
        return self.words.topic.get(self.known.get(w)) == "Time and number"

    def edible(self, word, deep=0):
        """Whether it's something to eat or drink."""
        return self.words.is_a(word, "food")

    def worn(self, word):
        """Whether it's something to wear."""
        return self.words.is_a(word, "worn") or word in ("clothes", "glasses", "ring", "mask", "shoe", "boot")

    def is_time(self, np):
        word = self.known.get(np.words[-1][0], "") if np.words else ""
        if np.words and np.words[-1][0] in ("third-one", "second-one", "last-one") and np.det == "the" and len(np.words) == 1:  # you get the third one for free
            return False
        if np.words and np.of and np.owner and np.words[-1][0] in ("middle", "end", "beginning", "centre", "start"):  # the middle of the night, or of the room
            return False
        if word.endswith("-month"):
            return True
        return self.words.topic.get(word) == "Time and number" and word not in ("weight-unit", "heat-unit", "past", "future", "change", "number", "half", "part") or word in ("day", "yesterday", "season", "spring", "summer", "winter", "autumn", "time", "night") or word in DAYS

    @rule
    def inner(self, i):
        """A claim inside another: that he left, whether he left, why he left, who left."""
        t = self.t
        w = t[i] if i < len(t) else ""
        if w == "that":
            yield from ((end, c, ("that", claim)) for end, c, claim in self.claims(i + 1))
        if w in ("whether", "if"):
            yield from ((end, c + 0.05, ("whether", claim)) for end, c, claim in self.claim(i + 1))
        if w in ("why", "where", "when", "how"):
            yield from ((end, c + 0.05, (w, claim)) for end, c, claim in self.claim(i + 1))
            if t[i + 1:i + 2] == ["to"]:
                yield from ((end, c, (w, deed)) for end, c, deed in self.vps(i + 2, "base", False))
        if w == "how":
            for end, item, c in self.how(i):
                yield from ((end2, c + c2, ("who", vp.but(subj=who, comp=[item]))) for end1, c1, who in self.np(end) for end2, c2, vp in self.vps(end1, "fin", True))
        if w in ("who", "what", "which", "whose", "how-many", "whom"):
            for end, c, who in self.plain(i):
                yield from ((end2, c + c2, ("who", vp.but(subj=who))) for end2, c2, vp in self.vps(end, "fin", False))
                for end1, c1, subject in self.np(end):
                    yield from ((end2, c + c1 + c2, ("who", vp.but(subj=subject, fill=who))) for end2, c2, vp in self.vps(end1, "fin", True))
                if t[end:end + 1] == ["to"]:
                    yield from ((end2, c + c2, ("who", vp.but(fill=who, modal="can"))) for end2, c2, vp in self.vps(end + 1, "base", True))

    @rule
    def rounds(self, i, claim, gap):
        """Everything around a claim: where, when, how, what for."""
        yield from self.round(i, claim, gap, 0, 0)

    def round(self, i, claim, gap, cost, deep):
        t = self.t
        if not gap:
            yield i, cost, claim
        if i > len(t) or deep > 6:
            return
        if i == len(t):
            return
        w, found = t[i], []
        j = i + (w == "and" and t[i + 1:i + 2] != [] and i + 1 < len(t) and t[i + 1] in PREPS and bool(claim.pps))
        if j == i and w == "," and claim.verb and deep < 5:
            j = i + 1
        extra = 0.3 if j > i else 0
        if j < len(t):
            v = t[j]
            if v in PREPS and (v != "as" or t[j + 1:j + 2] != ["as"]):
                found += [(end, c + extra + (0.5 if v == "of" else 2 if v in ("outside", "inside", "up", "down", "off") and self.is_time(np) else 0), claim.but(pps=[*(claim.pps or []), (v, np)]), gap) for end, c, np in self.np(j + 1)]
                if gap:
                    found.append((j + 1, 0.05, claim.but(pps=[*(claim.pps or []), (v, GAP)]), False))
                if v in ("by", "for", "without", "after", "before", "from", "of", "about", "instead", "at", "in", "to", "with", "on"):
                    found += [(end, c + extra + (0.1 if v != "without" else -0.6), claim.but(deeds=[*(claim.deeds or []), (v, deed)]), gap) for end, c, deed in self.vps(j + 1, "ing", False) if v not in ("at", "in", "to", "with", "on") or claim.comp and claim.verb == "be"]
                if v in ("up", "down", "outside", "inside", "over", "off", "through", "near", "past"):
                    found.append((j + 1, 0.4 + extra, claim.but(advs=[*(claim.advs or []), (v, "")] if self.word(v) else claim.advs), gap))
            if v == "out" and t[j + 1:j + 2] != ["of"]:  # go out tonight
                found.append((j + 1, 0.2 + extra, claim.but(advs=[*(claim.advs or []), ("outside", "")]), gap))
            if v in ("to", "not") and (v == "to" or t[j + 1:j + 2] == ["to"]) and not claim.aim:
                k = j + 1 + (v == "not")
                found += [(end, c + extra + 0.25, claim.but(aim=deed.but(neg=True) if v == "not" else deed), gap) for end, c, deed in self.vps(k, "base", False)]
            if v in ("from", "to") and j + 1 == len(t) and not gap:  # where I came from
                found.append((j + 1, 1, claim.but(end=v), gap))
            if v == "so":  # he ran so fast that nobody could catch him
                for end, base, form, c in [*self.readings(j + 1), *([(j + 2, "much", "ly", 0)] if t[j + 1:j + 2] == ["much"] else [])]:
                    if form in ("base", "ly") and t[end:end + 1] == ["that"]:
                        more = claim.but(degree="excess") if base == "much" else claim.but(advs=[*(claim.advs or []), (base, "excess")])
                        found += [(end2, c + c2, more.but(so=deed), gap) for end2, c2, deed in self.claim(end + 1)]
            if v in ("more", "less") and t[j + 1:j + 2] == ["than"]:  # he listens more than he speaks
                found += [(end, c + 0.1, claim.but(rather=(v, deed)), gap) for end, c, deed in self.claim(j + 2)]
            if v in ("more", "less", "little", "much") and (claim.obj is not None and v in ("more", "less") or claim.obj is None and claim.verb in ("know", "understand", "learn", "forget", "remember", "say", "see", "hear")) and (j + 1 == len(t) or t[j + 1] in (",", "and", "but")):  # he loves her more
                found.append((j + 1, 0.05, claim.but(degree="excess" if v in ("more", "much") else "deficit"), gap))
            if v == "more" and claim.obj is not None and t[j + 1:j + 2] == ["than"]:
                found += [(end, c, claim.but(than=who), gap) for end, c, who in self.than(j + 2)]
            if v == "than":
                found += [(end, c, claim.but(than=who), gap) for end, c, who in self.than(j + 1)]
            if v in ("about", "over") and claim.verb in ASKS | {"argue", "talk", "think", "speak", "fight"} and not claim.inner:
                found += [(end, c + extra, claim.but(inner=inner), gap) for end, c, inner in self.inner(j + 1) if inner[0] != "that"]
            if v in OFTEN and v not in ("too", "both"):
                way = OFTEN[v]
                found.append((j + 1, 0.05 + extra, claim.but(advs=[*(claim.advs or []), (way[1:], "")]) if way[:1] == "+" else claim.but(neg=True) if way == "never" else claim.but(modal="can") if way == "can" else claim.but(degree=way) if way else claim, gap))
            if v in ("while", "when") and not claim.also:  # he fell asleep while reading
                found += [(end, c + extra, claim.but(also=deed), gap) for end, c, deed in self.vps(j + 1, "ing", False)]
            if v in ("on-purpose", "by-accident"):
                found.append((j + 1, 0, claim.but(meant=v == "on-purpose"), gap))
            if v == "too" and (j + 1 == len(t) or t[j + 1] in (",", "and", "but")) or v == "also":
                found.append((j + 1, 0, claim.but(advs=[*(claim.advs or []), ("also", "")]), gap))
            degree = DEGREES.get(v, "")
            k = j + bool(degree) if v != "most" else j
            if t[k:k + 1] == ["much"]:
                found.append((k + 1, 0, claim.but(degree=degree or "excess"), gap))
            if v == "as":
                for end, base, form, c in self.readings(j + 1):
                    if form in ("base", "ly") and t[end:end + 1] == ["as"]:
                        found += [(end2, c + c2, claim.but(advs=[*(claim.advs or []), (base, "as", who)]), gap) for end2, c2, who in self.than(end + 1)]
            if k < len(t) and t[k] in ADVERBS and self.word(t[k]) and t[k] not in COMPARE:
                found.append((k + 1, 0.05 + extra, claim.but(advs=[*(claim.advs or []), (t[k], degree)], overly=v == "too" or claim.overly), gap))
            if k < len(t) and t[k] == "long-ago":
                found.append((k + 1, extra, claim.but(times=[*(claim.times or []), Np(ago=True)]), gap))
            for end, base, form, c in self.readings(k):
                if form == "ly" or form in ("er", "est") and claim.verb != "be" or base in ("fast", "hard", "loud", "slow", "quick", "high", "low", "deep", "alone", "far", "late", "early") and form == "base" and claim.verb != "be":
                    if t[end:end + 1] == ["than"] and (form == "er" or v in ("more", "less")):
                        found += [(end2, c + c2, claim.but(advs=[*(claim.advs or []), (base, "less" if v == "less" else "more", who)]), gap) for end2, c2, who in self.than(end + 1)]
                    found.append((end, c + extra + (1 if i > 0 and claim.verb == "make" and claim.obj is not None and form in ("er", "est") else 0.05), claim.but(advs=[*(claim.advs or []), (base, "most" if form == "est" else "excess" if form == "er" else degree)], overly=v == "too" or claim.overly), gap))
                    if form == "ly" and t[end:end + 1] == ["and"]:  # slowly and clearly
                        found += [(end2, c + c2 + 0.05, claim.but(advs=[*(claim.advs or []), (base, degree), (base2, "")]), gap) for end2, base2, form2, c2 in self.readings(end + 1) if form2 == "ly"]
            for end, c, np in self.plain(j):
                if self.is_time(np):
                    if t[end:end + 1] == ["ago"]:
                        found.append((end + 1, c + extra, claim.but(times=[*(claim.times or []), np.but(ago=True)]), gap))
                    else:
                        found.append((end, c + extra + (0.4 if claim.verb == "call" else 0.1), claim.but(times=[*(claim.times or []), np]), gap))
            if deep < 3 and not claim.also:
                found += [(end, c + extra + (0.4 if j > i else 1.2), claim.but(also=deed), gap) for end, c, deed in self.vps(j, "ing", False)]
        for end, c, more, g in found:
            c += 0.1 if claim.inner and claim.verb != "be" and not more.lost else 0  # he said he left yesterday
            c += 0.2 if more.aim is not claim.aim and claim.obj and claim.verb in MAKE else 0
            yield from self.round(end, more, g, cost + c, deep + 1)
        if w not in (",", "and", "or", "but") and w not in SUBS:
            yield from self.round(i + 1, claim.but(lost=[*(claim.lost or []), w]), gap, cost + 9, deep + 3)

    # ---- Whole sentences ----

    @rule
    def claim(self, i):
        """Someone and what they do, with what comes before: "In the morning, she left"."""
        t = self.t
        if i >= len(t):
            return
        for j, front, c0 in self.fronts(i):
            if j >= len(t):
                continue
            for end, c, vp in self.bare(j):
                yield end, c0 + c, self.front(vp, front)

    @staticmethod
    def front(vp, front):
        if not front:
            return vp
        if isinstance(vp, Group):
            return Group(items=[English.front(vp.items[0], front), *vp.items[1:]], conj=vp.conj)
        told = {name: [*some, *(getattr(vp, name) or [])] if isinstance(some, list) else some for name, some in front.items()}
        if vp.modal and told.get("modal", vp.modal) != vp.modal:  # maybe you should go
            told["modal2"] = vp.modal
        return vp.but(**told)

    def bare(self, j):
        t = self.t
        if t[j] == "there" and t[j + 1:j + 2]:
            k, told, c0 = j + 1, {}, 0
            if t[k] in MODALS:
                told, k = {"modal": MODALS[t[k]]}, k + 1
            if t[k:k + 1] and t[k] in HAVE and t[k + 1:k + 2] == ["been"]:
                told, k = {**told, "tense": "past"}, k + 1
            if t[k:k + 1] and (t[k] in BE or t[k] in ("be", "been") or t[k] in ("lived", "came", "stood", "lay", "remained", "exists", "exist")):
                told = {"tense": BE.get(t[k], "past" if t[k] in ("lived", "came", "stood", "lay", "remained") else ""), "fin": t[k] if t[k] in BE else None, **told}
                verb = {"lived": "live", "stood": "stand", "lay": "lie", "came": "come"}.get(t[k], "exist")
                for m, c1, more in self.little(k + 1):
                    for end, c, who in self.np(m):
                        if t[end:end + 1] == ["left"] and who.words:  # there is no milk left
                            end, who = end + 1, who.but(words=[("rest", ""), *who.words])
                        for end2, c2, claim in self.rounds(end, Clause(verb=verb, subj=who, there=True), False):
                            yield end2, c0 + c1 + c + c2, self.add(claim, {**told, **more})
        if t[j:j + 1] == ["it"]:  # it is raining, it is good to sleep
            for end, c, vp in self.vps(j + 1, "fin", False):
                yield end, c, self.weather(vp)
        for end, c, who in self.np(j):
            if t[j] == "it":
                break
            extra = 0.35 if t[end:end + 1] == [","] else 0
            for end2, c2, vp in self.vps(end + bool(extra), "fin", False):
                falls = not isinstance(vp, Group) and vp.verb in ("rain", "snow", "hail") and len(who.words or []) > 1  # the man shovels snow: not things that snow
                yield end2, c + c2 + extra + self.disagree(who, vp) + falls, vp.but(subj=who)
        for end, c, what in self.one(j) if t[j] != "it" else ():  # the darkness he called night
            if end < len(t) and (what.words or what.pron in ("this", "something")):
                for end2, c2, who in self.one(end + (t[end] == ",")):
                    if who.pron or who.name or who.det == "the":
                        yield from ((end3, c + c2 + c3 + 0.55 + self.disagree(who, vp), vp.but(subj=who, fill=what)) for end3, c3, vp in self.vps(end2, "fin", True))
        for end, c, deed in self.vps(j, "ing", False):  # swimming is fun
            for end2, c2, vp in self.vps(end, "fin", False):
                yield end2, c + c2 + 0.3, vp.but(subj=Np(deed=deed))
        if t[j] == "to":
            for end, c, deed in self.vps(j + 1, "base", False):
                for end2, c2, vp in self.vps(end, "fin", False):
                    yield end2, c + c2 + 0.3, vp.but(subj=Np(deed=deed))
        if t[j] == "that":
            for end, c, deed in self.claim(j + 1):
                for end2, c2, vp in self.vps(end, "fin", False):
                    yield end2, c + c2 + 0.3, vp.but(subj=Np(deed=deed))

    def weather(self, vp):
        it = Np(pron="it")
        if isinstance(vp, Group):
            return Group(items=[self.weather(v) for v in vp.items], conj=vp.conj)
        if vp.verb == "take" and not vp.obj and vp.times and vp.aim:
            vp = vp.but(obj=vp.times[-1])
        if vp.verb == "take" and vp.obj and self.is_time(vp.obj) and vp.aim:  # it took him three days to cross it
            return vp.aim.but(subj=vp.to or Np(pron="someone"), times=[*(vp.aim.times or []), vp.obj], pps=[*(vp.aim.pps or []), *(vp.pps or [])], tense=vp.tense, neg=vp.neg, modal=vp.modal)
        if vp.verb == "be" and vp.inner and vp.comp and vp.comp[0][0] in ("is", "who") and not (vp.inner[0] == "to" and vp.comp[0][1] in AFRAID) and vp.inner[0] in ("to", "that") and not vp.hole:
            return vp.but(subj=Np(deed=vp.inner[1]), inner=None)
        return vp.but(subj=it)

    @staticmethod
    def disagree(who, vp):
        """He drink, they drinks: such readings are bad."""
        if who.items and who.conj == "or":
            who = who.items[-1]
        first = vp.items[0] if isinstance(vp, Group) else vp
        some = vp.items if isinstance(vp, Group) else [vp]
        many = bool(who.items) and who.conj == "and" or who.pron in ("i", "you", "we", "they", "those") or who.many or who.number not in (None, 1, "few")
        one = not many and (who.pron in ("he", "she", "it", "someone", "everyone", "nobody") or who.name or who.words)
        unsure = bool(who.items) or who.number is not None or who.pron in ("this", "who") or who.det in ("no", "the") and not who.many and who.words and who.words[-1][0] in SAMES or who.words and who.words[-1][0] in ("poor", "rich", "dead", "sick", "old", "young", "wise")
        return sum(2.5 for v in some if v.agree == "s" and many and not unsure and who.pron != "i" or v.agree == "base" and one and not unsure) if first else 0

    def fronts(self, i):
        """What comes before the subject: a place, a time, a small word."""
        t = self.t
        yield i, {}, 0
        w, found = t[i], []
        if w in PREPS:
            found += [(end, {"pps": [(w, np)]}, c + 0.1 + (2 if w in ("outside", "inside", "up", "down", "off") and self.is_time(np) else 0)) for end, c, np in self.np(i + 1)]
            if w in ("by", "without", "after", "before", "about"):
                found += [(end, {"deeds": [(w, deed)]}, c + 0.1) for end, c, deed in self.vps(i + 1, "ing", False)]
        for end, c, np in self.plain(i):
            if self.is_time(np):
                found.append((end + (t[end:end + 1] == ["ago"]), {"times": [np.but(ago=t[end:end + 1] == ["ago"] or None)]}, c + 0.1))
        if w == "long-ago":
            found.append((i + 1, {"times": [Np(ago=True)]}, 0))
        if w == "out" and t[i + 1:i + 2] != ["of"]:  # go out tonight
            found.append((i + 1, {"advs": [("outside", "")]}, 0.2))
        if w in ADVERBS and self.word(w) and w not in ("home", "back"):
            found.append((i + 1, {"advs": [(w, "")]}, 0.1))
        if w in OFTEN and w != "both":
            way = OFTEN[w]
            found.append((i + 1, {"advs": [(way[1:], "")]} if way[:1] == "+" else {"modal": "can"} if way == "can" else {"degree": way} if way in ("excess", "deficit") else {}, 0.1))
        if any(form == "ly" for _, form in self.forms(w)):
            found.append((i + 1, {"advs": [(next(b for b, f in self.forms(w) if f == "ly"), "")]}, 0.1))
        if w in SPOKEN:
            found.append((i + 1, {}, 0.05))
        for form in ("ing", "part"):
            for end, c, deed in self.vps(i, form, False):
                if t[end:end + 1] == [","]:
                    found.append((end, {"first": deed.but(passive=form == "part")}, c + 0.5))
        for end, told, c in found:
            j = end + (t[end:end + 1] == [","])
            if j < len(t):
                for k, more, c2 in self.fronts(j):
                    if not set(told) & set(more):
                        yield k, {**told, **more}, c + c2

    @rule
    def order(self, i):
        """Come here! Don't go! Let's eat."""
        t = self.t
        if i >= len(t):
            return
        you, told, c0 = Np(pron="you"), {"order": True}, 0.6
        i += t[i] in ("please", "now", "then")
        if t[i:i + 2] == ["let", "there"]:  # let there be light
            for end, c, claim in self.bare(i + 1):
                yield end, c, claim.but(order=True)
        if t[i:i + 1] == ["LETUS"]:
            for end, c, vp in self.vps(i + 1, "base", False):
                yield end, c, vp.but(subj=Np(pron="we"), order=True)
        if t[i:i + 2] == ["do", "not"] or t[i:i + 1] == ["never"]:
            told["neg"], i, c0 = True, i + 2 - (t[i] == "never"), 0.1
        for end, c, vp in self.vps(i, "base", False):
            yield end + (t[end:end + 1] == ["please"]), c + c0, vp.but(subj=you, **told)
            if t[end:end + 2] == [",", "please"]:
                yield end + 2, c + c0, vp.but(subj=you, **told)

    @rule
    def claims(self, i):
        """One claim, or some with and, or and but."""
        yield from self.claim(i)
        for end, c, first in self.claim(i):
            j = end + (self.t[end:end + 1] == [","])
            if self.t[j:j + 1] and self.t[j] in ("and", "or", "but"):
                for end2, c2, second in self.claim(j + 1):
                    yield end2, c + c2 + 0.2, Group(items=[first, second], conj="or" if self.t[j] == "or" else "and")

    @rule
    def unit(self, i):
        """A claim with its because, if or when, on either side."""
        t = self.t
        if i >= len(t):
            return
        start = i + (t[i] in ("and", "but", "so", "then") and t[i + 1:i + 2] != [] and t[i + 1] in SUBS)
        if t[start] in SUBS or t[start] in ("where", "wherever") and "," in t[start:]:
            for end, c, sub in self.claims(start + 1):
                j = end + (t[end:end + 1] == [","])
                j += t[j:j + 1] == ["then"]
                for end2, c2, main in [*self.claim(j), *self.order(j)]:
                    for end3, c3, full in self.subs(end2, Join(kind=SUBS.get(t[start], "if"), main=main, sub=sub, front=True)):
                        yield end3, c + c2 + c3, full
        for end, c, main in [*self.claim(i), *self.order(i)]:
            for end2, c2, full in self.subs(end, main):
                yield end2, c + c2, full

    def subs(self, i, main, deep=0):
        yield i, 0, main
        t, j = self.t, i + (self.t[i:i + 1] == [","])
        if j < len(t) and t[j] in SUBS and deep < 2:
            for end, c, sub in self.claim(j + 1):
                asked = main.items[-1] if isinstance(main, Group) else main  # she smiled and asked me if I was happy
                c += 1 if t[j] in ("if", "when") and isinstance(asked, Clause) and asked.verb in ("ask", "wonder", "know", *(("remember", "forget", "tell", "show", "say", "understand", "guess") if t[j] == "when" else ())) and not asked.inner and (t[j] == "if" or asked.obj is None or self.folk(asked.obj)) else 0  # he asked me if I was happy
                for end2, c2, full in self.subs(end, Join(kind=SUBS[t[j]], main=main, sub=sub), deep + 1):
                    yield end2, c + c2, full

    @rule
    def whole(self, i):
        t = self.t
        for end, c, one in self.unit(i):
            yield end, c, [("", one)]
            comma = t[end:end + 1] == [","]
            j = end + comma
            if j >= len(t):
                continue
            link = t[j] if t[j] in ("and", "but", "so", "or", "then", "yet") else ""
            if link or comma:
                j += bool(link)
                j += t[j:j + 1] == [","]
                j += link in ("and", "but", "so") and t[j:j + 1] == ["then"]
                if link == "but" and t[j:j + 1] == ["not"] and isinstance(one, Clause) and one.obj is not None and not one.neg:  # she likes tea but not coffee
                    for end2, c2, np in self.np(j + 1):
                        yield end2, c + c2 + 0.1, [("", one), ("", one.but(obj=np, neg=True))]
                for end2, c2, more in self.whole(j):
                    if link == "or":
                        first, *others = more
                        yield end2, c + c2 + 0.2, [("", Group(items=[one, first[1]], conj="or")), *others]
                    else:
                        yield end2, c + c2 + (0.25 if link else 1.2), [("", one), ("so" if link == "so" else "", more[0][1]), *more[1:]]

    def how(self, i):
        """How old, how big."""
        for end, base, form, c in self.readings(i + 1):
            if form == "base" and self.is_adjective(base):
                yield end, ("is" if base != "old" else "how-old", base, "?", "", False), c

    @rule
    def question(self, i):
        """Did she find him? Who found him? Where is he? Why did he go?"""
        t = self.t
        if i >= len(t):
            return
        w = t[i]
        if w in SUBS and w not in ("when",):
            for end, c, sub in self.claims(i + 1):
                j = end + (t[end:end + 1] == [","])
                for end2, c2, main in self.question(j):
                    yield end2, c + c2, main if isinstance(main, Join) else Join(kind=SUBS[w], main=main, sub=sub, front=True)
        for end, c, claim in self.asked(i, False):
            for end2, c2, full in self.subs(end, claim.but(asks="whether")):
                yield end2, c + c2, full
        if w in ("why", "where", "when", "how"):
            for end, c, claim in self.asked(i + 1, False):
                yield end, c, claim.but(asks=w)
            if w == "where":
                for end, c, claim in self.asked(i + 1, True):
                    if isinstance(claim, Clause) and claim.verb == "be":
                        yield end, c, claim.but(asks=w, comp=[])
        if w in ("how-long", "how-often"):
            yield from ((end, c, claim.but(asks=w)) for end, c, claim in self.asked(i + 1, False))
        if w == "how":
            for end, item, c in self.how(i):
                if t[end:end + 1] and t[end] in BE:
                    for end2, c2, who in self.np(end + 1):
                        yield end2, c + c2, Clause(verb="be", subj=who, comp=[item], tense=BE[t[end]], fin=t[end], asks="how-much")
            if t[i + 1:i + 2] and t[i + 1] in BE:  # how was your trip: good or bad
                for end, c, who in self.np(i + 2):
                    yield end, c - 0.3, Clause(verb="be", subj=who, comp=[("is", "well" if who.pron in ("you", "he", "she", "they") or self.folk(who) else "good", "?", "", False)], tense=BE[t[i + 1]], fin=t[i + 1], asks="how-much")
        start = i + 1 if w in PREPS and t[i + 1:i + 2] and t[i + 1] in ("who", "whom", "what", "which", "whose") else i
        if t[start] in ("who", "what", "which", "whose", "how-many", "whom"):
            for end, c, who in self.one(start):
                if start == i:
                    yield from ((end2, c + c2, vp.but(subj=who, asks="who")) for end2, c2, vp in self.vps(end, "fin", False))
                    yield from ((end2, c + c2, claim.but(fill=who, asks="who")) for end2, c2, claim in self.asked(end, True))
                    if t[end:end + 1] and t[end] in BE:  # who are you
                        for end2, c2, subject in self.np(end + 1):
                            yield end2, c + c2 - 0.05, Clause(verb="be", subj=subject, comp=[("who", "", "", "", who)], tense=BE[t[end]], fin=t[end], asks="who")
                    if t[end:end + 2] == ["about"]:
                        yield end, 9, Clause(verb="be", subj=who)
                else:
                    yield from ((end2, c + c2, claim.but(pps=[(w, who), *(claim.pps or [])], asks="who")) for end2, c2, claim in self.asked(end, False) if isinstance(claim, Clause))
        yield from ((end, c + 1.5, claim.but(asks="whether")) for end, c, claim in self.claim(i))

    def asked(self, i, gap):
        """A claim with its helping verb first: "did she find him", "is he old"."""
        t = self.t
        if i >= len(t):
            return
        w = t[i]
        no = t[i + 1:i + 2] == ["not"]
        j = i + 1 + no
        told = {"neg": True} if no else {}
        if w in BE and t[j:j + 1] == ["there"]:
            for end, c, who in self.np(j + 1):
                if t[end:end + 1] == ["left"] and who.words:
                    end, who = end + 1, who.but(words=[("rest", ""), *who.words])
                for end2, c2, claim in self.rounds(end, Clause(verb="exist", subj=who, there=True), False):
                    yield end2, c + c2, claim.but(tense=BE[w], fin=w, **told)
        for end, c, who in self.np(j):
            if w in BE:
                forms, tell = ("ing", "part", "pred"), {"tense": BE[w], "agree": ONE.get(w), "fin": w}
            elif w in HAVE:
                forms, tell = ("part",), {"tense": "past", "agree": ONE.get(w), "fin": w}
            elif w in DO:
                forms, tell = ("base",), {"tense": DO[w], "agree": ONE.get(w), "fin": w}
            elif w in MODALS:
                forms, tell = ("base",), {"modal": MODALS[w]}
            else:
                return
            if w in BE and t[end:end + 2] in (["going", "to"], ["about", "to"]):  # what are you going to do
                yield from ((end2, c2, vp.but(subj=who)) for end2, c2, vp in self.helped(end + 2, "base", gap, c, {**told, "tense": BE[w], "agree": ONE.get(w), "fin": w, "modal": "will"}))
            if w in BE and gap and t[end + 1:end + 2] and t[end + 1] in PREPS and len(t) <= end + 2:  # what is he afraid of
                for end2, base, form, c2 in self.readings(end):
                    if end2 == end + 1 and form == "base" and self.is_adjective(base):
                        yield end + 2, c + c2, Clause(verb="be", subj=who, comp=[("is", base, "", "base", False)], pps=[(t[end + 1], GAP)], tense=BE[w], fin=w, **told)
            for form in forms:
                for end2, c2, vp in self.helped(end, form, gap, c, {**told, **tell, **({"passive": True} if form == "part" and w in BE else {})}):
                    yield end2, c2, self.weather(vp) if who.pron == "it" and vp.verb else vp.but(subj=who)

    # ---- The way in ----

    def read(self, text):
        """The cheapest way to read a sentence: (tree, skipped words, unknown words)."""
        asks = text.rstrip(" \"'").endswith("?")
        text = swap(r"^([A-Z][a-z]*ing)( [^.]*?)? is (\w+er|more \w+) than ([a-z]+ing)( [^.]+)?\.$", lambda m: f"It is {m[3]} to {self.unwind(m[1])}{m[2] or ''} than to {self.unwind(m[4])}{m[5] or ''}.", text)
        if better := re.fullmatch(r"(It (?:is|was|would be|'s)) (more \w+|\w+) to (.+?) than (?:to )?(.+?)([.!]*)", text):
            word = better[2].removeprefix("more ")
            if base := word if " " in better[2] else next((b for b, form in self.forms(word) if form == "er"), None):
                text = f"{better[1]} {better[2]} to {better[3]}, and it is less {base} to {better[4]}{better[5]}"
        if rather := re.fullmatch(r"(.*?\b(\w+))(?: would|'d) rather (?!not )(.+?)(?: than (.+?))?([.!?]*)", text):  # I would rather die than live
            text = f"{rather[1]} want to {rather[3]}" + (f", and {rather[2].lower() if rather[2] in ("He", "She", "We", "They", "You", "It") else rather[2]} do not want to {rather[4]}" if rather[4] else "") + rather[5]
        if choice := re.fullmatch(r"(?:which|what|who)(?: one| of them)? ((?:do|does|did|would|will|can|should) .+?),? ((?:the |a |an |my |your )?[\w'-]+) or ((?:the |a |an |my |your )?[\w'-]+)\?", text, re.I):  # which do you prefer, tea or coffee?
            text = f"{choice[1]} {choice[2]} or {choice[3]}?"
        if choice := re.fullmatch(r"(?:which|what|who)(?: one| of them)? (is|are|was|were) (more [\w-]+|\w+er|better|worse)(?: one)?, (.+?) or (.+?)\?", text, re.I):  # which is bigger, the sun or the moon?
            text = f"{choice[1]} {choice[3]} {choice[2]} than {choice[4]}?"
        self.t, self.memo, self.strange = self.tokens(text), {}, set()
        if match := re.fullmatch(r"the (more|less|\w+er) (.+) , the (more|less|\w+er) (.+)", " ".join(self.t)):  # the more you learn, the more you forget; the older he gets, the slower he walks
            halves = []
            for much, rest in (match.groups()[:2], match.groups()[2:]):
                last = rest.split()[-1]
                kind = any(b in ("get", "become", "be", "feel", "grow", "look", "taste", "seem", "is", "are") for b in [last, *(b for b, _ in self.forms(last))])
                base = {"better": "good" if kind else "well", "worse": "bad" if kind else "badly"}.get(much) or next((b for b, form in self.forms(much) if form == "er"), None)
                some = rest.split()
                if much in ("more", "less") and len(some) > 2 and (some[1] in PRONOUNS or some[1] in DETS or some[1] in OWNERS):  # the more stubborn he becomes
                    rest = " ".join([*some[1:], some[0]])
                self.t, self.memo, self.strange = rest.split(), {}, set()
                if any(end == len(self.t) for end, *_ in self.np(0)) and base:  # the bigger the fish
                    rest += " is"
                tree, *_ = self.read(f"{rest} {base}" if base else rest)
                halves.append(tree and (tree[0][1].but(degree="deficit" if much == "less" else "excess")))
            if all(halves):
                return [("", Join(kind="if", main=halves[1], sub=halves[0], front=True))], [], []
            self.t, self.memo, self.strange = self.tokens(text), {}, set()
        if self.t[:1] == ["not"] and self.t[1:2] in (["everyone"], ["everything"], ["every"], ["all"], ["everybody"]):  # not everyone can swim
            tree, *more = self.read(swap(r"^\W*not ", "", text, flags=re.I))
            if tree and isinstance(tree[0][1], Clause):
                return [("", tree[0][1].but(notall=True)), *tree[1:]], *more
            self.t, self.memo, self.strange = self.tokens(text), {}, set()
        while self.t and self.t[-1] == ",":
            self.t.pop()
        if not self.t:
            return [], [], []
        best = None
        for start in range(min(3, len(self.t))):
            some = [(cost, tree) for end, cost, tree in self.whole(start) if end == len(self.t)]
            if asks or start == 0 and self.t[0] in ("who", "what", "why", "how", "when", "where"):
                some += [(cost - 1, [("", tree)]) for j in range(start, min(start + 3, len(self.t))) if j == start or self.t[j - 1] in (",", *SPOKEN)
                         for end1, c1, asked in self.question(j) for end, c2, tree in (self.subs(end1, asked) if isinstance(asked, Clause) and asked.asks not in (None, "whether") else [(end1, 0, asked)]) for cost in [c1 + c2] if end == len(self.t)]
            some = sorted(some, key=lambda s: s[0])
            if some and (best is None or some[0][0] + 9 * start < best[0]):
                best = some[0][0] + 9 * start, some[0][1], self.t[:start]
            if best and best[0] < 9:
                break
        if best is None or best[0] > 4:  # wolf! a dog on the road.
            some = sorted(((c + 3, np) for end, c, np in self.np(0) if end == len(self.t) and not np.asks and not np.deed), key=lambda s: s[0])
            if some and (best is None or some[0][0] < best[0]):
                best = some[0][0], [("", Clause(verb="exist", subj=some[0][1], there=True))], []
        if best is None and (ending := re.fullmatch(r"(.+), ([\w-]+)(?:,? (?:and|but) ([\w-]+))?[.!]*", text)) and all(any(self.is_adjective(b) and f == "base" or f == "part" for b, f in self.forms(w.lower())) for w in ending.groups()[1:] if w):  # they found him, tired but alive
            tree, *more = self.read(ending[1] + ".")
            states, *_ = self.read(f"He is {ending[2]}{f' and {ending[3]}' if ending[3] else ''}.")
            if tree and states and isinstance(tree[-1][1], Clause) and isinstance(states[0][1], Clause):
                main = tree[-1][1]
                whom = main.obj if main.obj is not None and self.folk(main.obj) else main.subj
                return [*tree, ("", states[0][1].but(subj=whom))], *more
            return None, [], []
        if best is None:
            return None, [], []
        self.cost = best[0]
        if best[2] in (["could", "you"], ["can", "you"], ["would", "you"], ["will", "you"]):  # could you open the window, please
            best = best[0], best[1], []
        return best[1], [w for w in best[2] if w not in SPOKEN and w != ","], sorted(w for w in self.strange if not w.startswith(("rank-", "clock-")) and not (w.endswith("'s") and self.forms(w[:-2])))
