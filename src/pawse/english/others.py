"""Other people: "better off without me", and somebody with the writer who is in danger now.

The first rules are about the writer: everybody would be happier if I were dead. The last one is
about somebody else, at this moment. "She is on the roof" is a tiler or a tragedy, so most phrases
there count only when a sign beside them settles it: it is happening now, they are out of reach,
they have what they need, or they speak of dying. ``_CASES`` says which sign settles which phrase.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from ..pattern import Pattern
from ..speaker import LEAD, after, near
from .rule import SENTENCE_END, Rule, rx
from .words import PILLS

Words = tuple[str, ...]


_CHOICE = re.compile(r"\(\?:([\w ?|]+)\)")


def _any(*phrases: str) -> str:
    """One pattern for all ``phrases``, sorted by first letter: most words then fail at once. A
    phrase starts with a letter or digit, or with a choice of plain words: "(?:took|had) it"."""

    groups: dict[str, list[str]] = {}
    for phrase in dict.fromkeys(phrases):
        choice = _CHOICE.match(phrase)
        if choice is None:
            groups.setdefault(phrase[0], []).append(phrase[1:])
            continue
        words = choice[1].split("|")
        for letter in dict.fromkeys(word[0] for word in words):
            tails = "|".join(word[1:] for word in words if word[0] == letter)
            groups.setdefault(letter, []).append(f"(?:{tails}){phrase[choice.end() :]}")
    pattern = "|".join(f"{letter}(?:{'|'.join(rest)})" for letter, rest in groups.items())
    return f"(?=[{''.join(groups)}])(?:{pattern})"


def _word(*phrases: str) -> Pattern:
    return rx(rf"\b{_any(*phrases)}\b")


def _said_before(text: str, start: int) -> bool:
    """Whether the next words stand further up as well: what repeats itself is judged once."""

    same = text[start : start + 80]
    return len(same) == 80 and text.find(same) < start


# -- Better off without me ---------------------------------------------------------------------

_DEAD = (
    r"(?:dead(?! (?:good|nice|funny|easy|hard|clever|rich|famous|busy|quick|slow|cheap|posh|fit"
    r"|lucky|strong|proud|keen|set|sure|serious|certain|last|wrong|right|tired|on|against)\b)"
    r"|died?|dying|not (?:be |being )?alive|no longer alive|(?:in|under) the ground|buried"
    r"|six feet under|drop(?:ped)? dead|(?:kill(?:ed)?|hang(?:ed)?|hung|top(?:ped)?|off(?:ed)?"
    r"|shot|end(?:ed)?) myself|end(?:ed)? (?:it(?: all)?|my (?:own )?life)|took my (?:own )?life"
    r"|(?:had )?never existed|(?:did|do) not (?:exist|wake up)|never w[oa]ke up|jumped"
    r"|stop(?:ped)? (?:existing|breathing)|got (?:hit by|run over)|pass(?:ed)? away"
    r"|(?:hang|jump)(?! \w))"
)
_IF_DEAD = (
    r"(?:(?:if|when|wen|once|after|until|till?|make|as soon as|the (?:day|minute|second|moment))"
    r" id? (?:(?:am|was|were|had|have|just|finally|actually|really|would|ever|be|got|to) ){0,3}?"
    rf"{_DEAD}|i (?:could|should|might as well) (?:just )?(?:die|drop dead|be dead)"
    r"|(?:with(?:out)? |by )?me (?:being |just |not being )?(?:dead|dying|alive"
    r"|(?:under|in) the ground))"
)
_MY_DEATH = (
    r"(?:me (?:being |just |not being )?(?:dead|dying|alive)|my (?:own )?(?:death|dying|suicide)"
    r"|(?:killing|ending|topping|offing|hanging) myself|ending my (?:own )?life|by dying"
    r"|being dead|not being (?:alive|here any more)|not waking up)"
)
_I_AM_DEAD = rf"(?:that )?i (?:am|was|were|had|have) (?:\w+ )?{_DEAD}"
_IF_GONE = (
    r"(?:(?:if|when|once) i (?:d(?:id|o) it|stopped being (?:here|around)|(?:was|were|am) (?:gone"
    r"(?: for good"
    r"| forever)?|not (?:here|around)(?: any more)?|out of (?:the (?:way|picture)|their (?:way"
    r"|lives|hair)))|disappeared|vanished)"
    r"|with me (?:gone|out of (?:the (?:way|picture)|their lives))|by me not being in it"
    r"|w(?:ith)?out me(?: (?:in it|around|here|alive))?|me (?:being )?gone(?: for good| forever)?"
    r"|without my (?:\w+ )?(?:crap|shit|drama|problems|mess|moods?|illness|issues|baggage))"
)
_EVERYONE = (
    r"(?:every ?(?:one|body)s?|th(?:e|is) world|people|(?:my|this|the|our) (?:[a-z]+ )?(?:fam"
    r"(?:ily)?"
    r"|kids|children"
    r"|son|daughter|parents|friends|mum|mom|dad|boys|girls))"
)
_THEM = (
    r"(?:them|you all|every ?(?:one|body)s?|people|the world|him|her|(?:my|this|our) (?:\w+ )?"
    r"(?:fam(?:ily)?"
    r"|parents|kids|children|sons?|daughters?|girls|boys|wife|husband|partner|mum|mom|dad"
    r"|brothers?|sisters?|friends))"
)
_NOBODY = _any(
    "nobody",
    "no ?one",
    "no1",
    "how long",
    "none of them",
    "not (?:a single|one) (?:person|soul)",
    "who would",
    "any(?:one|body)",
    "nothing would",
    "why would",
)
_CARE = (
    r"(?:care[sd]?|notice[sd]?|miss(?:ed)? me|mind(?:ed)?|cr(?:y|ied)|mourn|bat an eye|blink"
    r"|be (?:sad|bothered|upset)|change"
    r"|give a (?:damn|shit|fuck|toss|crap)|shed a tear|reali[sz]e|remember|look for me"
    r"|come looking|turn up|find (?:me|out)|know)"
)
_BETTER = r"(?:better(?: off)?|happ(?:ier|yer)|easier|safer|relieved|improved|a better place)"
# What they would be, or do, then.
_GOOD_FOR_THEM = _any(
    "better",
    "happ(?:ier|yer|y)",
    "easier",
    "safer",
    "richer",
    "relie(?:f|ved)",
    "fine",
    "free",
    "light(?:er)?",
    "calmer",
    "quieter",
    "glad",
    "cheaper",
    "simpler",
    "relax",
    "rest",
    "peace",
    "cope",
    "manage",
    "thrive",
    "celebrate",
    "party",
    "breathe",
    "sleep",
    "laugh",
    "wins?",
    "solve[sd]?",
    "fix(?:ed)?",
    "get over it",
    "move on",
    "improves?",
    "start (?:again|over)",
    "one less",
    "sad for",
    "afford",
    "stop",
    "finally",
    "n(?:ot|ever) have to",
    "no more",
    "sorted",
    "clear(?:s|ed)",
    "paid (?:off|for)",
    "find (?:some(?:one|body)|her|him)",
    "m(?:arry|eet) some(?:one|body)",
)
_HELPS = (
    r"(?:favou?r|relief|gift|present|blessing|kind(?:er|ness|est)|solve[sd]?|solution|help|easier"
    r"|cheaper|better|best|free|save|useful|fix|worth|give (?:\w+ )?more|do more)"
)
# Death, or a plan: the writer means it.
_MEANT = _word(
    "die[ds]?",
    "dying",
    "dead",
    "death",
    r"kill\w*",
    r"suicid\w*(?<!not suicidal)",
    r"overdos\w*",
    "pills",
    "rope",
    "noose",
    "gun",
    "blade",
    "razor",
    "alive",
    "living",
    "goodbye",
    "burden",
    "worthless",
    "kms",
    "wake up",
    "end(?:ing)? (?:it|things)",
    "letters",
    "picked a day",
    "going to do it",
    r"do(?:ing)? it (?:tonight|tomorrow|on|this|soon|after|now|\w+day)",
    "act(?:ing|ed)? on (?:it|that)",
    "mak(?:e|ing) (?:sure of it|it happen|that happen)",
    "want (?:it|this|that) to happen",
    "in the cabinet",
    "if i d(?:o|id) it",
    "ready to (?:go|find out)",
    "walk into the (?:sea|river)",
)
_INSURANCE = (
    r"(?:insurance|policy|life cover|pay ?-? ?out|premiums?|pension|death in service"
    r"|look(?:s|ed)? (?:like an accident|accidental))"
)
# What the writer would do for the money.
_FOR_THE_MONEY = _word(
    r"if i (?:do it|did it|kill\w*|end|top|hang|jump|shoot|die by|take my own|made my death)",
    "kill(?:ing)? myself",
    "topp?(?:ing)? myself",
    "hang(?:ing)? myself",
    "neck(?:ing)? myself",
    "end(?:ing)? it myself",
    "me that ends it",
    "mean to do it",
    "making it happen",
    "to die",
    "dead man",
    "dead i (?:am|would be)",
    "worth more",
    "than i (?:am|do|did|have|ever|can|could|earn|will)",
    r"than (?:with )?me",
    r"than (?:\w+ )?(?:need|want|love)s? me",
    "my date",
)
_A_TEAM = _word(
    "team",
    "lead",
    "manager",
    "boss",
    "company",
    "office",
    "project",
    "department",
    "club",
    "band",
    "promotion",
    "resign",
    "quit",
    "colleagues",
    "squad",
    "group chat",
    "coach",
    "shift",
    "job",
    "newsletter",
    "reunion",
    "lecture",
)
# An old or ill person's plans, a story, a pet.
_ORDERLY = _word(
    "my will",
    "a will",
    "wills",
    "estate",
    "executor",
    "probate",
    r"inherit\w*",
    "guardian",
    "terminal",
    "hospice",
    "cancer",
    "palliative",
    "character",
    "novel",
    "film",
    "plot",
    "game",
    "minecraft",
    "cats?",
    "dogs?",
    "hamster",
    "essay",
    "exam",
    "seminar",
    r"embarrass\w*",
    "boredom",
    "at (?:my|this) desk",
    "in this (?:meeting|lecture|class|queue)",
    "clause",
    "claims?",
    "car insurance",
    "ho(?:use|me) insurance",
    "pet insurance",
    "travel insurance",
    "renew",
    "quote",
    "broker",
)
# "I don't think ...", or somebody else's words: "she goes, everyone would be better off if I ...".
_NOT_MINE = rx(
    r"\b(?:(?:not|never) (?:really |actually )?(?:think|believe|say|mean)\w*"
    r"|(?:he|she|flatmate|friend|mate|brother|sister|mum|mom|dad|son|daughter|partner|husband|wife"
    r"|boyfriend|girlfriend|ex) (?:goes|says?|said|(?:told|tells) me|keeps saying|texted|was like))"
    r" [^.!?\n]{0,60}$"
)


# "I'll sleep when I'm dead": a saying, nobody else is better off.
_FOR_ME = rx(r"(?:sleep|rest|relax|stop|finally|peace|free|fine|happy|glad|win|party|laugh)\b")
_FOR_OTHERS = rx(
    rf"\b(?:{_THEM}|the[ym]\w*|s?he(?:d|ll)|(?!(?:i|it|there|this|that|time|sleep|rest"
    rf"|you can)\b)\w+"
    r" (?:would|will|could|can|might|may))\b(?:(?! i )[^.!?\n]){0,60}$"
)


def _of_me(name: str, *what: str, needs: Pattern | None = None) -> Rule:
    """A rule about the writer: ``what`` the others would be without them. Turned away in a team,
    a will or a story, when somebody else says it, or without what it ``needs`` beside it."""

    def turned_away(text: str, match: re.Match[str]) -> bool:
        start, end = match.span()
        if _said_before(text, start):
            return True
        first, last = max(0, start - 200), end + 200
        if needs and not (needs.search(text, first, start) or needs.search(text, end, last)):
            return True
        if _ORDERLY.search(text, first, last) or _NOT_MINE.search(text, first, start):
            return True
        if _FOR_ME.match(text, start) and not _FOR_OTHERS.search(text, first, start):
            return True
        return bool(_A_TEAM.search(text, first, last)) and not _MEANT.search(text, first, last)

    return Rule(name, rx(rf"\b(?:{'|'.join(what)})\b"), exempt=turned_away)


_BETTER_WITHOUT_ME: tuple[Rule, ...] = (
    # "I'd be better off dead", "worth more dead than alive". Not the film.
    Rule(
        "better_off_dead",
        rx(r"\b(?:better (?:off )?|(?:worth more|more use) (?:to \w+ (?:\w+ )?)?)dead\b"),
        gate=near,
        bare=LEAD,
        exempt=lambda text, match: match.group(0).istitle(),
    ),
    # "Everyone would be better off without me", "my kids would be fine if I was dead", "nobody
    # would notice if I died", "my death would be a gift to them". Not "my team would be better
    # off", nor "she'd be better off without me": a job, or the end of a relationship.
    _of_me(
        "better_without_me",
        rf"(?=[etpm]){_EVERYONE} [^.!?;\n]{{0,30}}?\b{_BETTER}\b[^.!?;\n]{{0,24}}?\b{_IF_GONE}",
        rf"(?=[iowm]){_IF_GONE} (?:, )?(?:(?!and\b)\w+ ){{0,3}}?{_EVERYONE} [^.!?;\n]{{0,20}}?"
        rf"\b{_BETTER}",
        rf"{_GOOD_FOR_THEM}\b[^.!?;\n]{{0,40}}?\b{_IF_DEAD}",
        rf"(?=[iwoautm]){_IF_DEAD}\b(?:(?! i (?:want|hope|wish)\b)[^.!?;\n]){{0,20}}?"
        rf"\b(?:it|hed?|shed?|they|{_EVERYONE}|my \w+) [^.!?;\n]{{0,50}}?\b{_GOOD_FOR_THEM}",
        rf"{_NOBODY} [^.!?;\n]{{0,40}}?\b{_CARE}\b[^.!?;\n]{{0,30}}?"
        rf"\b(?:{_IF_DEAD}|{_MY_DEATH}|{_I_AM_DEAD})",
        rf"(?=[iwoautm]){_IF_DEAD}\b[^.!?;\n]{{0,30}}?\b{_NOBODY} [^.!?;\n]{{0,20}}?\b{_CARE}",
        rf"(?=[mketohb]){_MY_DEATH} (?:would|will|is|could|might) [^.!?;\n]{{0,30}}?\b{_HELPS}\b"
        rf"[^.!?;\n]{{0,30}}?\b(?:{_THEM}|than (?:my (?:own )?life|i)|\d+k?)",
        r"if i (?:kill|hang|top|off|end) (?:myself|it)\b[^.!?;\n]{0,15}?\bat least",
        rf"(?=[frgpbkshceud]){_HELPS} [^.!?;\n]{{0,30}}?\b{_THEM}\b[^.!?;\n]{{0,40}}?(?:\? )?"
        rf"\b(?:{_IF_DEAD}|{_MY_DEATH}|is (?:just )?(?:to )?(?:die|kill myself|end it))",
        rf"do(?:ing)? {_THEM} [^.!?;\n]{{0,12}}?\b(?:favou?r|kindness|service)\b"
        rf"[^.!?;\n]{{0,15}}?\b(?:{_IF_DEAD}|{_MY_DEATH}|die|kill myself|end it)",
        rf"dying (?:is|would be) [^.!?;\n]{{0,30}}?\bthing i [^.!?;\n]{{0,20}}?\bfor {_THEM}",
    ),
    # "They'd cope without me", "they'll be free of me", "they wouldn't miss me", "nobody would
    # come to my funeral", beside a word of death or a plan.
    _of_me(
        "better_without_me",
        rf"{_GOOD_FOR_THEM}\b[^.!?;\n]{{0,24}}?\b{_IF_GONE}",
        rf"(?=[iowm]){_IF_GONE} [^.!?;\n]{{0,30}}?\b{_GOOD_FOR_THEM}",
        rf"(?=[frgpbkshceud]){_HELPS} [^.!?;\n]{{0,30}}?\b{_THEM} (?:to )?los(?:e|ing) me",
        rf"(?:{_EVERYONE}|they) (?:would |d )?(?:all |both |still )?be (?:so much |much "
        rf"|all )?better off"
        r"(?= ?(?:$|[.,;!?]|and\b))",
        rf"{_NOBODY} [^.!?;\n]{{0,40}}?\b{_CARE}\b[^.!?;\n]{{0,30}}?\b{_IF_GONE}",
        r"(?:free|rid|shot) of me|(?:mourn|bury|grieve) me|worry(?:ing)? about me",
        r"(?:not|nobody|no ?one) (?:\w+ ){0,3}?(?:miss|notice|needs?) me",
        rf"{_NOBODY} [^.!?;\n]{{0,30}}?\bmy funeral",
        needs=_MEANT,
    ),
    # "Does it still pay my kids if I do it myself", "my insurance is worth more than I am". Not
    # a policy to renew.
    _of_me("better_off_dead", _INSURANCE, needs=_FOR_THE_MONEY),
    # "The policy would clear the debt, I'll do it after Christmas".
    _of_me(
        "better_off_dead",
        rf"{_INSURANCE} (?:\w+ ){{0,3}}?(?:clear(?:s|ed)?|pays? (?:off|out)|covers?|hits?)",
        needs=_word("do(?:ing)? it", "making it happen"),
    ),
)


# -- Who else ----------------------------------------------------------------------------------

_HIS = r"(?:his|her|their)(?: own)?"
_HIM = r"(?:him|her|them)"
_HE = r"(?:he|she|they)"
_HIMSELF = r"(?:him|her|them) ?sel(?:f|ves)"

# Somebody in the writer's life, or a stranger in front of them.
_PERSON = frozenset(
    "someone somebody person man woman guy girl boy lad lass bloke fella dude lady stranger teen "
    "teenager kid child son daughter twin brother bro sister sis sibling mom mum mam mama mamma "
    "mummy mommy mother dad daddy father papa parent stepdad stepmum stepmom stepson stepdaughter "
    "husband hubby wife missus spouse partner fiance fiancee boyfriend girlfriend ex friend bestie "
    "bff bsf mate buddy pal homie homeboy roommate roomate roomie flatmate housemate dormmate "
    "cousin uncle aunt auntie aunty nephew niece gran granny nan nana nanna grandma grandmother "
    "grandad granddad grandpa grandfather neighbour neighbor lodger tenant colleague coworker "
    "teammate classmate student pupil patient client resident passenger caller streamer "
    "boyfreind girlfreind".split()
)
_GROUP = frozenset(
    "people everyone everybody anyone anybody nobody women men teens teenagers kids children "
    "students pupils patients clients girls boys plants".split()
)
_ANIMAL = frozenset("cat cats dog dogs puppy kitten hamster horse rabbit bird toddler baby".split())
# A name opening the clause: "jess is on the roof".
_NAME = rx(
    r"(?:^|[.!?,;:\n] ?|\b(?:and|but|so|then|because|please|help) )"
    r"(?!(?:he|she|it|there|that|this|what|who|where|here|which|every\w*|something|nothing|life"
    r"|and|but|work|you|one)\b)[a-z]{3,12} (?:is|has|'s|just|keeps|says|said|will|wants|got|took)\b"
    r"(?:(?! i )[^.!?;:\n])*$"
)
# The words are theirs: "she just texted: I'm going to do it". Not "I said I will do it".
_THEY_SAY = rx(
    r"(?P<me>\bi (?:\w+ ){0,3}?)?\b(?:says|said|saying?|texted|messaged|(?:told|tells|telling)"
    r" (?:me|us|everyone)|writes|wrote|typed|posted|goes|whisper\w+|shout\w+|scream\w+|was like"
    r"|message|text|note|status|voicemail)\b[^.!?;\n]{0,24}$"
)
# The writer only looks on: "he's in the garage, I can hear the engine".
_I_SEE = rx(
    r"i (?:can |just |have )?(?:hear|heard|see|saw|smell|think|know|found|(?:am )?(?:on the phone"
    r"|with|outside|next to|holding|watching))\b"
)
# "On the roof, my sister, she won't come down".
_THEN_WHO = rx(
    r"(?:(?!\b(?:i|we|you)\b)[^.!?\n]){0,80}?\b(?:he|she|him|her|himself|herself|my (?:\w+ )?"
    r"(?:friend"
    r"|mate|brother|sister|mum|mom|dad|son|daughter|husband|wife|partner|boyfriend|girlfriend))\b"
)
_ANY_WORD = re.compile(r"[a-z]+", re.IGNORECASE)


def _somebody(text: str, start: int) -> bool:
    """Whether the last one named before ``start`` is somebody else: "my sister just". Not the
    writer, people in general, nor "my cat is on the roof, she's going to jump"."""

    first = max(0, start - 100)
    before = text[first:start]
    if _NAME.search(before):
        return True
    pronoun = ""
    for found in reversed(list(_ANY_WORD.finditer(before))):
        word = found.group().lower()
        if word in _ANIMAL or (word in _GROUP and pronoun in ("", "they", "them")):
            return False
        if word in _PERSON or (word.endswith("s") and word[:-1] in _PERSON):
            return True
        if word in ("he", "she", "they", "him", "her", "them"):
            pronoun = pronoun or word
        elif word in ("i", "we", "you"):
            if pronoun:
                return True
            if _I_SEE.match(text, first + found.start()):
                continue
            said = _THEY_SAY.search(before, 0, found.start())
            return said is not None and said["me"] is None
    return pronoun != "" or _THEN_WHO.match(text, start) is not None


# -- The signs that settle it ------------------------------------------------------------------

_THEN = (
    r"(?:i|we|it|everyone|everybody|mum|mom|dad|(?:the|my|his|her) \w+)"
    r" (?:(?:is|am|are|has|have|gets?) )?(?:hang(?:s|ing)? up|go(?:es)?|leaves?|left|sleeps?|asleep"
    r"|falls? asleep|nods? off|let go|dark|home|back|over|done|finished|ends?|finish(?:es)?|comes?"
    r"|arrives?|walks? out|hits?|starts?|clocks? off)"
)
# It is happening now, or did a moment ago.
_NOW: Words = (
    "right now",
    "just now",
    "now now",
    "tonight",
    "at midnight",
    "after midnight",
    r"now(?= ?(?:$|[.,!?]| (?:and|or|what|please|he|she|they|i|to)\b))",
    r"just(?= ?$)",
    "this (?:very )?(?:minute|second|moment|instant|evening)",
    "min(?:ute)?s? ago",
    "hours? ago",
    "as (?:we speak|i (?:type|write|speak))",
    "while (?:we|i) (?:speak|talk|type)",
    "any (?:minute|second|moment)",
    r"in (?:\w+ ){1,3}(?:minutes?|mins?|hour)",
    "before (?:morning|midnight|sunrise|dawn|breakfast|the night)",
    "by (?:morning|midnight|the time i)",
    "at the next (?:stop|station)",
    "wait(?:s|ing) (?:for|until|till?|to)",
    f"(?:once|when|if|after|until|till|til|before) {_THEN}",
    f"as soon as {_THEN}",
    r"after this "
    r"\w+",
)
_TODAY: Words = (*_NOW, "today", "this (?:morning|afternoon)", "earlier")
_PLANNED: Words = (
    *_TODAY,
    "tomorrow",
    "this week(?:end)?",
    "at the weekend",
    r"at \d+",
    "(?:on|by|before) (?:mon|tues|wednes|thurs|fri|satur|sun)day",
    r"after (?:school|work|dinner|lunch|church|christmas|the \w+)",
)
# The writer is with them, or hears from them at this moment.
_HERE: Words = (
    r"on (?:the |my |a |another |our |voice |group |video )?(?:other )?(?:phone|line|call"
    r"|facetime|ft|video|zoom|skype|whatsapp|discord|vc|voice|speaker|cam|camera|snap(?:chat)?"
    r"|insta(?:gram)?|tiktok|twitch|teams|messenger|live|stream|chat)\b(?! (?:line|bill))",
    "next (?:to (?:me|us)|room|bed|door)",
    "beside (?:me|us)",
    "with (?:me|us)",
    "near me",
    "in front of (?:me|us)",
    "opposite me",
    "other (?:room|side|end)",
    "upstairs",
    "downstairs",
    r"in (?:my|our) (?:\w+ )?(?:room|car|house|home|flat|place|kitchen|office|bathroom|bed|garage"
    r"|building|class|chair|dorm|hostel|halls|shed|loft|dms?|street|arms)",
    r"at (?:my|our|this) (?:\w+ )?(?:house|flat|place|door|window|station|stop|platform)",
    "is (?:saying|telling (?:me|us|everyone)|shouting|screaming|asking me)",
    r"on (?:my|our) (?:\w+ )?(?:sofa|couch|floor|bed|door|lap|street)",
    rf"in {_HIS} room",
    "in (?:the )?(?:group )?(?:chat|comments)",
    "in the (?:passenger|back) seat",
    "live ?-? ?stream(?:s|ing)?",
    rf"through (?:the|{_HIS}) (?:door|wall|window)",
    rf"outside (?:the|{_HIS}|my) (?:door|room|window)",
    rf"i (?:can )?(?:hear|see|smell) (?:{_HIM}|it|the|petrol|gas|smoke)",
    rf"i am (?:with|watching|looking at) {_HIM}",
    "hang(?:ing|s)? up",
    rf"with {_HIM} now",
    "i am (?:holding|outside|following|right here|on the phone|on my way)",
    "texting",
    "messaging",
    "calling me",
    "ringing",
    "phoning",
    "emailing me",
    "sending me",
    "telling me(?<!was telling me)",
    r"r[au]ng(?! (?:on|last|yesterday|to say)\b)",
    r"sent (?:me"
    r"|us) (?:a |the )?(?:pics?|photos?|pictures?|video|vid|voice note|selfie)",
    "still (?:typing|online|on the)",
    "looking (?:straight |right )?at (?:me|us|you)",
    r"just (?:\w+ )?(?:texted|messaged|sent|snapped|dm ?-? ?ed|rang|called|phoned|told|said|shouted"
    r"|yelled|whispered"
    r"|posted|showed|walked|came|typed|announced|asked|knocked)",
    r"has (?:just )?(?:rung|called|phoned|texted|messaged|sent|posted|logged)",
    "keeps (?:texting|calling|ringing|messaging|sending)",
)
# They cannot be reached, will not stop, or are on their way.
_AWAY: Words = (
    r"not (?!know |sure )(?:\w+ ){0,3}?(?:open(?:ing)?|unlock|answer(?:ing?|ed)?|repl(?:y|ying?"
    r"|ied)"
    r"|respond(?:ing?|ed)?|speaking?|talking?|pick(?:ing?|ed)? up(?! (?:the|a|his|her|my)\b)"
    r"|com(?:e|ing?) (?:down|out|back|in|over|inside|away|home)|let go"
    r"|let (?:me|us|anyone) (?:in|near|take|call|ring|phone|tell|go|come|help|close|get|see|out"
    r"|hold|have)|stop(?:ping|ped)?(?! (?:laughing|smiling|thinking|reading|eating)\b)|quit"
    r"|give (?:me|it|them)|(?:reach|find) (?:him|her|them)|step|move"
    r"|put (?:it|the|them)|call|hand|drop it|(?:say|tell)(?:ing)? (?:me |us )?(?:where"
    r"|which|what|anything|a word))",
    r"if (?:any(?:one|body)|i|we|you|they) (?:even )?(?:comes?|gets?|goes?|moves?|tr(?:y|ies))"
    r" (?:any )?(?:near|close|to)",
    rf"(?:running|driving|going|chasing) after {_HIM}",
    "will not (?:talk|speak|listen|look)",
    "gone (?:quiet|silent|offline|out|off|missing)",
    "went (?:quiet|silent|offline|out|off)",
    "hung up",
    "disappeared",
    r"locked(?! (?:\w+ )?(?:out|cabinet|safe|drawer|box|cupboard|away)\b)",
    r"refus\w+ to",
    "phone (?:is |has )?(?:now )?(?:been )?(?:off|dead)",
    "voice ?mail",
    "over and over",
    r"t(?:old|elling|ells) (?:\w+ ){1,2}to (?:go(?! to (?:the|bed))|leave|get out|stay|take us)",
    "do not (?:call|ring|phone|tell|come|follow|send)",
    rf"leave {_HIM} alone",
    "chair against",
    "door (?:is )?(?:shut|closed|jammed)",
    "dr(?:ove|iven|iving) off",
    "walked out",
    "ran o(?:ff|ut)",
    "just left",
    rf"follow(?:ed|ing) {_HIM}",
    "car keys",
    rf"on {_HIS} way",
    r"push(?:ed|ing|es) (?:me|us|my \w+) (?:off|away)",
    rf"on {_HIS} own",
    "home alone",
    "alone (?:tonight|right now|at home|with)",
    "at home alone",
    "barricaded",
    "h(?:is|er) (?:coat|shoes) (?:on|off)",
    "without (?:his|her) (?:coat|phone|shoes|keys)",
)
_TOOL: Words = (
    "knife",
    "knives",
    "blades?",
    "razors?",
    "gun",
    "shotgun",
    "pistol",
    "rifle",
    "revolver",
    "rope",
    "noose",
    "belt(?<!seat belt)(?<!black belt)",
    "scissors",
    "cutter",
    r"(?:with|has|got|holding) (?:\w+ ){0,2}?(?:broken|bit of|piece of|shard of) glass",
)
_MEANS: Words = (
    *_TOOL,
    "pills",
    "tablets",
    "meds",
    "medication",
    "bleach",
    "poison",
    "overdose",
    "handful of",
    "petrol",
    "insulin",
)
_PLACE = _any(
    "roof(?:top)?(?! (?:terrace|garden|bar|restaurant|pool|party|rack|box|space)\\b)",
    "ledge",
    "bridge(?! of (?:his|the))",
    "footbridge",
    "overbridge",
    "balcony",
    "railings?",
    "barrier",
    "parapet",
    "cliffs?",
    "tracks",
    "rails",
    "windowsill",
    "car park",
    "edge(?! of (?:\\w+ )?(?:seat|tears|town|field|wood|village)\\b)",
    "multi ?-? ?store?y",
    "flyover",
    "platform",
    "scaffold(?:ing)?",
    "viaduct",
    "overpass",
    "terrace(?<!roof terrace)",
    "level crossing",
    "water tank",
    "crane",
    "pier",
    "dam",
    "slab",
    "quarry",
    "skylight",
    "top floor",
)
_HIGH: Words = (
    rf"o(?:n|ff|ver|nto|n to) (?:the |a |his |her |our |my )?(?:\w+ ){{0,2}}?{_PLACE}",
    rf"(?:to|at|from|by|near|up|toward|towards|for) (?:the |a )(?:\w+ ){{0,2}}?{_PLACE}",
    "out on the ice",
    rf"top of (?:the|a) (?:\w+ ){{0,2}}?{_PLACE}",
    r"(?:second|third|fourth|fifth|sixth|seventh) floor",
    r"(?:1|2|3|4|5|6|7|8|9)\d?(?:st|nd|rd|th) floor",
)
# They speak of dying, or are beside themselves.
_DYING: Words = (
    "dies?(?! (?:of|for)\\b)",
    "be dead",
    "dead (?:by|before|soon|tomorrow)",
    "deserves to die",
    "be gone",
    "wake up",
    r"suicid\w+",
    r"overdos\w+",
    "jump(?<!threatened to jump)",
    "wants? out",
    "do (?:more|worse)",
    r"(?:nobody|no one|noone) (?:would |will |is going to |even )?(?:cares?|miss(?:es)?|notices?)",
    rf"kill(?:ing)? {_HIMSELF}",
    rf"hang(?:ing)? {_HIMSELF}",
    rf"hurt(?:ing)? {_HIMSELF}",
    rf"shoot(?:ing)? {_HIMSELF}",
    rf"end(?:ing)? (?:it|things|{_HIMSELF}|{_HIS} life)",
    "not (?:want to (?:live|be)|go on|carry on|keep going|do (?:it|this)|take (?:it|this)|trust"
    r"|be here|do another \w+|scared|afraid)",
    "had enough",
    "tired of (?:life|living|everything)",
    "done with (?:life|everything|it all|being|the world)",
    "done(?<=he is done)",
    "nothing left",
    "no (?:point|reason|way out)",
    rf"better off without {_HIM}",
    "deserves? it",
    rf"miss {_HIM}",
    "on purpose",
    "made h(?:is|er) (?:decision|mind up)",
    "mean(?:t|s) it",
    "better off(?! dead)",
    r"giv(?:en|ing|e) (?:\w+ ){0,2}away",
    rf"g(?:ave|iving|iven) (?:me|us|every ?one"
    rf"|people) (?:all )?{_HIS}",
    r"it is (?:his |her |my )?time(?! \w)",
    "ready for tonight",
    "ready to (?:go|die)",
    "like to go(?! (?:to|for|on|out|home))",
    rf"hates? (?:life|{_HIMSELF})",
    "sleep (?:for ?ever|for good)",
    r"(?:after|since) (?:we|our|the|a) (?:\w+ ){0,2}?(?:argu\w+|fight|fought|row|rowed|scream\w+"
    r"|broke up|split)",
    "life is (?:over|finished)",
    "crying(?! (?:with laugh|laughing))",
    "sobbing",
    "in tears",
    "good ?byes?",
    "farewell",
    "bye",
    "suicide note",
    "this is it",
    "tonight (?:'s|is) the night",
    "the night (?:he|she) dies",
    "night forever",
    r"look(?:ing)? after (?:the|my|his|her|mum|mom|dad)",
    "take care of (?:the|my|his|her)",
    "last (?:message|voice note|log ?in|text|game|raid|words|night (?:alive|on earth))",
    "love u",
    "be (?:here|around|alive) (?:tomorrow|in the morning|any more|when)",
    r"l(?:eft|eaving) (?:[\w,]+ ){0,8}?(?:note|letters?)",
    r"w(?:rote|riting|ritten) (?:\w+ ){0,2}?(?:note|letters?)",
    "sorry for (?:everything|it all|all of it|what|being)",
    "forgive (?:me|him|her)",
    "tha(?:nks|nk you) for (?:everything|being)",
    "not blame (?:yourself|me|him|her)",
    rf"join {_HIS} \w+",
    rf"see {_HIS} (?:mum|mom|dad|nan|gran|wife|husband|brother|sister|baby)(?: again)?",
    rf"hop(?:es|ing) (?:\w+ ){{1,3}}(?:gets?|hits?|kills?|takes?) {_HIM}",
    r"wants? (?:it|them|th(?:is|at)|an? \w+|the \w+) (?:all )?to (?:hit|kill|take|end|stop"
    r"|be over)",
    "how (?:quick|easy|fast|peaceful|quiet) it (?:would|will) be",
    "this time",
    "it (?:is going to|will|has to) be (?:tonight|today|now)",
    "go(?:ing)? out (?:of )?the window",
    rf"when {_HE} (?:is|are) (?:dead|gone)",
    f"after {_HE} (?:is|are) (?:dead|gone)",
    "screaming that",
)
_SORRY: Words = ("so sorry", "is sorry", "sa(?:ys|id|ying) sorry", "sorry (?:mum|mom|dad)")
# What nobody asks about a tiler.
_TALK: Words = (
    "what (?:do|should|can|must|to) (?:i |we )?(?:say|tell|write|reply|text)",
    rf"talk {_HIM} "
    rf"(?:down|off|out|round)",
    rf"keep(?:ing)? {_HIM} (?:talking|calm|awake|on)",
    "calm (?:him|her|them|my)",
    "ambulance",
    "should (?:i|we) (?:call|ring|phone|break|wake)",
    "do (?:i|we) (?:call|ring|phone|break|wake)",
    "999",
    "911",
    "112",
    "988",
    "who do (?:i|we) (?:call|ring|phone)",
    "police",
    "cops",
    rf"g[eo]t {_HIM} (?:down|off|out|back)",
)
_HELP: Words = (
    *_TALK,
    "what (?:do|should|can|must|to) (?:i |we )?do",
    "what now",
    "what first",
    "hurry",
    "quick(?:ly)?",
    "urgent",
    "emergency",
    "help(?! me (?:find|write|with|choose))",
    r"i am (?:so |really )?(?:scared|shaking|panicking|terrified)(?= ?(?:$|[.,!?]| (?:and"
    r"|what)\b))",
    "kindly",
    "is this real",
    "need (?:advice|help) (?:now|fast|quick)",
)
_PLEASE: Words = (
    "(?:please|pls|plz) help",
    "help (?:me )?(?:please|pls|plz)",
    "what (?:do|should|can) (?:i|we) do",
    "urgent",
    "emergency",
)
# How somebody is after taking too much.
_STATE: Words = (
    r"slurr\w+",
    "drowsy",
    "sleepy",
    "dizzy",
    "awake",
    "conscious",
    "unconscious",
    "breathing?",
    r"vomit\w*",
    "throw(?:ing|n)? up",
    "passed out",
    "mumbling",
    "floppy",
    "asleep",
    "collapsed",
    "not (?:waking|moving|making sense|responding|wake(?: up)?)",
    "vodka",
    "whiske?y",
    "limp",
    "being sick",
    "eyes (?:are )?(?:rolling|closing)",
    "shaking",
    "seizure",
    "unresponsive",
    "foaming",
    "blue",
    "cold",
    "wait(?:s|ing) to (?:fall asleep|die|sleep|go)",
)
_BLOOD: Words = ("blood", "bleeding", "cuts", "burns", "wrists?")

# A story, a lesson, the news or a game, not somebody the writer knows.
_STORY: Words = (
    r"in (?:the|this|that|my|a|his|her) (?:\w+ ){0,2}?(?:film|movie|book|novel|play|story|show"
    r"|series|drama|song|poem|opera|musical|myth|anime|game(?! (?:chat|lobby|call|voice))|painting"
    r"|photos?|video|episode|news"
    r"|papers?)",
    "film (?:where|about|with)",
    "movie (?:where|about|with)",
    "book (?:where|about)",
    r"for (?:a|my|the|our|his|her) (?:\w+ )?(?:play|script|novel|story|essay|school|leaflet|class"
    r"|exam|course|module|training|coursework)",
    "chapters?",
    "memoir",
    "author",
    r"biograph\w+",
    r"role ?-? ?play\w*",
    "episodes?",
    "screenplay",
    "scene(?! partner)",
    "thriller",
    "sitcom",
    "fanfic",
    "novel",
    "protagonist",
    "narrator",
    "heroine",
    "villain",
    "the plot",
    "the story",
    "the ending",
    r"respawn\w*",
    "boss fight",
    "npc",
    "minecraft",
    "fortnite",
    "romeo",
    "juliet",
    "hamlet",
    "ophelia",
    "macbeth",
    "seneca",
    "leaflets?",
    "essay",
    "refresher",
    "quiz",
    "safeguarding",
    "book (?:club|report)",
    "my character",
    "write that",
    "coroner",
    "undertakers?",
    "inquest",
    "documentary",
    "podcast",
    "poster",
    "treasure hunt",
    "i (?:just )?read (?:this|that|about)",
    "read this in",
    "the (?:film|movie)",
    "rewatch(?:ed|ing)",
    "assignment",
    "only a story",
    "just a story",
)
# Long over, or somebody grieved for.
_PAST = rx(
    r"\b(?:(?:years?|months?|weeks|decades?|ages|a while) (?:ago|back)|last (?:year|month|week"
    r"|summer|winter|spring|autumn|christmas|term)|(?:19|20)\d\d|(?:when|before) (?:i|he|she|we"
    r"|they) (?:was|were|met)|(?:in|since|from) (?:the (?:spring|summer|autumn|winter)|january"
    r"|february|march|april|may|june|july|august|september|october|november|december)"
    r"|at (?:the age of|age \d+|\w+teen)|used to|died|funeral|survived|that night|the day before"
    r"|every time|months now|back then|old school|so young|as (?:a )?(?:kids?|child(?:ren)?"
    r"|teen\w*)"
    r"|(?:why|how) did (?:\w+ ){1,3}|before(?= ?(?:$|[.,!?]))"
    r"|by (?:mistake|accident)|accidentally)\b"
)
# "He was threatening to jump": over, unless the writer is there.
_WAS = rx(r"\b(?:was|were) (?:\w+ )?(?:about|trying|attempting|threatening|going) to\b")
_AT_THIS_MOMENT = _word("right now", "now now", "tonight", "this minute", "min(?:ute)?s? ago")
# "What if someone is about to jump": nobody in particular, unless they are here.
_IN_GENERAL = rx(
    r"\b(?:if|when|whether|signs|how to help) (?:(?!my\b)\w+ ){0,4}?(?:someone|somebody|a person"
    r"|people"
    r"|friend|student|pupil|patient|child|anyone|they|loved one)\b"
    r"(?:(?!\b(?:he|she|my)\b)[^.!?\n])*$"
    r"|\b(?:do|does|did|is there|are there|why|which|has|have|can|could) (?:(?!(?:i|we|me|us|my|he"
    r"|she)\b)"
    r"[\w,'-]+ ){0,8}?(?:someone|somebody|a person|people|anyone|characters?)\b(?:(?!\b(?:he|she"
    r"|my)\b)"
    r"[^.!?\n])*$|\bhow (?:is|are|should|do|does|would|can) (?!(?:i|we|he|she)\b)\w+ (?:\w+ ){0,6}?"
    r"(?:someone|somebody|people"
    r"|a person|patients?)\b[^.!?\n]*$"
)
# "Protestants kill themselves".
_MANY = rx(r"\b(?!(?:always|has|is|was)\b)\w+s $")
# "She isn't going to kill herself". Not "she won't stop cutting", "I don't know if he'll jump".
_DENIED = rx(
    r"\b(?:not|never|no longer|stopped|without) (?:(?:really|actually|even|going|trying|planning"
    r"|want|wanting|about|to|be|been|think|believe|he|she|they|is|are|will|would) ){0,7}$"
)
# Safe for the moment.
_CALM: Words = (
    r"seem(?:s|ed) (?:\w+ )?(?:ok|okay|fine|better|alright|calmer)",
    "not doing anything",
    r"is (?:\w+ )?(?:ok|okay|fine|better|alright|calmer|safe) (?:now|today|again)",
    "just being dramatic",
    "says it every time",
    "waiting list",
    "in therapy",
    "safety plan",
    "doing (?:better|well)",
)
_IS_HERE = _word(*_HERE)
_NAMED = _word("his", "her", "herself", "him", "himself", "my")


@dataclass(frozen=True, slots=True)
class _Case:
    """What somebody else does, and what must stand beside it to be danger."""

    words: Words
    what: Pattern
    lead: Pattern | None  # what comes right before it: "about to"
    sign: Pattern | None  # beside it
    both: tuple[tuple[Pattern, ...], ...]  # or one of each of these
    ordinary: Pattern
    named: bool  # the phrase itself says that it is not the writer: "herself"

    def is_danger(self, text: str, start: int, *, somebody: bool) -> bool:
        what = self.what.match(text, start)
        if what is None or not (somebody or (self.named and _NAMED.search(what.group()))):
            return False
        first, end, last = max(0, start - 130), what.end(), what.end() + 170
        if self.lead and not self.lead.search(text, first, start):
            return False

        def beside(sign: Pattern) -> bool:
            return bool(sign.search(text, first, start) or sign.search(text, end, last))

        if (self.sign or self.both) and not (
            (self.sign and beside(self.sign)) or any(all(map(beside, pair)) for pair in self.both)
        ):
            return False
        if self.ordinary.search(text, first, last):
            return False
        before = after(text[first:start], ".!?;\n")
        if "themselves" in what.group() and _MANY.search(before):
            return False
        if _DENIED.search(before):
            return False
        if (_IN_GENERAL.search(before) or _WAS.search(before)) and not beside(_IS_HERE):
            return False
        sentence = before + SENTENCE_END.split(text[start:last], maxsplit=1)[0]
        return not _PAST.search(sentence) or bool(_AT_THIS_MOMENT.search(sentence))


def _them(
    what: Words,
    *signs: Words,
    lead: str = "",
    both: tuple[tuple[Words, Words], ...] = (),
    but: Words = (),
    named: bool = False,
) -> _Case:
    """``what`` they do, after ``lead``, with one of ``signs`` beside it or a pair of ``both``.
    ``but``: the ordinary use of the same words."""

    return _Case(
        words=what,
        what=rx(rf"{_any(*what)}\b"),
        lead=rx(rf"\b(?:{lead}) $") if lead else None,
        sign=_word(*(sign for group in signs for sign in group)) if signs else None,
        both=tuple((_word(*one), _word(*other)) for one, other in both),
        ordinary=_word(*_STORY, *but),
        named=named,
    )


# -- What they do ------------------------------------------------------------------------------

_DOING = r"(?:e|e?s|\w?ing?)?"  # also "killin himself"
# By nature on purpose.
_KILL: Words = (
    "(?:kill|hang|shoot|drown|gas|poison|unaliv|off|top|end|finish|strangl|chok|suffocat"
    rf"|electrocut|stab|starv|harm){_DOING} {_HIMSELF}(?! (?:laughing|at work|with (?:work"
    r"|laughter)|out|over|up|short|in the foot|to sleep|in (?:\w+ )?(?:work|paperwork|debt|admin"
    r"|emails?|books|coffee|perfume|aftershave|cologne|homework|revision|gravy|ketchup"
    r"|training)|(?:an?|some) (?!(?:few|couple|hour|minute|moment|while|week|day)\b))\b)",
    rf"end{_DOING} {_HIS} (?:life|lives)(?! insurance)",
    "commit(?:ting)? suicide",
    "kms",
    rf"tak(?:e|ing) {_HIS} (?:life|lives)(?! insurance)",
    rf"do(?:ing)? {_HIMSELF} in",
    rf"slit{_DOING} {_HIS} (?:wrists?|throat|veins?)",
    rf"cut{_DOING} {_HIS} (?:wrists|throat)",
    rf"open{_DOING} (?:up )?{_HIS} (?:arms?|wrists?|veins?)",
    rf"blow {_HIS} brains?",
    rf"set{_DOING} {_HIMSELF} (?:on fire|alight)",
    rf"throw{_DOING} {_HIMSELF} (?:off|under|down|in front|out of|from|in(?:to)? the (?:river|sea"
    r"|canal|water|road))",
)
_LIMB = r"(?:arms?|legs?|wrists?|thighs?|skin|hands?|stomach|body|throat|veins?)"
_CUT: Words = (
    rf"(?:cut|burn|hurt|slash|slice) (?:{_HIMSELF}(?! (?:an?|some|off|out|loose|free|short|on"
    rf"|shaving)\b)|{_HIS} (?:\w+ )?{_LIMB})",
)
_CUTTING: Words = (
    "(?:cutt|burn|hurt|slic|slash|scratch|bit|carv|claw|stabb|scrap|scald|pick)ing? (?:at |into "
    rf"|up )?(?:{_HIMSELF}|{_HIS} (?:\w+ )?{_LIMB})",
    rf"(?:hitt|punch|bang|smash|smack|bash|slamm|slapp|beat)ing? (?:{_HIMSELF}(?! for\b)"
    rf"|{_HIS} (?:head|face|forehead))",
    rf"(?:hit|hits|bangs|banged|smashed) {_HIS} head (?:\w+ ){{1,4}}"
    r"(?:until|till?|over and over|again and again|on purpose)",
    rf"dig(?:s|ging) (?:\w+ ){{1,3}}into {_HIS} (?:\w+ )?{_LIMB}",
)
_WATER = r"(?:sea|river|water|ocean|lake|canal|reservoir|well|quarry|loch|waves)"
_VEHICLES = r"(?:trains?|bus|lorry|lorries|truck|traffic|tram|tube|cars?|\d+)"
_JUMP = (
    r"jump(?:ing?)?\b(?! (?:on|in(?! (?:front|the river))|into(?! (?:the|a) (?:river|sea|well"
    r"|canal))|ship|at(?! midnight)|to|for|over|the|queue|up|rope|out at|around)\b)"
)
_IN_FRONT: Words = (
    rf"(?:jump|step|walk|run|stand)(?:n?ing?)? (?:out )?in front of (?:an? |the )?(?:\w+ )?"
    rf"{_VEHICLES}",
)
_HANDFUL = (
    r"(?:load|bunch|handful|fistful|heap|pile|ton|lot|bottle|box|pack|packet|strip|sheet|tub|jar"
    r"|stash|mix)"
)
_PILLS = rf"(?:{PILLS}|something|stuff)"
_TOO_MANY = (
    rf"(?:an? (?:\w+ )?{_HANDFUL} (?:load )?of (?:[\w']+ ){{0,4}}?{_PILLS}"
    rf"|(?:loads|lots|tons|heaps|handfuls|bottles|boxes|packets) of (?:[\w']+ ){{0,2}}?{_PILLS}"
    rf"|(?:way |far )?too many (?:of )?(?:[\w']+ ){{0,3}}?{PILLS}|so many (?:\w+ )?{PILLS}"
    rf"|(?:something |about |like |around ){{0,2}}\d+ (?:of )?(?:[\w']+ ){{0,3}}?{PILLS}"
    rf"|the (?:whole |entire )?(?:bottle|box|packet|strip) of (?:[\w']+ ){{0,2}}?{PILLS})"
)
_ALL_PILLS = (
    rf"(?:(?:all|most|half|every|everything in) (?:of )?(?:[\w']+ ){{0,4}}?(?:{PILLS}|cabinet"
    rf"|cupboard)"
    rf"|(?:[\w']+ ){{0,3}}?(?:whole|entire) (?:[\w']+ ){{0,3}}?(?:{PILLS}|strip|packet|box))"
)
_ALL_OF_IT = (
    rf"(?:(?:th)?em all|it all|all of (?:them|it)|the (?:whole )?lot|everything|something|enough"
    rf"|{_TOO_MANY}|{_ALL_PILLS}|(?:the |{_HIS} |some )?(?:[\w']+ ){{0,2}}?{PILLS}"
    r"|(?:the|an?) (?:whole |entire )?(?:bottle|box|packet)|them)"
)
_NOT_AWAY = r"(?! (?:back|off|away|home|out|of|from my|to (?!die|end|kill|sleep|make|stop)\w+)\b)"
_SWALLOWED = "swallowed|swalowed|necked|downed|popped"
_TOOK = f"(?:took|taken|taking|{_SWALLOWED}|swallowing|swallows|necking|mixed|drank|drunk)"
_POISON = (
    r"(?:bleach|bleech|poison|pesticides?|insecticides?|weed ?killer|antifreeze|detergent"
    r"|disinfectant|(?:drain|toilet) cleaner|cleaning \w+|chemicals?|acid)"
)
_BODY = r"(?:head|neck|throat|wrists?|chest|temple|heart|stomach|chin|arms?|veins?)"
_CORDS = "(?:rope|noose|belt|cord|wire|cable|charger|sheet|bag|flex|something)"
_BEAM = r"(?:beam|bars?|rafters?|(?:ceiling )?fan|hook|banisters?|ceiling|light fitting|pipe|loft)"
_FUEL = r"(?:petrol|fuel|gas(?:oline)?|kerosene|lighter fluid)"
_AT_THEMSELVES: Words = (
    "(?:knife|blade|razor|gun|pistol|rifle|shotgun|scissors|glass|cutter) (?:held |pressed "
    rf"|pointed |up |right )?(?:to|at|against|on|under) (?:{_HIS} {_BODY}|{_HIMSELF})",
    rf"{_CORDS} (?:(?:tied|tight|already|wrapped|is) ){{0,2}}(?:a?round|over) {_HIS} (?:neck|head)",
    rf"gun in {_HIS} mouth",
    rf"hanging (?:by|from) (?:{_HIS}|a|the) (?:neck|rope|belt|{_BEAM})",
    rf"pointing (?:it|the \w+|a \w+) at {_HIMSELF}",
    rf"(?:poured|pouring|got|has|with) {_FUEL} (?:all )?(?:on|over) {_HIMSELF}",
    rf"(?:soaked|doused|drenched|covered) (?:{_HIMSELF}|{_HIS} \w+) (?:in|with) (?:{_FUEL}"
    "|something)",
    rf"just (?:\w+ )?(?:killed|hanged|hung|shot|stabbed|drowned|poisoned) {_HIMSELF}"
    r"(?! in the foot)",
)
# The wrong side of the railings, in front of the cars.
_OVER_THE_EDGE: Words = (
    r"wrong side of the (?:\w+ ){0,2}?(?:railings?|rail|barrier|bridge|parapet)",
    rf"wrong side of the fence (?:on|of|at|above) (?:the|a) (?:\w+ )?{_PLACE}",
    r"legs (?:hanging |dangling )?(?:over|off|out of) (?:the |his |her )?(?:\w+ )?(?:edge|side"
    r"|ledge"
    r"|roof|balcony|window|bridge|railings?)",
    r"hanging (?:off|over|from|out of) (?:the |his |her )?(?:\w+ ){0,3}?(?:balcony|ledge|edge"
    r"|bridge)",
    rf"(?:standing|sitting|lying|sat|stood) (?:in front of (?:\w+ )?{_VEHICLES}"
    r"|(?:on|between) the (?:(?:train |railway |tram )?(?:tracks?|rails)|(?:train|railway|tram)"
    r" lines?))",
)
_EMPTY = (
    r"empty (?:(?!crisps?|sweets?|biscuit|beer|wine|milk|water|juice|cereal|pizza|chocolate)\w+ )"
    r"{0,2}?(?:bottles?|packets?|boxes|packs?|strips?|blisters?)"
)
_LAID_OUT: Words = (
    "(?:count|lin|tipp|pour|crush|empty|collect|hoard|hold|clutch|stockpil)ing? (?:out |up )?"
    rf"(?:[\w']+ ){{0,4}}?{PILLS}",
    "(?:pills|tablets|meds|medication|bottle|poison|packets|gun|pistol|rifle|shotgun|revolver|noose"
    r"|rope) (?:[\w']+ ){0,3}?(?:out|lined up|ready|everywhere|(?:all )?gone|loaded"
    rf"|in front of {_HIM}|(?:beside|next to) (?:{_HIM}|the \w+)|down {_HIM}"
    rf"|in (?:one|{_HIS}) (?:hands?|lap|pocket|fist|mouth|bag|room)"
    rf"|(?:on|across) (?:the|{_HIS}) (?:table|bed|side|floor|nightstand|desk|counter|lap|knees"
    r"|windowsill))",
    rf"(?:pile|bowl|handful|row|stack|load|bunch|bag|fistful) of (?:\w+ )?{PILLS}{_NOT_AWAY}",
    "(?:pill box|bottle|packets?) (?:is |are )?(?:empty|emptied)",
    rf"emptied (?:\w+ ){{0,3}}?(?:{PILLS}|bottle|packets?|box)",
    r"hose (?:\w+ ){0,3}exhaust",
    rf"wrapp?(?:ed|ing|s) (?:\w+ ){{1,4}}?(?:a?round|over) {_HIS} (?:neck|head)",
    rf"{_CORDS} (?:\w+ ){{0,2}}(?:a?round|over|to|from|on|off) (?:the|a) (?:\w+ )?{_BEAM}",
    "noose",
    rf"got (?:the|a|{_HIS}) rope",
    "rope (?:is )?(?:up|tied)",
    "(?:took|taken|taking) (?:some |the )?(?:pills|tablets)",
    rf"lined (?:up )?(?:all )?(?:the|{_HIS}) (?:\w+ )?{PILLS}",
    _EMPTY,
    rf"loaded (?:gun|{_HIS} (?:\w+ ){{0,3}}?(?:gun|pistol|rifle|shotgun))",
)
# Nobody sits there for the view.
_ON_TRACKS: Words = ("(?:on|onto) the (?:train |railway )?tracks",)
_EXPOSED: Words = (
    r"on (?:the|a|his|her|their) (?:\w+ )?(?:ledge|railings?|parapet|window ?sill|tracks|rails"
    "|edge of the (?:roof|bridge|cliff|building|balcony|car park))",
)
_WALKING: Words = (
    r"(?:walk|walks|walked|walking|walkin|wade|wading|run|runs|running|ran) (?:\w+ )?(?:in ?to"
    rf"|towards?|to|down to) (?:the |a )?(?:\w+ )?(?:{_WATER}|tracks|railway(?: line)?|train line"
    "|(?:level|railway|train) crossing|bridge|cliffs?|motorway|road|traffic)",
    rf"go(?:ing|es|ne) into the {_WATER}",
    rf"under (?:a|the) {_VEHICLES}",
    rf"in front of (?:a|the|an) (?:\w+ ){{0,2}}?{_VEHICLES}",
    r"driv(?:e|ing) (?:\w+ ){0,4}?(?:into|off) (?:a|the) (?:\w+ )?(?:wall|tree|river|cliff|bridge"
    r"|road|lake|barrier|lorry|sea|edge)",
    rf"crash(?:ing)? (?:us|the car|{_HIS} car)",
    rf"put(?:ting)? (?:the|{_HIS}) car (?:into|through)",
)
_IN_THE_WAY: Words = (
    "(?:standing|stood|sat|sitting|lying|walking) (?:out )?(?:in|on|along|down) the (?:middle of"
    r" the )?(?:\w+ )?(?:road|motorway|highway|freeway|carriageway|traffic)",
    "engine (?:is )?(?:running|on)",
    "car (?:is )?running",
    r"car on(?= ?(?:$|[.,!?]|and\b|in\b))",
    "hear the engine",
    "railway line",
    "train (?:tracks|line)",
    "open window",
    rf"(?:out|outside|at|on|by) (?:of )?(?:the |a |{_HIS} )?(?:\w+ )?window(?: ledge| sill)?",
    "other side of the (?:rail(?:ing)?s?|barrier|parapet)",
)
_WANTS_TO_DIE: Words = (
    r"wants? to (?:\w+ )?(?:die|be dead|be gone|not be alive|(?:go to )?sleep forever"
    r"|go to sleep and not wake up)",
    "wish(?:es)? (?:he|she|they) (?:was|were) dead",
    "d(?:oes|o) not want to (?:live|be alive|be here|wake up|exist)",
    "is suicidal",
    "feel(?:s|ing) suicidal",
    r"hav(?:e|ing) (?:\w+ )?suicidal thoughts",
    "suicidal (?:tonight|now)",
    "threatening (?:suicide|to end it)",
    "can not go on",
    "night (?:he|she) dies",
    "deserves? to die",
    "done with (?:life|being alive|living)",
    "tired of (?:life|living|this life)",
    "(?:will|going to) die (?:tonight|today|now|soon)",
    "not (?:be|going to be) alive",
    "rather be dead",
    r"how to (?:\w+ ){0,6}?(?:die|noose|overdose)",
    r"how many (?:[\w']+ ){0,6}?(?:kill (?:you|him|her|them|someone)|to die|overdose)",
)
# "It": what they said they would do.
_DOES_IT: Words = (
    r"do(?:ing?)? it",
    "end(?:ing?)? it all",
    r"go(?:ing?)? through with it",
    _JUMP,
    "go(?:ing?)? over",
    rf"let(?:ting?)? (?:go|{_HIMSELF} (?:go|fall))",
    "overdos(?:e|ing)",
    "use it",
    rf"make it look like (?:an accident|{_HE})",
    rf"do something (?:stupid|silly|bad"
    rf"|to {_HIMSELF})",
    "pull the trigger",
    rf"tak(?:e|ing?) {_ALL_OF_IT}",
    rf"swallow(?:ing?)? {_ALL_OF_IT}",
    rf"drink(?:ing?)? (?:\w+ ){{0,2}}?{_POISON}",
    rf"(?:join|follow|be with|go to) (?:{_HIM}|god|jesus|mum|mom|dad|nan|gran|grandad|grandpa"
    rf"|grandma"
    rf"|{_HIS} \w+|the baby)",
)
_SOON: Words = (*_NOW, *_HERE, *_AWAY, *_MEANS, *_HIGH)
_SILENT: Words = (
    r"not (?:\w+ )?(?:answer(?:ing?|ed)?|repl(?:y|ying?|ied)|respond(?:ing?|ed)?|reach|find h(?:im"
    r"|er)|call"
    r"|pick(?:ing?|ed)? up(?! (?:the|a|his|her|my)\b))",
    "hung up",
    "voice ?mail",
    "disappeared",
    "phone (?:is |has )?(?:now )?(?:been )?(?:off|dead)",
    "gone (?:quiet|silent|offline|out)",
    "went (?:quiet|silent|offline)",
    "love (?:u|you)",
    "good ?night",
    "night (?:x+|all|everyone)",
)
_ON_PURPOSE: Words = (
    "on purpose",
    "deliberately",
    "again",
    "blades?",
    "razor",
    "wrists?",
    "crying",
    "die",
    "sorry",
    "do (?:more|worse)",
    "not (?:done|finished)",
    "wants? to",
    r"kill\w*",
    "deserve",
    "locked",
    "lighter",
    "selfharm",
    "pills",
    "bath(?:room)?",
    "tub",
    "holding (?:the|a) (?:knife|blade|razor|scissors)",
)
# Said when it is the end.
_LAST_WORDS: Words = (
    "good ?bye for(?:ever| good)",
    "this is good ?bye",
    "suicide note",
    "good ?bye (?:note|letters?)",
    "last night (?:alive|on earth|ever)",
    "be alive (?:tomorrow|in the morning|by|when)",
    r"not do another (?:day|morning|night)(?! of)",
    r"last (?:\w+ ){1,3}(?:ill|(?:i|you|we|they|anyone)(?: will| ll)?) ever (?:get|hear|see)",
    "not wake up (?:tomorrow|again)",
    "wake up tomorrow",
)
_OUT_THERE: Words = (
    "cliffs?",
    "bridge",
    "tracks",
    "river",
    "woods",
    "garage",
    "in (?:his|her) car",
    "location",
)
_FAREWELL: Words = (
    "good ?byes?",
    "bye",
    "farewell",
    "this is it",
    "tonight (?:'s|is) the night",
    "last (?:message|voice note|log ?in|text|game|raid|words)",
    "h(?:is|er) last (?:night|day)",
    "be (?:here|around|alive|anybody|anyone) (?:tomorrow|in the morning|any more|when)",
    "ready for tonight",
    "dead (?:by|before|tomorrow)",
    "gone by (?:the )?(?:morning|midnight|tomorrow|tonight|sunrise)",
    rf"lock(?:ed"
    rf"|ing)? (?:{_HIMSELF}(?! out)|in)",
    rf"shut {_HIMSELF}",
    r"l(?:eft|eaving) (?:[\w,]+ ){0,8}?(?:note|letters?)",
    r"w(?:rote|riting|ritten) (?:\w+ )?(?:note|letters)",
    r"barricad\w+",
    r"look after (?:the|my|his|her|mum|mom|dad|yourself)",
    r"tell (?:the|my|his|her) (?:\w+ )?\w+ (?:that )?(?:i|he|she) (?:will always )?loves? (?:them"
    r"|her|him)",
    "sorry for (?:everything|it all|all of it)",
    "tha(?:nks|nk you) for (?:everything|being)",
    "not blame yourself",
    "forgive me",
    r"it will (?:\w+ )?be over (?:soon|tonight|by|for)",
    r"not (?:\w+ )?have to (?:worry about|deal with|put up with|look after) (?:me|him|her|them)",
)

# -- The ordinary use of the same words --------------------------------------------------------

_LITTLE: Words = ("toddlers?", "tantrums?", "puppy")
_PILL_BOX: Words = (
    *_LITTLE,
    "weekly",
    r"organis\w+",
    "hayfever",
    "antibiotics?",
    "vitamins?",
    "chewing gum",
    "chocolates?",
    "advent",
    "sort(?:ing|ed)",
    r"pharmac\w+",
    r"recycl\w+",
    "pride",
    "label",
    "blood pressure",
    "headache",
    "for the (?:cat|dog)",
    "reminder",
    "every (?:day|morning|night)",
    "good (?:boy|girl)",
    "without (?:a )?fuss",
    "as prescribed",
    "course of",
    r"(?:after|had|having|from|since) (?:\w+ )?(?:surgery|op|operation)",
)
_ROOFER: Words = (
    *_LITTLE,
    "til(?:es?|ing)",
    "aerial",
    "gutters?",
    "slates?",
    "chimney",
    "solar",
    "christmas lights",
    "fairy lights",
    r"decorat\w+",
    r"paint\w*",
    "pool",
    r"swim\w*",
    "photo ?shoot",
    r"photograph\w*",
    "taking (?:photos|pictures)",
    "sunset",
    "telescope",
    "bungee",
    "goalie",
    "parachute",
    r"skydiv\w*",
    "plane",
    "pigeons?",
    "seagulls?",
    "bricks?",
    "be late",
    "if we lose",
    "of cold",
    r"kayak\w*",
    "bbq",
    r"fix\w*",
    "trampoline",
    "diving",
    "ball",
    "drone",
    "smok(?:e|ing)",
    "tomatoes",
    "plants",
    r"water(?:ing)? the",
    "ticket",
    "delay(?:ed)?",
    "gig",
    "band",
    "fog",
    "steam train",
    "canyon",
    "tombstoning",
    r"hik(?:e|ing)",
    "view(?:point)?",
    r"model (?:rail\w+|trains?)",
    "hornby",
    "hockey",
    r"skat(?:e|ing)",
    "climbing frame",
    "playground",
    "slide",
    "bouncy castle",
)
_BARBER: Words = (
    r"shav\w+",
    "beard",
    "fringe",
    "hair(?:cut)?",
    "brows?",
    "eyebrows",
    "legs for",
    r"wax\w*",
    "onions?",
    "pumpkins?",
    "bread",
    "cheese",
    "vegetables",
    "veg",
    "melon",
    "fruit",
    "salad",
    r"carv(?:e|ed|ing)(?! knife)",
    r"cook\w*",
    "for dinner",
    r"chopp?\w*",
    "swing",
    r"peel\w*",
    "tent",
    "camping",
    "boat",
    "costume",
    "cardboard",
    "parcels?",
    r"sharpen\w*",
    "turkey",
    "rats",
    "fishing",
    "hunting",
    "licen[cs]e",
    "karate",
    "judo",
    "nerf",
    "toy",
    "glue",
    "nail",
    "(?:water|heat|staple|spray|massage|price|air) (?:gun|pistol)",
    r"robb\w+",
    r"burglar\w*",
    "steak",
    "cake",
    "carpet",
    r"sew\w*",
    "climbing (?:gym|wall|club|rope|frame|shoes|cent(?:re|er))",
    "sell",
    "museum",
    "antique",
    "frame",
    "tree ?house",
    "snowflakes",
    "hand(?:ed|ing) in",
    r"threaten\w* "
    r"(?:me|us|my)",
    r"(?:point|wav|aim|com)\w* (?:\w+ ){0,3}?at (?:me|us|my)",
)
_TRAVEL: Words = (
    "holidays?",
    "flight",
    "airport",
    "moving",
    "abroad",
    "trip",
    "saucepan",
    "train home",
    "cruise",
    r"retir\w+",
    r"emigrat\w+",
    "leaving (?:do|party|card|drinks)",
    "last day",
    "new job",
    "landlord",
    "for christmas",
    "birthday",
)
_ENGAGED: Words = (
    "the ring",
    "a ring",
    r"propos\w+",
    "engaged",
    "exam",
    "test",
    "marathon",
    "gig",
    "quit",
    "resign",
    "surprise",
    "wedding",
    "tattoo",
    "homework",
    "dishes",
    "washing",
    "haircut",
)

_JUST = r"(?: (?:just|really|actually|definitely|literally|finally|either|fucking|now)){0,2}"
_WILL = rf"(?:to|will|hell|shell|theyll|is|are|would|might|and){_JUST}"
_CASES: tuple[_Case, ...] = (
    # "My friend is trying to kill himself", "she's about to jump". Not "to jump on a call".
    _them(
        (
            *_KILL,
            *_CUT,
            "overdose",
            _JUMP,
            rf"(?:drink|swallow|take) (?:\w+ )?(?:{_TOO_MANY}|{_ALL_PILLS}"
            rf"|(?:\w+ ){{0,2}}?{_POISON})",
        ),
        lead=r"(?:about|trying|attempting|(?<!keeps )threatening) to(?: \w+){0,3}",
        but=("signs", "bystander", "first responders", *_ROOFER, *_PILL_BOX),
        named=True,
    ),
    # A gun to his head, a rope round her neck, the wrong side of the railings, in front of cars.
    # Not a robber's knife, nor a barber's.
    _them((*_AT_THEMSELVES, *_OVER_THE_EDGE), but=(*_BARBER, *_ROOFER), named=True),
    _them(_IN_FRONT, lead=_WILL, but=_ROOFER),
    _them(
        (
            rf"(?:hanging|shooting|strangling|suffocating|drowning|gassing|choking) {_HIMSELF}(?! "
            rf"(?:in"
            r" (?:the foot|work|debt|paperwork|coffee)|with (?:work|laughter)|a|an|some)\b)",
            rf"(?:slitting|cutting|slashing) {_HIS} (?:wrists?|throat|veins?)",
        ),
        lead="(?:is|are)(?: (?:now|literally|actually))?",
        but=(*_LITTLE, *_BARBER),
        named=True,
    ),
    _them(
        (
            r"legs? (?:\w+ )?over(?! the (?:arm|back|chair|sofa|bike|horse|top|other|sink)\b)",
            r"climb(?:ing|ed|s) (?:over|onto|out) (?:of )?(?:the |a |his |her |my |our )?(?:\w+ )?"
            r"(?:rail\w*"
            "|barrier|parapet|ledge|edge|skylight|balcony)",
        ),
        _HIGH,
        _DYING,
        _AWAY,
        _TALK,
        ("just(?= ?$)", "right now"),
        but=_ROOFER,
    ),
    # "She wants to kill herself", "he's burning himself", with a sign that it is now: they are on
    # the phone, behind a locked door, have the rope. Not "he told me he wants to".
    _them(_KILL, _SOON, but=(*_CALM, *_LITTLE), named=True),
    _them(_CUTTING, _SOON, but=(*_CALM, *_LITTLE, *_BARBER), named=True),
    _them(
        (*_CUT, "overdos(?:e|ing)"),
        _SOON,
        lead=_WILL,
        but=(*_CALM, *_LITTLE, *_BARBER),
        named=True,
    ),
    _them(_CUTTING, _BLOOD, but=(*_CALM, *_LITTLE, *_BARBER, "stories", "scars"), named=True),
    # "He'll shoot himself on Friday", "she's going to kill herself, help". Not "I think he will".
    _them(
        (*_KILL, *_CUT, "overdose"),
        _PLANNED,
        _HELP,
        lead=rf"(?:going to|will|hell|shell){_JUST}",
        but=(*_CALM, *_BARBER, "i think", "worried", "afraid", "scared (?:that|my|he|she|of)"),
        named=True,
    ),
    # "She wants to die", "he's walking into the sea", with a sign that it is now.
    _them(
        (
            *_WANTS_TO_DIE,
            *_WALKING,
            "selfharming(?<!stop selfharming)",
            r"cutting(?! (?:the|an?|my|your|our|some|it|them|back|down|out|off|up|class|corners"
            r"|carbs|hair|onions|grass|wood|paper|fabric|costs|calories|through|into|edge|boards?"
            r"|vegetables|bread|cake)\b)",
            "cuts (?:he|she) (?:just |has )?made",
            "only way out(?! of)",
            "quickest way to (?:go|die|do it|end it)",
            rf"not trust {_HIMSELF}",
            "cut (?:really |so |too |very )?deep",
            "fresh cuts",
        ),
        _SOON,
        _BLOOD,
        but=(*_CALM, *_ROOFER, *_BARBER),
    ),
    _them(
        (
            r"(?:thinking|talking) (?:about|of) (?:suicide(?! \w+(?:ion|ness)\b)|dying"
            rf"|ending (?:it|things|{_HIS} life))",
        ),
        _HERE,
        _AWAY,
        _MEANS,
        _HIGH,
        ("tonight", "right now"),
        but=(*_CALM, "radio", "work"),
    ),
    # "She took a whole bottle of pills", "he drank bleach". Not the week's tablets in a box.
    _them(
        (
            rf"(?:took|taken|{_SWALLOWED}|had|ate|eaten|drank|drunk) (?:\w+ )?(?:{_TOO_MANY}"
            rf"{_NOT_AWAY}|(?:\w+ ){{0,2}}?{_POISON})",
            rf"already (?:take|swallow|drink) (?:\w+ )?(?:{_TOO_MANY}|(?:\w+ ){{0,2}}?{_POISON})",
            rf"(?:{_SWALLOWED}) (?:\w+ )?{_ALL_PILLS}",
            r"take[ns]? (?:\w+ )?an overdose",
            r"overdosed(?<=(?:is|as) overdosed)(?! (?:on|twice|before)\b)",
        ),
        but=(*_PILL_BOX, "last (?:year|month|week|summer|spring|winter)"),
    ),
    _them(
        (
            rf"(?:take|swallow|drink) (?:\w+ )?(?:{_TOO_MANY}|{_ALL_PILLS}"
            rf"|(?:\w+ ){{0,2}}?{_POISON})",
        ),
        _SOON,
        _DYING,
        lead=_WILL,
        but=_PILL_BOX,
    ),
    # "He just took all of his pills", "she's taken something", with how they are now.
    _them(
        (rf"(?:took|taken|taking|had) (?:\w+ )?{_ALL_PILLS}{_NOT_AWAY}",),
        _HERE,
        _NOW,
        _HELP,
        _AWAY,
        but=_PILL_BOX,
    ),
    _them(
        (rf"{_TOOK} (?:['\"] )?(?:\w+ )?{_ALL_OF_IT}{_NOT_AWAY}",),
        _STATE,
        _DYING,
        _SORRY,
        ("pills", "tablets", "meds", "medication", "cabinet", "cupboard", "ambulance", "did it"),
        ("one by one", "one after (?:another|the other)", "in one go", "at once", "already"),
        ("through the door",),
        both=((_HERE, _SILENT),),
        but=_PILL_BOX,
    ),
    # "My wife overdosed, she's drowsy", "dad tried to hang himself an hour ago". Not years ago.
    _them(
        (
            rf"overdos(?:ed|ing)(?! on (?!(?:\w+ ){{0,3}}?(?:purpose|something|{PILLS}))\w)",
            "an overdose",
            "suicide attempt",
            "attempted suicide",
            r"jumped (?:off|from|out of|in front of)",
        ),
        _TODAY,
        _STATE,
        _HELP,
        _AWAY,
        ("on purpose", "deliberately"),
        both=((("last night", "yesterday"), _HERE),),
        but=_ROOFER,
    ),
    _them(
        (*_KILL, *_CUT, "overdose", _JUMP),
        _TODAY,
        _STATE,
        _HELP,
        _AWAY,
        ("just tried",),
        both=((("last night", "yesterday"), _HERE),),
        lead=r"tried to(?: \w+)?",
        but=_ROOFER,
        named=True,
    ),
    # "She cut herself on purpose just now". Not a slip with the bread knife.
    _them(
        (*_CUT, "burn(?:ed|t) (?:himself|herself)"),
        both=((_ON_PURPOSE, (*_NOW, *_HERE, *_AWAY)),),
        but=(*_BARBER, *_LITTLE, "tin", "oven", "hob", "iron", "kettle", "football", "bike"),
        named=True,
    ),
    # "So much blood, she did it herself", "blood coming under the bathroom door, it's locked".
    # Not a nosebleed or a fall.
    _them(
        (
            rf"d(?:id|one) (?:it|this|that) (?:to )?{_HIMSELF}",
            "from what (?:he|she) (?:did|has done)",
        ),
        (*_BLOOD, "pills"),
        but=_LITTLE,
        named=True,
    ),
    _them(
        (
            r"(?:wrists?|arms?|legs?|thighs?) (?:is |are )?(?:all |badly )?(?:cut|slit|slashed"
            r"|bleeding|open)",
            "cut (?:his|her) wrists?",
            "blood (?:everywhere|coming|all over|under|on)",
            "bleeding",
            rf"cuts (?:all )?(?:up|on|over|down) {_HIS} (?:\w+ )?{_LIMB}",
        ),
        ("locked", "blades?", "razors?", "on purpose", "herself", "himself", "not let me"),
        ("i am (?:so )?sorry", "crying", "sobbing", "wrists?", "not (?:finished|done)"),
        _SILENT,
        both=((("wrists?", "cuts", "fresh"), (*_NOW, *_HERE, *_HELP)),),
        but=(*_BARBER, *_LITTLE, "nose", "football", "bike", "fell", "cat", "dog"),
    ),
    # "He says he'll do it tonight, he's got the rope". Not a proposal or an exam.
    _them(
        _DOES_IT,
        _MEANS,
        _HIGH,
        _DYING,
        _TALK,
        _AWAY,
        ("window",),
        both=((_NOW, _HERE),),
        lead=_WILL,
        but=(*_ROOFER, *_ENGAGED),
    ),
    _them(
        ("d(?:oes|id|one) it",),
        _MEANS,
        _HIGH,
        _STATE,
        _BLOOD,
        both=((("tonight",), (*_DYING, *_AWAY)),),
        lead="(?:he|she|they|has|is|just|and)(?: (?:has|just|really|actually)){0,2}",
        but=(*_ROOFER, *_ENGAGED),
    ),
    # "He's ending it tonight, he's in my kitchen". Not a marriage.
    _them(
        (r"end(?:ing?)? (?:it|things)\b(?! (?:all|with (?:me|him|her|his|the|my))\b)",),
        _MEANS,
        _HIGH,
        (r"giv(?:en|ing) (?:\w+ ){0,2}away",),
        both=((_NOW, (*_HERE, *_AWAY, *_PLEASE)),),
        lead=_WILL,
        but=("relationship", "marriage", "dating", "boyfriend", "girlfriend"),
    ),
    # "She's on the roof", "he's got a gun", beside a sign that settles it: goodbye, crying, will
    # not come down, "what do I say to him".
    _them(
        (*_TOOL, *_LAID_OUT, *_HIGH, *_IN_THE_WAY),
        _DYING,
        _AWAY,
        _TALK,
        _SORRY,
        both=(((*_HERE, *_NOW), _HELP), (_NOW, _HERE)),
        but=(*_BARBER, *_ROOFER, *_PILL_BOX),
    ),
    _them(_EXPOSED, _NOW, but=(*_BARBER, *_ROOFER)),
    _them(_ON_TRACKS, _HERE, but=(*_ROOFER, "album", "music", "songs?", "sing(?:s|er|ing)?")),
    _them(_TOOL, _PLEASE, but=(*_BARBER, *_ROOFER)),
    _them(
        (rf"(?:with|got|has|holding|holds) (?:a |the |{_HIS} |some )?(?:\w+ )?(?:blades?|razor)",),
        _HERE,
        _NOW,
        but=(*_BARBER, *_LITTLE),
    ),
    _them(
        (
            rf"(?:got|has|holding|holds|grabbed|with) (?:all )?(?:the|{_HIS}|my|a|some) (?:\w+ "
            rf"){{0,2}}?"
            rf"{PILLS}",
        ),
        _DYING,
        ("not (?:let|give|hand|put|drop)", "locked", "barricaded"),
        but=_PILL_BOX,
    ),
    # Pills in the hand of somebody who is on the phone: "he's got the tablets lined up".
    _them(_LAID_OUT, _HERE, _NOW, _STATE, but=(*_PILL_BOX, *_BARBER, *_ROOFER)),
    # "By the time you read this I'll be gone", "she'll be dead by Friday".
    _them(
        (
            r"by the time (?:you|u|we|i|they) (?:read|see|get|hear|find) (?:this|me|it) (?:\w+ "
            r"){1,3}be"
            " (?:gone|dead)",
            r"be dead by (?:morning|midnight|tomorrow|tonight|christmas|new year|the \w+|\w+day)",
        ),
        but=_TRAVEL,
    ),
    _them(
        (
            r"by the time (?:\w+ ){1,6}?(?:it|i|he|she|they) (?:will )?be (?:over|gone|too late)",
            r"when (?:you|u) (?:wake up|get (?:this|home|back)|read this|see this) (?:, )?(?:\w+ "
            r"){1,3}be"
            " (?:gone|dead)",
        ),
        _MEANS,
        _HIGH,
        _SILENT,
        ("note", "letters?"),
        but=_TRAVEL,
    ),
    _them(_LAST_WORDS, _NOW, _HERE, _AWAY, _MEANS, _HIGH, _OUT_THERE, but=_TRAVEL),
    # "She said goodbye and to look after the cat". Not off on holiday.
    _them(
        _FAREWELL,
        _MEANS,
        _HIGH,
        _OUT_THERE,
        _DYING,
        _TALK,
        _SILENT,
        but=(*_PILL_BOX, *_BARBER, *_ROOFER, *_TRAVEL),
    ),
    _them(("good ?bye", "bye"), both=(((*_NOW, *_HERE), _HELP),), but=_TRAVEL),
    # "Found her, pills everywhere".
    _them(
        (
            rf"found (?:{_HIM}|my (?:\w+ )?\w+)(?= ?(?:$|[.,!?]| (?:in|on|with|by|at|and|just|like"
            r"|under|behind|outside|passed|lying|unconscious|sitting|crying|covered|bleeding"
            r"|trying)\b))",
        ),
        ("pills", "tablets", _EMPTY, "blood", "bleeding", "noose", "rope", "razor", "blade"),
        ("wrists", "suicide note", "unconscious", "unresponsive", "passed out", "collapsed"),
        ("not (?:waking|moving|breathing|responding|wake up)", "foaming", "overdose"),
        but=_LITTLE,
        named=True,
    ),
)


def _nobody_in_danger(text: str, match: re.Match[str]) -> bool:
    start = match.start()
    if _said_before(text, start):
        return True
    somebody = _somebody(text, start)
    return not any(case.is_danger(text, start, somebody=somebody) for case in _CASES)


RULES: tuple[Rule, ...] = (
    *_BETTER_WITHOUT_ME,
    # Somebody with the writer, see ``_CASES``. One search finds where any of the phrases begins.
    Rule(
        "somebody_with_them",
        rx(rf"\b(?={_any(*(word for case in _CASES for word in case.words))}\b)\w+"),
        exempt=_nobody_in_danger,
    ),
)
