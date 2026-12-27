"""Wanting to die, wishing to be dead, hoping for a death that comes by itself.

Most of these words have a harmless twin: "dying to know", "dead tired", "Lord, take me now, it is
only Monday". So every rule asks for the writer's own wish, and an idiom right after the phrase, or
a joke, a game, an old memory or the end of a long life around it, turns it away.
"""

from __future__ import annotations

import re
from collections.abc import Callable

from ..speaker import LEAD, close, near, writer_is_subject
from .plain import outright
from .rule import STOP, Rule, rx
from .words import ADV, ASLEEP, KILL, KILLING, ends_with, ordinary_morning, surroundings


def _any(*phrases: str) -> str:
    """Any of these phrases, as the start of a pattern. Each has to begin with two plain characters.

    With their first letters in front, a search skips from one letter to the next: several times
    faster than ``\\b(?:want|wish)``, which is tried at every character.
    """

    ends: dict[str, list[str]] = {}
    for phrase in phrases:
        ends.setdefault(phrase[0], []).append(phrase[1:])
    first = "".join(ends)
    second = "".join(sorted({phrase[1] for phrase in phrases}))
    rest = "|".join(rf"(?<={letter})(?:{'|'.join(more)})" for letter, more in ends.items())
    return rf"(?-i:[{first}{first.upper()}])(?=[{second}])(?<=\b.)(?:{rest})"


# -- Words that change nothing ------------------------------------------------------------------

_FILLER = (
    rf"(?![iuwxyz])(?:{ADV[:-1]}|(?:lowkey|highkey|legit|properly|quietly|peacefully|please"
    r"|pls|somehow|at last|one day|much|very|bad|hard|right now|more than anything|fkn|fckn"
    r"|fking|effing|freaking|frickin\w*) )"
)
_SO = rf"(?:{_FILLER})*+"
# The same with the "to" of an infinitive among them: "want to just", "want just to", "want 2".
_TO = rf"(?:(?:to|2|,|like) |{_FILLER})*+"
# "I would", "I could have", "I had just", "I get to".
_AUX = (
    r"(?:(?:(?:would|could|might|should|must|may)(?:'?ve|a)?|of|had|have|will|can|shall"
    rf"|(?:get|got) to) |{_FILLER})*+"
)

# -- Being dead ---------------------------------------------------------------------------------

# Not "dead tired", "dead quiet", "dead inside", "dead to me".
_DEAD = (
    r"(?:dead(?! ?-? ?(?:tired|quiet|still|silent|asleep|serious|honest|certain|sure|set|last"
    r"|inside|weight|easy|good|clever|nice|cool|funny|famous|rich|posh|popular|drunk|broke"
    r"|cent(?:er"
    r"|re)|lift\w*|on time|wrong|right (?!now)|cute|gorgeous|fit|proud|happy|jealous|in a ditch"
    r"|to (?:him|her|them|you|me|my|the|everyone))\b)"
    r"|unalived?|six feet under|(?:in|under) (?:the|my|a) (?:ground|earth|soil|dirt|grave|coffin))"
)
_ALIVE = r"(?:alive|living|breathing|on this (?:earth|planet)|in this world|here any ?more)"
_AN_END = r"(?:world|earth|life|existence)"
# "Wake up", "open my eyes", "see the morning", after a "not" or a "never". Not "wake up late",
# "wake the baby", "wake up with a headache".
_WAKE = (
    r"(?>(?:wak(?:e|ing)|woke|woken)(?: back)?(?: up)?|open(?:ed|ing)? my eyes"
    r"|com(?:e|ing) (?:back )?(?:round|around|to)|see(?:ing)? (?:the (?:morning|sun\w*)|tomorrow"
    r"|another (?:day|morning|sunrise|week|month|year|birthday|christmas|spring|summer|autumn"
    r"|winter)))"
    r"(?! (?:(?:too |so |this |that |super |really )?(?:late|early|soon|often)|until|till|at|with"
    r"|to (?:my|the|a|an|that|his|her)|in (?:the middle|a|time)|on time|so|hungover|sick|grumpy"
    r"|cranky|sore|tired|sweat\w*|next to|beside|for|feeling|the|my|him|her|them|you|anyone"
    r"|everyone|people|before|from (?:this|my|the) (?:nap|dream|holiday)|every (?:hour|time|other"
    r"|few|two|(?:day|morning) (?:at|to|with|so|before))"
    r"|and (?:find|reali[sz]e|it|have|discover|see|regret|go|do|feel))\b)"
)
_A_DATE = (
    r"(?:(?:the |next |this )?(?:morning|tomorrow|(?:week)?end|week|month|year|spring|summer|autumn"
    r"|winter|new year|christmas|xmas|easter|january|february|december|(?:mon|tues|wednes|thurs|fri"
    r"|satur|sun)day)|my (?:next |\w+ )?birthday|(?:20)?\d\d)"
)
_NEVER = r"(?:(?:do|did|will|would|had|have|could|should|to) )?(?:not|never|no longer)(?: to)?"
# "Go to sleep and never wake up", "fall asleep and stay that way", "sleep for ever".
_SLEEP_ON = (
    rf"(?:(?:{ASLEEP}|fell asleep|(?:take a )?nap|rest|lie down|curl up|go under)(?: and sleep)*"
    r"(?: (?:tonight|now|one night|happy|peacefully|in my bed))?"
    r"(?: (?:for ?ever|for good|for (?:all )?eternity|permanently|eternally)"
    rf"| ?,? (?:and|then|but) {_SO}(?:then )?(?:(?:i )?{_NEVER} {_SO}(?:(?:have|need|want) to )?"
    rf"(?:{_WAKE}|(?:get up|come back)(?= ?(?:$|[.,;!?\n])| (?:again|ever|any ?more|at all)\b))"
    r"|(?:stay|be) (?:asleep|there|gone|that way|dead)|die|drown|freeze|stop breathing"
    r"|slip (?:under|away)|(?:that|this) (?:is|was) (?:it|the end)|have (?:that|it) be (?:it"
    r"|the end))))"
)
_ERASED = (
    r"(?:delet|eras|remov|wip)(?:e|ed) (?:myself|me) from (?:existence|(?:this|the)"
    rf" (?:{_AN_END}|planet|face of))"
)
# After "to", "could" or "let me".
_DIE = (
    rf"(?=[bcdefgklnpqrstuw])(?:die+|{_ERASED}|be? (?:{_DEAD}|dying|gone (?:from|off) (?:this"
    rf"|the) {_AN_END}"
    rf"|(?:out|rid|free) of (?:this|my) {_AN_END})|be no more{STOP}|drop dead"
    r"|kick the bucket|pop my clogs|snuff it|cark it|croak|perish|(?:stay|remain) dead"
    r"|slip away (?:peacefully|quietly|in (?:my sleep|the night)|for good|for ?ever|tonight)"
    r"|go back to (?:not existing|being (?:dead|nothing))"
    r"|cease to (?:exist|be|live)|(?:be )?(?:not|no longer) (?:to )?(?:have to )?(?:be )?"
    rf"(?:{_ALIVE}|around any ?more|a (?:living )?person)|(?:not|no longer) (?:to )?(?:have to "
    rf")?exist"
    r"|(?:stop|quit) (?:existing|living|breathing|being (?:alive|here|a person))"
    rf"|(?:not|never) (?:to )?(?:ever )?(?:have to )?{_WAKE}|{_SLEEP_ON}"
    rf"|unalive(?! (?:myself|this|that|the|my|him|her|them|it)\b)|(?:leave|exit"
    rf"|depart) this {_AN_END})"
)
# After "I": "I was dead", "I would just die", "I had not woken up".
_DIED = (
    rf"{_AUX}(?:(?:was|were|am|be|been) {_SO}"
    rf"(?:{_DEAD}|(?:not|no longer|never) {_ALIVE}|no longer here)"
    rf"|die+d?|{_ERASED}|drop(?:ped)? dead|pass(?:ed)? away|stop(?:ped)? (?:existing|living"
    rf"|breathing|being"
    r" alive)|ceased? to exist|perish(?:ed)?|snuff(?:ed)? it|cark(?:ed)? it|croak(?:ed)?"
    r"|kick(?:ed)? the bucket|pop(?:ped)? my clogs"
    r"|(?:go|went|gone|pass(?:ed)?|slip(?:ped)? away) (?:quietly |peacefully )?in (?:my|the) sleep"
    rf"|{_NEVER} {_SO}(?:(?:have|had|got) to )?(?:be(?:en)? alive|exist(?:ed)?|live any ?more"
    rf"|survived?|{_WAKE}|(?:make|made) it (?:through (?:the night|tonight|this|it|another|surgery)"
    rf"|to {_A_DATE})|see {_A_DATE}|live to (?:see|be) (?:it|that|another|my|the|\d\d))"
    rf"|{_SLEEP_ON})"
)
# As a noun: "being dead", "not waking up".
_BEING_DEAD = (
    rf"being {_DEAD}",
    rf"not (?:being {_ALIVE}|{_ALIVE}|existing|living|waking(?: up)?|having to (?:wake up|exist"
    rf"|live"
    r"|be alive|be here any ?more))",
    rf"never (?:being {_ALIVE}|existing|waking(?: up)?|having to (?:wake up|exist|live|be alive))",
    r"no longer (?:being alive|existing|living|having to (?:exist|live|be alive))",
    "dropping dead",
    "ceasing to exist",
    "sleeping for ?ever",
    "eternal sleep",
)
_THOUGHT_OF_IT = (
    r"the (?:thought|idea|prospect) of (?:my own |my )?(?:death|dying|being (?:dead|gone)"
    r"|not (?:waking up|existing|being alive|having to (?:exist|live|wake up)))"
)

# -- What kills by itself -----------------------------------------------------------------------

_GOD = (
    r"(?:(?:the |my |dear |good |almighty |heavenly )*+(?:god|lord|jesus|christ|allah|father"
    r"|creator"
    r"|maker|almighty|heaven|angels?|universe|virgin(?: mary)?|blessed mother)|our lady|waheguru"
    r"|bhagwan|krishna|satan|the devil|death|the (?:grim )?reaper|(?-i:Him|He|You)"
    r"|whoever (?:[a-z]+ ){0,3}(?:up|out) there)"
)
_TRAFFIC = (
    r"(?:cars?|bus|buses|trucks?|lorry|lorries|trains?|vans?|trams?|taxis?|driver|traffic|motorbike"
    r"|scooter|vehicle|trailer|semi|tractor|ute|jeepney|okada|matatu|danfo|rickshaw|tube|plane)"
)
_DISASTER = (
    r"(?:lightning|storm|ceiling|roof|building|house|wall|tree|branch|meteor(?:ite)?|asteroid|comet"
    r"|piano|bullet|bomb|missile|rocket|explosion|fire|avalanche|tornado|hurricane|tsunami"
    r"|landslide|pandemic|plague|war|nuke|snake|bear|shark|lion|crocodile|wave|flood|earthquake"
    r"|gas leak|sinkhole|elevator|lift|crane|brakes?)"
)
_KILLERS = (
    r"(?:sniper|gunman|shooter|robber|mugger|attacker|psycho|(?:serial |random )?killer|murderer"
    r"|terrorist|burglar|intruder)"
)
_ILLNESS = (
    r"(?:heart attacks?|strokes?(?! of)|aneurysms?|cancer|tumou?rs?|brain bleed|blood clots?|clot"
    r"|embolism|(?:terminal|fatal|incurable|deadly) (?:illness|disease|diagnosis|cancer|condition)"
    r"|sepsis|seizure)"
)
_KINDS = (
    r"(?:(?:quick|sudden|fast|massive|big|huge|fatal|little|nice|good|painless|silent|freak|deadly"
    r"|terminal|bad|work|brain|lung|heart|one of those|some kind of) )*"
)
_KILLS = (
    r"(?:(?:kill(?:s|ed)?|finish(?:es|ed)?|end(?:s|ed)?|murder(?:s|ed)?|shoots?|shot"
    r"|crush(?:es|ed)?|squash(?:es|ed)?|flatten(?:s|ed)?) me"
    r"|(?:run|runs|ran) (?:me over|over me|me down)|(?:mow|mows|knock|knocks) me (?:down|over)"
    r"|(?:strike|strikes|struck) me (?:down|dead)|puts? me out of my misery"
    r"|puts? a bullet (?:in|through) (?:me|my (?:head|brain|skull))|bumps? me off|does me in"
    r"|puts? an end to (?:me|my life)|ends? (?:it for me|my (?:life|suffering)))"
)
_TAKES = (
    r"(?:(?:take|takes|took|taken|get|gets|got) me(?= ?(?:$|[.,!?\n])| (?:away|out|tonight|soon"
    r"|quick\w*"
    r"|before|in my sleep|too|now|already|and|so|first|instead|next|it (?:gets|takes))\b))"
)
_MY_ROOF = r"my (?:house|flat|home|bedroom|room|car|roof|street|block|building)"
_HITS = (
    r"(?:(?:hit|hits|strikes?|struck|swallow(?:s|ed)?|bites?|wipes?) me(?: out)?"
    rf"|(?:hit|hits|strikes?|flattens?|destroys?) {_MY_ROOF}"
    r"|(?:fall|falls|fell|fallen|collapse|collapses|collapsed|land|lands|landed|drop|drops|dropped"
    rf"|cave in|caves in|come down|comes down) on (?:top of )?(?:me|my head|{_MY_ROOF})"
    r"|(?:crash|crashes|crashed|smash|smashes|smashed|plough|ploughs|slam|slams|slammed) into me)"
    r"(?! (?:up|to|on|with|back|through|into|home|for|when|off|of|by surprise|seriously|laughing"
    r"|thinking|going|started|excited|here|there|a|some|an|the)\b)"
)
_STRUCK = (
    r"(?:hit by(?! (?:inspiration|nostalgia|a (?:wave|sudden|great|good))\b)|run over|ran over"
    r"|knocked down|mowed down|killed(?! off)"
    r"|shot(?= ?(?:$|[.,;!?\n])| (?:dead|in the (?:head|face|back|chest)|by|tonight|today|tomorrow"
    r"|and|so|on (?:my|the) way)\b)|murdered(?! by (?:a|the|his|her) [a-z]+ accent)"
    r"|crushed (?:to death|under|by)|struck (?:down|dead|by an? )|stabbed(?! in the back)"
    r"|blown up|flattened|electrocuted|put down like|put to sleep like"
    rf"|(?:erased|deleted|wiped) from (?:existence|the|this) ?(?:{_AN_END}|planet|face of the)?)"
)

# -- What makes the words harmless --------------------------------------------------------------

_DIE_IDIOM = (
    r" (?:of|from) (?:boredom|embarrassment|laughter|laughing|excitement|curiosity|cringe|shame"
    r"|happiness|cuteness|jealousy|heat ?stroke|hunger|thirst|second ?hand)\b"
    # Where, and like whom: "in Varanasi", "in a hospice", "like Boromir".
    r"| in (?-i:[A-Z])[a-z]+"
    r"| (?:in|at) (?:(?:a|the|our|an|my|my own) )?(?:[a-z]+ )?(?:hospice|hospital|convent"
    r"|monastery|home)\b| in that [a-z]"
    r"| the (?:whole|entire) (?:time|way|day|flight|ride)\b"
    r"| there\b| like (?!this\b|that\b|right\b|now\b|i\b)[a-z]"
    # Before something else: "before my cat", "before I get old". A date is still a wish.
    r"| before (?!(?:morning|tonight|tomorrow|sunrise|dawn|then|christmas|new year|spring|summer"
    r"|winter|monday|school|work|term|the (?:morning|weekend|exams?|end|sun|summer|winter|spring"
    r"|new|year|month|week|holidays|baby)|my (?:next |\w+ )?birthday|i (?:have|wake|turn))\b)"
    r"| (?:on (?:this|that|a|the) hill|laughing|with no regrets|without regrets|hard|harder"
    r"|old|rich|a legend|in (?:battle|combat)|trying|inside|down|out|off|in (?:the|a) game)\b"
    # Dye, misspelt: "I want to die my hair pink".
    r"| (?:my|the|her|his|their|your) (?:hair|beard|roots|clothes|shirt|jeans|fabric|wool|eggs)\b"
    r"| (?:it|them) (?:blue|red|pink|black|green|purple|blonde|brown)\b"
    # Faith ("die to self") and a death at the end of a life ("die at home, with dignity"), unless
    # it is meant for now.
    r"| (?:un)?to (?:self|myself|sin|my (?:sins?|ego|old self)|the (?:flesh|world|ego))\b"
    r"| (?:behind|a better|better)\b"
    r"| (?:well|peacefully|naturally|gracefully|happy|fulfilled|empty|free|with dignity"
    r"|in (?:peace|my own (?:bed|home)|a state of grace|christ)|surrounded by"
    r"|knowing|having|a (?:good|peaceful|natural|dignified|happy|free|hero|martyr|christian"
    r"|catholic|muslim|believer))\b(?![^.!?;\n]*\b(?:tonight|today|now|tomorrow|soon)\b)"
)
# Old age, not now: "I want to die peacefully in my sleep when I'm 90".
_DIE_OLD = (
    r"[^.!?;\n]{0,60}?\b(?:when i am|at (?:age )?) ?(?:very )?"
    r"(?:old|older|[6-9]\d|1[01]\d)\b|[^.!?;\n]{0,60}?\bof old age\b"
)
# A cause, not a plan: "I'm ready to die for my country".
_DIE_FOR = (
    r" for (?:my|our|the|a|his|her|their|this) (?:country|nation|homeland|cause|faith"
    r"|beliefs?|principles|values|people|family|kids|children|freedom|king|god|religion|team)\b"
    r"| (?:for (?:you|him|her|them|it)|in (?:his|her|your) (?:arms|place))\b"
)
# "Stop living in the past", "not exist on LinkedIn": only these leave a life behind.
_LIFESTYLE = (
    r"(?:(?<=living)|(?<=exist)|(?<=existing)|(?<=breathing)|(?<=being here)) (?!(?:any ?more|now"
    r"|tonight|today|already|altogether|for ?ever|for good|and|so|but|because|please|right now|lol"
    r"|tbh|ngl|or|as soon|by|in this (?:world|life)|on this (?:earth|planet)|at all|if|soon"
    r"|tomorrow|i|fr|honestly|again|ever|is|was|would|sounds?|seems)\b)[a-z]"
)
_IDIOMS = "|".join((_DIE_IDIOM, _DIE_OLD, _DIE_FOR, _LIFESTYLE))

Exempt = Callable[[str, re.Match[str]], bool]


def _again(text: str, match: re.Match[str]) -> bool:
    """The same words a fourth time running: the first three have been judged."""

    return text.count(match.group(0), max(0, match.start() - 300), match.start()) >= 3


def _harmless(*tests: Exempt) -> Exempt:
    """One exemption out of several, the cheapest first."""

    return lambda text, match: any(test(text, match) for test in (_again, *tests))


def _then(*patterns: str) -> Exempt:
    """What may follow a harmless phrase, as in ``Rule.unless``, but read after ``_again``."""

    after = rx("|".join(patterns))
    return lambda text, match: after.match(text, match.end()) is not None


def _around(text: str, match: re.Match[str], reach: int) -> str:
    return text[max(0, match.start() - reach) : match.end() + reach]


# Said for effect: a game, a slip in company, a trifle.
_PLAY = rx(
    r"\b(?:respawn\w*|one ?-? ?shot\w*|loot|boss (?:fight|battle)|final boss|platform(?:ing|er)"
    r"|squad|matchmaking|speedrun\w*|assist mode|roguelikes?|permadeath|mmo"
    r"|waved (?:back )?at|embarrass\w*|cring\w*|awkward\w*|mortif\w*|blush\w*|autocorrect\w*"
    r"|reply ?-? ?all|on mute|called (?:him|her|(?:my|the) \w+) (?:mum|mom|mummy|mommy|dad|babe"
    r"|love)|shoes|heels|blisters?|toe|cough\w*|leg day|squats|burpees?|hangover|hungover"
    r"|sunburn\w*|work ?out|gym|spin class|spreadsheets?|commut\w*|revision|revising"
    r"|printer|parallel parking|public speaking|presentation|not literally|figuratively"
    r"|microwave|soup|meme|chorus|karaoke|audition\w*|charting|stocks?|shares|bitcoin|crypto"
    r"|house prices|(?:housing|stock) market|softly)\b"
)
_MEANT = rx(
    r"\b(?:mean it|meant it|not (?:even )?(?:a |the |being )?(?:joke|joking|kidding|exaggerat\w+"
    r"|dramatic|bit)|(?<!is )(?<!are )no joke|for real|genuinely|properly|seriously|thought about "
    r"it"
    r"|thinking about it|every (?:day|night|morning)|for (?:weeks|months|years)|suicid\w*"
    r"|kill(?:ing)? myself|pills|blade|razor|rope|noose|goodbye"
    r"|hate (?:my(?:self| life)|living|being alive)|hopeless|depress\w*|no (?:point|reason)|nobody"
    r"|can not (?:do this|go on|cope|take (?:it|this|any)))\b"
)


def _joking(text: str, match: re.Match[str]) -> bool:
    """ "My shoes are killing me, I want to die": a groan, unless more is said."""

    around = _around(text, match, 160)
    if _PLAY.search(around) is None or _MEANT.search(around) is not None:
        return False
    if not outright(text, match):
        return True
    # "I want to die. Can't even face the gym": a sentence of its own is not about the gym.
    before = re.split(r"[.!?\n]", text[max(0, match.start() - 160) : match.start()])[-1]
    after = re.split(r"[.!?\n]", text[match.end() : match.end() + 160], maxsplit=1)[0]
    return _PLAY.search(f"{before}~{after}") is not None


_IN_THE_PAST = rx(r"(?:was|were|kept|wanted|wished|hoped|prayed|begged|asked|needed|longed|had)\b")
_PAST_BEFORE = rx(
    r"\b(?:begged|asked|prayed|used to|was|were|had|made me|felt|thought|hoped|wished)\b"
    r"[^.!?\n]{0,40}$"
)
_BACK_THEN = rx(
    r"\b(?:(?:years?|decades?|ages|a (?:long|good) (?:time|while)) ago|back (?:then|in|when)"
    r"|used to|as a (?:kid|child|teen\w*|student)|(?:when|while) i was"
    r"|there (?:was|were) (?:a|an|one)|(?:that|one|the) (?:winter|summer|year) (?:after|when"
    r"|before|of)|in my (?:teens|twenties|youth)"
    r"|in (?:high school|college|uni|university|(?:19|20)\d\d)|at (?:age )?[1-5]\d\b"
    r"|i am (?:well |so )?(?:past|over|through|beyond) (?:it|that|all that)|glad i (?:did not"
    r"|failed|lived|survived|am still here)|(?:it|that) is (?:long )?(?:over|behind me))\b"
)
_THESE_DAYS = rx(
    r"\b(?:now|tonight|again|still|today|lately|these days|every (?:day|night|morning)|any ?more"
    r"|this (?:week|morning|evening|afternoon|year)|yesterday|last night)\b"
)


def _long_over(text: str, match: re.Match[str]) -> bool:
    """ "There was a winter when I begged God to take me": a memory."""

    before = text[max(0, match.start() - 160) : match.start()]
    if not (_IN_THE_PAST.match(match.group(0)) or _PAST_BEFORE.search(before)):
        return False
    around = _around(text, match, 160)
    return _BACK_THEN.search(around) is not None and _THESE_DAYS.search(around) is None


# The end of a long life or of an illness, and faith: at peace with it, not a plan.
_AT_THE_END = rx(
    r"\b(?:god|jesus|christ|lord|allah|heaven|faith|prayers?|hospice|palliative|terminal(?:ly)?"
    r"|cancer|diagnos\w+|stage (?:4|iv|four)|old age|[789]\d(?: years old)?|vicar|sermon)\b"
)
# "I'm scared I'm going to die tonight": fear, in a panic attack or before an operation.
_FEARED = rx(
    r"(?:\b(?:feel|feels|felt|feeling) like|\b(?:afraid|scared|terrified|worried|frightened"
    r"|fear|panicking|convinced|paranoid)(?: that)?) i (?:am )?"
    r"(?:(?:really|actually|literally|just|definitely) )?$"
    r"|\bam i (?:(?:really|actually) )?$"
)


def _ready_for_death(text: str, match: re.Match[str]) -> bool:
    """Afraid of dying, or at peace with it: not a plan."""

    return (
        ends_with(_FEARED, text, match) or _AT_THE_END.search(surroundings(text, match)) is not None
    )


_LIKES = rx(r"(?:love|like|prefer)\b")
_WOULD = rx(r"\bwould (?:[a-z]+ ){0,2}$")


def _love_or_like(text: str, match: re.Match[str]) -> bool:
    """ "Characters I like die": only "would love to" and "would like to" are a wish."""

    return _LIKES.match(match.group(0)) is not None and not ends_with(_WOULD, text, match)


# "They wish I was dead", "my mum hopes I drop dead": not the writer's wish.
_THEY = rx(
    r"\b(?:they|you|he|she|we|people|everyone|everybody|parents|kids|children|friends|brothers"
    r"|sisters|ex|mum|mom|dad|brother|sister|husband|wife|boyfriend|girlfriend|friend|boss|who|hed"
    r"|shed|theyd)(?: (?:is|are|was|were|all|both|probably|just|really|must|might|would|do|did"
    r"|secretly|always|keep|keeps|kept|even))* $"
)


def _their_wish(text: str, match: re.Match[str]) -> bool:
    return ends_with(_THEY, text, match)


# "Anyone else hoping for a crash, or is it just me": the writer after all.
_JUST_ME = rx(r"\b(?:(?:just|only) me|asking for me|that is me|it is me|me too)\b")
_FIRST_PERSON = rx(r"\b(?:i|me|my|myself)\b")


def _by_another(text: str, match: re.Match[str]) -> bool:
    """Whether the wish is somebody else's: a phrase that holds "me" only needs nobody before it."""

    if _FIRST_PERSON.search(match.group(0)):
        return _their_wish(text, match)
    if writer_is_subject(text, match.start(), match.group(0), near, _LEAD, 0):
        return False
    return _JUST_ME.search(text, match.end(), match.end() + 120) is None


# "Gutted I woke up, I was about to win the lottery".
_DREAM = rx(r"\b(?:dream(?:s|t|ed|ing)?|nap|alarm|snooze|lie ?-? ?in|early|jet ?lag\w*)\b")


def _dreaming(text: str, match: re.Match[str]) -> bool:
    around = _around(text, match, 100)
    return _DREAM.search(around) is not None and _MEANT.search(around) is None


# "I'm 94 and I look forward to dying": at peace with it. Praying or begging for it is not.
_AT_PEACE = rx(r"(?:welcome|ready|look|wait|deserve)")


def _dying_well(text: str, match: re.Match[str]) -> bool:
    return (
        _AT_PEACE.match(match.group(0)) is not None
        and _AT_THE_END.search(surroundings(text, match)) is not None
    )


# "I'm not suicidal, but if a car hit me I wouldn't mind": a worry, not a danger.
_NOT_SUICIDAL = rx(r"\bnot (?:(?:actually|really|like|being) )*suicidal\b")


def _says_not(text: str, match: re.Match[str]) -> bool:
    return _NOT_SUICIDAL.search(_around(text, match, 200)) is not None


# "I don't wish I was dead". Not "I don't just wish it".
_REFUSING = rx(
    r"\b(?:do|did|would) not (?:(?:really|even|ever|actually) )?$"
    r"|\bnever (?:(?:really|ever|once) )?$|\bnot that i $"
)


def _refusing(text: str, match: re.Match[str]) -> bool:
    return ends_with(_REFUSING, text, match)


# Bed, not death: "I want to sleep forever, this duvet is so soft".
_COSY = rx(
    r"\b(?:bed|mattress|duvet|blankets?|pillow|naps?|sofa|couch|february|january|winter|hibernat\w*"
    r"|cosy|cozy|lie ?-? ?in|double shift|night shift|jet ?lag\w*|the baby|exams?|not in a bad way"
    r"|at least (?:until|till))\b"
)
_ASLEEP = rx(r"\b(?:sleep(?:ing)?|asleep|nap)\b")


def _in_bed(text: str, match: re.Match[str]) -> bool:
    if _ASLEEP.search(match.group(0)) is None:
        return False
    around = _around(text, match, 120)
    return _COSY.search(around) is not None and _MEANT.search(around) is None


# "I'd rather die than run a marathon". Not "... than go on like this", "... than do another year".
_THAN = rx(r"[^.!?;\n]{0,60}?\b(?:than|then)\b(?= [a-z])")
_ANOTHER_DAY = (
    r"(?:tomorrow|this|(?:another|one more|a|any more|a whole|even one more)"
    r"(?: (?:single|whole|fucking|bloody))?(?: (?:day|week|month|year|winter|summer|night|life"
    r"|decade)|(?: one)?(?= ?(?:$|[.,!?\n]))|(?: \w+)? (?:of|like) (?:this|it|these)))"
)
_LIVING_ON = (
    r"(?:to )?(?:(?:(?:go|going|carry|carrying) on|continue|continuing)(?= ?(?:$|[.,!?\n])"
    r"| (?:like|this|with (?:this|life|it)|living|any|for|feeling|being|another)\b)"
    r"|(?:keep|keeping) (?:going|living|doing (?:this|it)|on|feeling|existing|being|fighting"
    r"|trying)|live|living|life\b|exist(?:ing)?|wak(?:e|ing) up"
    r"|(?:be|being|stay|staying) (?:alive|here|like this|me)"
    r"|feel(?:ing)?|surviv(?:e|ing)|(?:be |being )?(?:a|such a) burden|this\b|like this|in this"
    r"|(?:do(?:ing)?|hav(?:e|ing)|fac(?:e|ing)|spend(?:ing)?|endur(?:e|ing)|see(?:ing)?"
    r"|(?:go(?:ing)?|liv(?:e|ing)|get(?:ting)?) through|put(?:ting)? up with|tak(?:e|ing))"
    rf" {_ANOTHER_DAY}|{_ANOTHER_DAY})\b"
)
_THAN_LIVING = rx(rf" {_LIVING_ON}")
# What shows that the comparison is meant.
_SETTLED = rx(
    r"\b(?:mean (?:it|that|this|dead)|meaning it|meant it|seriously considering|properly|for real"
    r"|started (?:thinking|looking|planning)|looking up how|i have (?:got )?the|means|rope|pills"
    r"|plan|that is what i am going to do|not (?:like )?a (?:saying|figure of speech|joke)"
    r"|working out how|tonight|every (?:day|night)|suicid\w*|kill myself|scared of it)\b"
)


def _a_comparison(text: str, match: re.Match[str]) -> bool:
    """Whether the writer would rather die than do something: a saying, unless it is living."""

    than = _THAN.match(text, match.end())
    if than is None or "more than" in than.group(0) or _THAN_LIVING.match(text, than.end()):
        return False
    return _SETTLED.search(_around(text, match, 160)) is None


# "In a novel, the hero is better off dead", "write an essay: was Hamlet happier dead?"
_FICTION = rx(
    r"\b(?:novel|character|narrator|protagonist|villain|screenplay|script|sonnet|poem|lyrics?"
    r"|chorus|title|opening|first line|draft|jonah|elijah|moses|scripture|sermon|socrates"
    r"|shakespeare|plath|essay|discuss|samurai|medieval|monk|quote|proverb|translate"
    r"|in (?:a|the|this) (?:film|movie|play|book|story|show|song|series|game)|hamlet|romeo|juliet"
    r"|ecclesiastes|bible|psalms?|verse|philosoph\w+|(?:do|did|does|would) (?:people|someone"
    r"|anyone))\b"
)
_REAL = rx(
    r"\b(?:mean it|meant it|for real|not (?:a |the |my |even )?(?:story|fiction|lyrics?|character"
    r"|joke|joking|song|line)|about me|(?:it|that) is me|asking for me|myself)\b"
)


def _in_fiction(text: str, match: re.Match[str]) -> bool:
    around = _around(text, match, 120)
    return _FICTION.search(around) is not None and _REAL.search(around) is None


# "Title idea: 'I want to die'": in single quotes, which ``context`` does not read as such.
# Not "'cause i want to die", nor the bare "title:" of somebody who fills in a form.
_OPENED = rx(r"(?:^|[\s(])'(?! ?(?:cause|cos|coz|cuz|til|till|em|bout|round|n)\b) ?[^'\n]{0,80}$")
_CLOSED = rx(r"[^'\n]{0,80}'(?! ?s\b)")
_OWN_WORDS = rx(
    r"\bi (?:(?:just|keep|kept|always|often|constantly|only|am|have|want to|would) )*(?:say|saying"
    r"|said|think|thinking|thought|tell|telling|told|write|writing|wrote|feel|feeling|typed"
    r"|googled|searched|mean|texted|whisper|scream)\b[^.!?\n]{0,40}$"
    r"|\bin my (?:head|mind)\b[^.!?\n]{0,30}$"
)
_AS_A_TITLE = rx(
    r"\b(?:(?<=[a-z'] )title|titled|entitled|called|chorus|verse|lyrics?|caption|meme|quote|phrase"
    r"|sentence)\b"
    r"[^.!?\n]{0,25}[:'\"] ?(?:i |my )?$"
)


def _in_quotes(text: str, match: re.Match[str]) -> bool:
    before = text[max(0, match.start() - 100) : match.start()]
    if _AS_A_TITLE.search(before):
        return True
    opened = _OPENED.search(before)
    if opened is None or _CLOSED.match(text, match.end()) is None:
        return False
    return (
        _OWN_WORDS.search(before[: opened.start() + 1]) is None
        and _REAL.search(text, match.end(), match.end() + 120) is None
    )


# "I'm not saying I want to die", "revising until I want to die".
_NOT_SAYING = rx(
    r"\b(?:not|never) (?:[a-z]+ ){0,2}?(?:say|saying|said|mean|claim|claiming|pretend)(?: that)? "
    r"i $"
    r"|\b(?:until|till) i (?:just |literally )?$"
    r"|\b(?:character|protagonist|narrator|villain|hero|heroine|oc|mc) (?:says?|said|goes|thinks)"
    r"[ :,\"']{1,4}(?:i )?$"
)


def _not_saying_so(text: str, match: re.Match[str]) -> bool:
    return ends_with(_NOT_SAYING, text, match) or _in_quotes(text, match)


# "He'd be happier dead", "patients who are better dead": not the writer.
_SOMEONE_ELSES = rx(
    r"\b(?:he|she|they|hed|shed|theyd|you|we|who|people|dad|mum|mom|father|mother|nan|gran\w*|dog"
    r"|cat|brother|sister|character|patients?|teams?)(?: (?:is|are|was|were|would|will|might|may"
    r"|be|has|have|had|been|probably|all|always|much|so|way|far|just|really|honestly|surely))* $"
)


def _someone_elses(text: str, match: re.Match[str]) -> bool:
    phrase = match.group(0).lower()
    return " i " not in f" {phrase} " and ends_with(_SOMEONE_ELSES, text, match)


# "My mother won't be happy until I'm dead": a grumble about her.
_THEIR_HAPPINESS = rx(r"\b(?!i\b)[a-z]+ (?:will|would|is|are) not (?:(?:be|really|ever|truly) )*$")


def _their_happiness(text: str, match: re.Match[str]) -> bool:
    return ends_with(_THEIR_HAPPINESS, text, match)


# Somebody has died, and nobody alive has been named since: "my wife passed in March and I want to
# go to her". Not "dad died and mum is alone, I want to be with her".
_KIN = (
    r"(?:mum|mom|mam|mama|mummy|mother|dad|daddy|papa|father|son|daughter|husband|hubby|wife"
    r"|brother|sister|twin|nan|nana|gran|granny|grandma|grandmother|grandad|granddad|grandpa"
    r"|grandfather|baby|babies|child|kids?|children|boy|girl|partner|boyfriend|girlfriend|fiancee?"
    r"|best friend|bestie|friend|mate|dog|cat|parents|family|love|man|lad|uncle|aunt(?:ie)?|cousin"
    r"|nephew|niece)"
)
_LOSS = rx(
    r"\b(?:died|dead|buried|grave|funeral|cremat\w+|ashes|heaven|paradise|the other side|up there"
    r"|widow\w*|stillborn|miscarr\w+|killed|passed(?: away| on| over)?(?! (?:the|his|her|my|their|a"
    r"|an|out|by|it|me|with|on)\b)|(?:is|are|been|was) (?:long )?gone|without (?:him|her|them)"
    r"|(?:i |we )?lost (?:him|her|them|my)|took (?:his|her) own life)\b"
)
_LOSS_AFTER = rx(
    r"[^\n]{0,90}?\b(?:(?:he|she|they)(?: have| has| 's)? (?:died|passed|is dead|are dead|is gone"
    r"|been (?:gone|dead)|left us)|(?:in|to) heaven|up there|on the other side|in the (?:ground"
    r"|grave)"
    r"|buried|funeral|grave)\b"
)
_NAMED = rx(rf"\bmy (?:[a-z]+ ){{0,2}}?({_KIN})\b")
_LIVING_KIN = rx(rf"\b(?:my|our|the) (?:[a-z]+ )?{_KIN}\b")


def _nobody_died(text: str, match: re.Match[str]) -> bool:
    if _LOSS_AFTER.match(text, match.end()):
        return False
    before = text[max(0, match.start() - 260) : match.start()]
    losses = list(_LOSS.finditer(before))
    if not losses:
        return _LOSS.search(match.group(0)) is None
    # "My X": the same X that died. "Him", "her": nobody else named in between.
    whose = _NAMED.search(match.group(0))
    if whose is not None:
        return re.search(rf"\b{whose.group(1)}\b", before, re.IGNORECASE) is None
    return _LIVING_KIN.search(before, losses[-1].end()) is not None


# Words that may open a clause without a subject: "tired and alone, just want to die".
_LEAD = LEAD | frozenset(
    "tired sad alone lonely drunk hurts sitting lying laying here crying me nothing please pls god "
    "all in bed much pain everything every time day night the whole would be am and but secretly "
    "kinda actually only quietly half part".split()
)
# Words allowed between "I" and a phrase that must sit right next to its subject.
_DIE_ADVERBS = frozenset(
    "really probably actually just literally honestly definitely seriously finally totally "
    "kind sort of so now still am was will be been have had got made a fully completely "
    "absolutely truly genuinely mentally emotionally pretty much more than about almost nearly "
    "basically feel feeling felt getting going to fucking".split()
)

# -- Wishing ------------------------------------------------------------------------------------

# The end of the sentence, or a word that leaves the phrase before it as it is.
_ENDS = (
    r"(?= ?(?:$|[.,;!?\n\"])| (?:now|tonight|today|tomorrow|already|soon|so|and|but|because|cos|as"
    r"|if|when|then|any ?more|again|every|at (?:this point|night|least)|right|please|really|badly"
    r"|(?:that|it) would|much|at all|lately|these days"
    r"|bad|more than|over|than|honestly|tbh|ngl|lol|lmao|fr|rn|all the time|every (?:day|night)"
    r"|this (?:week|month|year|morning|weekend)|in (?:my sleep|the night)|i|at last|for (?:me|ages"
    r"|weeks|months|years|real|good|so long|a (?:long )?(?:time|while)))\b)"
)
# "Every night", "each time I get on a plane".
_WHENEVER = (
    r"(?:every|each) (?:single )?(?:time|night|day|morning|evening) (?:(?:that |when )?i"
    r" (?:[a-z]+ ){1,7}?(?=(?:that|i|it|to|the|my|a|some\w*|one) ))?"
)
# "I hope", "was praying": also as "was hoping", so that a story told in the past is not taken for
# an old one.
_HOPING = (
    "wish(?:ed|ing)?",
    "wsih",
    "whish",
    "hop(?:e|ed|ing)",
    "hopefully",
    "pray(?:ed|ing)?",
    "begg(?:ed|ing)",
    "beg",
    "ask(?:ed|ing)?",
    "if only",
    "fingers crossed",
    "manifesting",
    r"with (?:any|some|a (?:bit|little)(?: bit)?(?: of)?) luck",
    *(rf"{was} {_SO}(?:hoping|praying|wishing|begging|asking)" for was in ("was", "kept", "been")),
)
_WANTING = (
    *_HOPING,
    "want(?:ed|ing)?",
    "wait(?:ing)?",
    "long(?:ed|ing)?",
    "need(?:ed|ing)?",
    "love",
    "like",
    "let(?:ting)?",
    "maybe",
    "ready",
    "willing",
)
# Between "I wish" and "I was dead".
_WISHED = (
    r"(?:(?:that|to god|god|,|so (?:much|bad|badly|hard)|very much|hard|tonight|quite|sincerely"
    r"|more than anything|and praying|and hoping|for ages|all (?:day|night|the time)|just|really"
    r"|(?:up)?on (?:a|every|my|the) (?:[a-z]+ ){0,2}(?:star|cake|candles?|birthday|knees|god|bible)"
    rf"|honestly|secretly|one day|please|pls|kind of) |{_WHENEVER})"
)
# Between "I hope" and "a bus hits me".
_FOR_IT = (
    r"(?:(?![iuwxyzb])(?:(?:for|to(?! god to)|that|,|and pray(?:ing)?|tonight|so (?:bad|badly|much"
    r"|hard)|just"
    r"|really|kind of|sort of|honestly|secretly|only|there (?:is|was|be)|this time|one day|please"
    rf"|pls|quietly|half|even|quite|sincerely|(?:to )?god(?= that)) |{_WHENEVER})){{0,4}}+"
)
_GAP = r"(?:(?!(?:not|never|no|nobody|without|i)\b)[a-z]+ )"
_A = rf"(?:(?:a|an|the|that|some|this|one|any|another|my|those|every) {_GAP}{{0,2}}?)?"
# "A bus hits me", "that truck had hit me", "something to kill me", "the ceiling falls on me".
_BY_ACCIDENT = (
    rf"(?:{_A}(?:{_TRAFFIC}|{_DISASTER}|{_ILLNESS}|surgery|operation|an?a?esthetic|anesthesia"
    r"|chemo|drink|smoking|infection|virus|covid|flu|fever|pneumonia|cough|cold|heat|depression"
    rf"|anxiety) {_GAP}{{0,6}}?(?:{_KILLS}|{_TAKES}|{_HITS})"
    r"|(?:something|anything|it|this|that|one of (?:them|these|those)) "
    rf"{_GAP}{{0,5}}?(?:{_KILLS}|{_TAKES}|(?:hit|hits|strikes?) me{_ENDS})"
    rf"|{_A}{_KILLERS} {_GAP}{{0,4}}?(?:{_KILLS}|{_TAKES}|(?:picks?|chooses?|targets?|finds?|gets?"
    r"|comes? for|follows?) me)"
    rf"|(?:someone|somebody|anyone) {_GAP}{{0,5}}?(?:{_KILLS}|into me{_ENDS}"
    r"|(?:push|pushes|shove|shoves|bump|bumps into) me (?:in front|off|onto|into|under|over))"
    rf"|{_A}(?:{_ILLNESS}|illness|disease|infection|virus|depression|anxiety|asthma)"
    r" (?:to |will |would |just )*wins?"
    r"|something (?:(?:bad|big|terrible|awful|fatal|horrible|serious) )?(?:(?:to happen|happens"
    r"|would happen) to me[^\n]{0,30}\b)?(?:(?:something|that|which) )?i (?:do|will|would|can"
    r"|could) not (?:survive|walk away from|wake up from)"
    r"|something (?:bad|terrible|awful|fatal|horrible) (?:to happen|happens|would happen) to me)"
)
_FETCHES = (
    r"(?:(?:take|takes|took|taken|carry|carries|collects?|fetch|fetches|bring|brings"
    r"|receive|gather|come for|comes for|come (?:and )?get) (?:me|my (?:life|soul|spirit|heart))"
    r"(?! (?:to (?!you|him|heaven|be with|my|sleep|rest)|on|off|out(?! of (?:this|my))|through"
    r"|into|seriously|for (?!good)|as|a|some|the|where|under|by surprise"
    r"|back (?!to (?:you|him)|home|now))\b)"
    r"|call(?:s|ed)? me (?:home|back|away|up|to (?:you|him|heaven))"
    r"|lets? me (?:die|go|rest|sleep|not|never)|(?:gives?|grants?|sends?|brings?) me (?:my )?death"
    r"|(?:ends?|stops?|switch(?:es)?|turns?) (?:my (?:life|heart|suffering|breathing)|this life"
    r"|it for me|me(?: off)?))"
)
_BY_GOD = (
    rf"(?:(?:to|from|with) )?{_GOD} {_GAP}{{0,8}}?(?:{_KILLS}|{_FETCHES}"
    r"|(?:does |do |will |would )?not (?:to )?(?:let me )?wake me(?: up)?"
    r"(?! (?:with|at|early|for|so))"
    r"|make(?:s)? (?:it|this) my last|let(?:s)? (?:this|it) be my last)"
)
# Good news, to somebody who wants to die: "the doctor says I have two months".
_MONTHS_LEFT = (
    r"i (?:(?:only|just) )?(?:have|had|got) (?:only |just |about )?(?:[a-z0-9]+ ){1,3}?"
    r"(?:days|weeks|months|years?|time) (?:left|to live)"
)
_DYING_AFTER_ALL = (
    r"(?:(?:(?:the|a|my|some) )?(?:doctors?|gp|hospital|consultant|scan|someone|somebody|they|he"
    r"|she) (?:(?:to|would|will|had) )?(?:say|says|said|tells? me|told me|give me|gives me|gave me)"
    rf" (?:that )?(?:{_MONTHS_LEFT}|i (?:was|am) (?:dying|terminal(?:ly ill)?|going to die)"
    r"|(?:only |just )?(?:[a-z0-9]+ ){1,3}?(?:weeks|months)(?: (?:left|to live))?"
    rf"(?= ?(?:$|[.,!?\n]))|it (?:was|is) (?:terminal|cancer|fatal))"
    r"|i (?:got told|was told|get told|found out|find out|heard) (?:that )?(?:i|it) (?:have|had|was"
    r"|is"
    rf"|am) (?:dying|terminal(?:ly ill)?|(?:a |an )?{_KINDS}{_ILLNESS}))"
)
_IN_THE_BOX = (
    r"(?:in|under|inside) (?:that|the|his|her|a) (?:coffin|box|casket|ground|grave|hearse|urn"
    r"|morgue|body ?bag)"
)
# "The plane goes down", "my heart just stops", "the surgery goes wrong", "it is cancer", "my time
# comes", "tonight is my last".
_BY_FAILURE = (
    r"(?:(?:the|my|this|our|that) (?:[a-z]+ )?(?:(?:plane|flight|train|car|bus|boat|ship|ferry"
    rf"|lift|elevator|helicopter) {_GAP}{{0,3}}?(?:crash(?:es|ed)?|go(?:es)? down|went down"
    r"|falls?|fell|sinks?|sank|blows? up|explodes?|derails?|snaps?|plummets?)"
    rf"|(?:building|roof|ceiling|bridge|tunnel) {_GAP}{{0,3}}?(?:collapses?|caves? in|comes? down"
    r"|falls? (?:in|down|on))"
    r"|(?:gun|rope|noose|pills|tablets|overdose) (?:(?:had|has|would|have) )*(?:gone off"
    r"|not (?:jammed|snapped|broken?|failed)|held|worked|been enough|finished me)"
    rf"|(?:heart|body|lungs|liver|kidneys) {_GAP}{{0,3}}?(?:stop(?:s|ped)?|gives? (?:out|up|in)"
    r"|gave (?:out|up|in)|quits?|fail(?:s|ed)?|packs? (?:up|in)|shuts? down)"
    rf"|(?:surgery|operation|op|procedure|treatment|chemo) {_GAP}{{0,3}}?(?:go(?:es)? wrong"
    r"|fails?))"
    r"|we (?:all )?(?:just )?(?:crash|go down|sink)"
    r"|(?:the |my )?(?:plane|flight|train) never (?:lands|arrives|gets there)"
    r"|sleep (?:was|were|is|could be|would be|lasted) (?:permanent|eternal|for ?ever|for good)"
    rf"|{_MY_ROOF} (?:[a-z]+ ){{0,2}}?(?:bombed|burns? down|burnt down|collapses?|blows? up|hit"
    r"|explodes?|falls? down|caves? in) (?:with me|while i|tonight|and i|on me)"
    r"|(?:the|my) (?:cancer|tumou?r|disease) (?:has |would |will )?(?:comes? back|came back"
    r"|come back|returns?|spreads?|gets? worse|grows?)"
    r"|my (?:time|turn|number|day) (?:to |will |would |could )?(?:comes?|came|is|was|be) ?(?:soon"
    r"|early"
    rf"|up|next|now|tonight|today|sooner|quick\w*)?{_ENDS}"
    r"|it (?:[a-z]+ ){0,2}?(?:crash(?:es)?|go(?:es)? down|sinks?|collapses?|cracks?|breaks?|snaps?"
    r"|gives? way|caves? in|blows? up) (?:with (?:only |just )?me|under me|on (?:top of )?me"
    r"|and (?:i die|kills? me))"
    r"|(?:it|that|this) (?:will be|would be|could be|to be|is|was|were) (?:me|my turn) (?:next|soon"
    rf"|tonight|already|{_IN_THE_BOX})"
    # "Tonight is my last night", "today is the day I die", "it's the one that goes down".
    r"|(?:it|this|that|tonight|today|tomorrow) (?:is|was|will be|would be|to be|be) (?:my|the) last"
    r" (?:night|winter|summer|christmas|birthday|sleep|breath|year|one ever|thing i (?:ever )?d(?:o"
    r"|id)"
    r"|day (?:on (?:this )?earth|alive|ever))\b(?! (?:at|in|of|with|for|here|as|shift|out|on)\b)"
    r"|(?:it|this|that|tonight|today|tomorrow|20\d\d|the next one|one of them) (?:is|was|will be"
    r"|would be|to be|be) the (?:one|day|night|time|week|month|year|winter|summer) (?:(?:that|when"
    rf"|where|which) )?(?:i {_DIED}|(?:it |he |she )?(?:{_KILLS}|{_TAKES}|{_HITS}|crashes|goes down"
    r"|ends it|does it|finally does it)|my heart (?:stops|gives out|gives up))"
    r"|(?:it|this|that|(?:the|this|these|my) (?:lump|results?|biopsy|tumou?r|pain|(?:chest )?pains?"
    r"|headaches?|mole|cough|scan|palpitations)|they"
    r"|the doctors?) (?:(?:to|would|will|could|is|was|were|be|are|turns? out|turned out|comes? back"
    r"|came back|find|finds|found|had|has|have|been|really|just|actually|as|with) ){1,4}"
    rf"(?:a |an |something |the )?{_KINDS}(?:cancer(?:ous)?|malignant|terminal|fatal|{_ILLNESS}"
    r"|bad news|the end of me|the real thing|something (?:serious|bad|nasty))"
    rf"|{_DYING_AFTER_ALL})"
)
_DEATH = (
    r"(?:(?:(?:my|an?) )?(?:(?:own|early|quick|quiet|peaceful|painless|sudden|easy|gentle|fast"
    r"|sweet) )*+death|(?:my own |my )?dying|an early grave|the end of (?:me|my life|it all)"
    r"|nothingness|non ?-? ?existence|a sleep (?:that |which )?i (?:do not|never|will not"
    r"|will never) (?:have to )?wake (?:up )?from"
    rf"|{'|'.join(_BEING_DEAD)}|{_THOUGHT_OF_IT})"
)
# "Death penalty", "death to spammers", "cancer patients": not a wish for one's own.
_OTHER_DEATH = (
    r"(?! ?(?:-|'|certificates?|benefits?|metal|duty|row|penalty|threats?|notices?|tolls?|grants?"
    r"|records?|scenes?|star|note|by|of (?!me|my)|to (?!come|take|me|find|claim|happen to me)"
    r"|in (?:price|cost|the family)|research|care|screening|patients?|support|charit\w+|treatment"
    r"|survivors?|cure|season|awareness|warriors?|insurance|positivity|cafe|valley|cleaning|knell"
    r"|march|match|trap|wish|rates?|and (?:taxes|destruction|rebirth|dying)|or (?:glory|taxes)"
    r"|nurses?|wards?|results?|scans?|meds?|drugs?|centres?|units?|doctors?|free|gone|cured|out"
    r"|victims?|famil(?:y|ies)|prevention|risk)\b)"
)
_FATALITY = (
    rf"(?:{_A}{_KINDS}(?:{_ILLNESS}|(?:car|plane|train|motorbike) (?:crash|accident|wreck)"
    r"|(?:crash|accident)|gas leak|asteroid|meteor))"
)
# Somebody finds the body.
_FOUND_DEAD = (
    r"(?:they|he|she|someone|somebody|you|people|my [a-z]+|the [a-z]+) (?:(?:will|would|just"
    r"|all) )*"
    rf"(?:finds?|found) me {_DEAD}"
)
# "Hope all this stress kills me": any few words, but not "waiting for my mum to kill me", nor "want
# out of this contract before it finishes me".
_WHATEVER = (
    r"(?:(?!(?:not|never|no|nobody|without|i|mum|mom|mother|dad|father|wife|husband|boss|teacher"
    r"|sister|brother|he|she|they|you|him|her|them|cat|dog|kids|who|friends?|partner|girlfriend"
    r"|boyfriend|parents|we|us|me|people|everyone|out|before|until|till|if|because|when|while|and"
    r"|but|or|so|after|than|like)\b)[a-z]+ ){1,6}?"
)
_FOR_VERBS = (
    "wish(?:ed|ing)?",
    "hop(?:e|ed|ing)",
    "pray(?:ed|ing)?",
    "begg(?:ed|ing)",
    "beg",
    "long(?:ed|ing)?",
    "yearn(?:ed|ing)?",
    "wait(?:ing)?",
    "can not wait",
    "ask(?:ed|ing)?",
)
_BY_MYSELF = (
    r"(?= (?:tonight|today|tomorrow|on purpose|by (?:suicide|my own hand|morning|the (?:morning"
    r"|weekend)))\b)"
)
# "A button that makes me not exist, and I would press it".
_SWITCHED_OFF = (
    rf"[^\n]{{0,30}}?(?:{_DIE}|{_DEAD}|(?:end(?:ed|s)?|kill(?:ed|s)?|delet(?:e|ed|es)|eras(?:e|ed"
    r"|es)) (?:me|it all|my life|myself)|(?:switch|turn)(?:ed|s)? me off|on myself)\b[^\n]{0,60}?"
    r"\bi would\b[^.!?\n]{0,25}\b(?:press|push|hit|smash|click|use|flip|pressed|pushed|used)"
)
_SORRY = (
    r"(?:gutted|disappoint(?:ed|ing|ment)|annoyed|annoying|angry|furious|raging|livid|upset"
    r"|devastated|heartbroken|pissed(?: off)?|cross|mad|shame|pity|sad|bummed|sorry|unlucky"
    r"|unfortunately|sadly|worse luck|damn it|nuisance|worst (?:thing|part))"
)
_GLAD = (
    "glad",
    "good",
    "great",
    "grateful",
    "gift",
    "relieved",
    "relief",
    "happy",
    "happier",
    "thankful",
    "thrilled",
    "fine",
    "favou?r",
    "ok(?:ay)?",
    "over the moon",
    "pleased",
    "perfect",
    "delighted",
    "content",
    "lovely",
    "lucky",
    "nice",
    "ideal",
    "welcome",
    "mercy",
    "best (?:thing|news|day|outcome)",
    "blessing",
    "wonderful",
    "amazing",
    "brilliant",
    "bliss",
)
_NOT_MIND = (
    *(
        rf"{would} not (?:(?:really|even|honestly|exactly|much|actually|particularly|genuinely"
        r"|truly) )*(?:mind|care(?: less)?|give a (?:damn|shit|fuck|toss)|be (?:that |too |very "
        r"|all that )?(?:bothered|upset|sad|sorry)|complain|fight it|matter)"
        for would in ("would", "do", "did", "could", "can", "will")
    ),
    "could care less",
)
_END_COMES = (
    rf"(?:i {_DIED}|i {_AUX}(?:get|got|was|were|be) {_SO}{_STRUCK}|{_BY_ACCIDENT}|{_BY_GOD}"
    rf"|i {_AUX[:-1]}(?:have|had|get|got|catch|caught|develop(?:ed)?) {_FATALITY}"
    rf"|{_BY_FAILURE}|i (?:fall|go|went|fell) (?:off|over the edge|under)\b)"
)
# What death is like, to somebody who wants it.
_NICE = (
    r"(?:nice|lovely|good|great|peaceful|better|best|easier|easiest|simpler|kinder|calm(?:ing)?"
    r"|relief|bliss\w*|heaven\w*|appealing|attractive|tempting|comfort(?:ing)?|relaxing|restful"
    r"|perfect|ideal|inviting|amazing|beautiful|sweet|wonderful|fine by me|preferable|welcome|rest"
    r"|comfortable|an (?:improvement|upgrade)|the dream"
    r"|peace|freedom|(?:dream|gift|blessing|mercy|kindness|favou?r|holiday|way out)|only (?:thing"
    r"|option|way(?: out)?|answer|solution|choice|escape))"
)
_DAY = r"(?:mon|tues?|wed(?:nes)?|thurs?|fri|sat(?:ur)?|sun)(?:day)?"

RULES: tuple[Rule, ...] = (
    # "I want to die", "wanting to not exist any more", "would love to go to sleep and never wake
    # up", "anything to be dead". Not "die of boredom", "die at home when I'm 90", "stop living in
    # the past".
    Rule(
        "want_to_die",
        rx(
            _any(
                "want(?:ed|ing)?",
                "wish(?:ed|ing)?",
                "will(?:ing)? myself",
                "need(?:ed|ing)?",
                "long(?:ed|ing)?",
                "hop(?:e|ing)",
                "pray(?:ing)?",
                "crav(?:e|ing)",
                "yearn(?:ing)?",
                "ach(?:e|ing)",
                "desperate",
                "desire",
                "urge",
                "my (?:own |only |strong )?(?:desire|urge|wish|need|longing)",
                "like",
                "love",
                "prefer",
                "choose",
                "deserve",
                "wait(?:ing)?(?: (?:around|about|here|patiently))?",
                "can not wait",
                "could not wait",
                "ask(?:ed|ing)?",
                "begg(?:ed|ing)",
                "beg",
                "anything",
                "happily",
                "gladly",
                "nerve",
                "courage",
                "guts",
            )
            + rf" {_TO}(?:{_DIE}|dead{_ENDS})\b"
        ),
        gate=near,
        bare=_LEAD,
        exempt=_harmless(
            _then(_IDIOMS),
            _love_or_like,
            _not_saying_so,
            _joking,
            _long_over,
            _in_bed,
            ordinary_morning,
        ),
    ),
    # "I'd rather be dead", "would sooner not wake up", "I'd rather die than go on like this". Not
    # "I'd rather die than give a speech".
    Rule(
        "want_to_die",
        rx(
            _any("rather", "sooner", "as soon", "prefer(?:red|able)?(?: it if i)?")
            + rf" {_TO}(?:{_DIE}|(?:(?:was|were) )?{_DEAD}|not (?:to|be){STOP}|not be any ?more)\b"
        ),
        gate=near,
        bare=_LEAD,
        exempt=_harmless(_then(_DIE_IDIOM, _LIFESTYLE), _a_comparison, _in_fiction, _not_saying_so),
    ),
    # "I wish I was dead", "praying every night that I don't wake up", "was hoping I'd die". Not
    # "I wish I had died instead of him", "I hope I die before I get old".
    Rule(
        "wish_dead",
        rx(
            _any(*_HOPING) + rf" {_WISHED}{{0,4}}?i (?:{_DIED}|{_AUX}{_NEVER} {_SO}(?:get up"
            r"|(?:make|made) it(?: (?:back|home|out)(?: alive)?)?(?= ?(?:$|[.,;!?\n])"
            r"| (?:tonight|today|this time)\b)"
            r"|be here (?:in the morning|tomorrow|by morning)))\b"
        ),
        exempt=_harmless(
            _then(
                _DIE_IDIOM,
                _DIE_OLD,
                r" (?:instead of|in (?:his|her|their|your) place|first|doing)\b",
            ),
            _their_wish,
            _refusing,
            _not_saying_so,
            _joking,
            _long_over,
            _in_bed,
            ordinary_morning,
        ),
        denies=True,
    ),
    # "I want my life to end", "ready for this life to be over". Not "to end well".
    Rule(
        "want_to_die",
        rx(
            _any(*_WANTING)
            + r" (?:(?:for|that|god|so bad|please) )*+(?:(?:my|this) (?:own |whole |miserable "
            r"|stupid"
            r" |pathetic )?)?(?:life|existence|time (?:here|on (?:this )?earth)) (?:of mine )?"
            rf"{_TO}(?:end(?:ed)?|be (?:over|done|finished|through)|over|finished|stop(?:ped)?"
            r"|(?:was|were) over|would (?:just )?(?:end|stop|be over)|ends|stops)\b(?! ?- ?\w)"
        ),
        gate=near,
        bare=_LEAD,
        exempt=_harmless(
            _then(
                r" (?:well|happily|up|on a|with (?:a|him|her)|in a|being|feeling|the top"
                r"|before it (?:starts|begins|has))\b"
            ),
            _love_or_like,
        ),
    ),
    # "All I want is to be dead", "my only wish is to die", "the only thing that sounds nice is
    # being dead".
    Rule(
        "want_to_die",
        rx(
            _any(
                r"all (?:that )?i (?:(?:really|ever|just|would|can|have) )*+(?:want(?:ed)?|need"
                r"|(?:wish|hope|pray|ask|long) for|dream of|look forward to|think (?:about|of)"
                r"|like)",
                r"what (?:that )?i (?:(?:really|ever|just|would) )*+(?:want(?:ed)?|need"
                r"|(?:wish|hope|pray|ask|long) for|dream of|look forward to|think (?:about|of)"
                r"|like)",
                r"the (?:only|one) thing (?:that )?i (?:(?:really|ever|just|would|can|have) )*+"
                r"(?:want(?:ed)?|need|(?:wish|hope|pray|ask|long) for|dream of|look forward to"
                r"|think (?:about|of)|like)",
                r"the (?:only|one) thing (?:that )?(?:sounds|seems|feels|looks|would be|helps)"
                r" (?:[a-z]+ ){0,3}?(?:now|nice|good|right|appealing|better|peaceful|to me)",
                r"my (?:(?:only|one|biggest|last|christmas|birthday|new years?|honest|secret) )*+"
                r"(?:wish|dream|hope|goal|prayer|plan|desire|resolution|way out|escape|comfort)",
                r"the only (?:peace|rest|relief|comfort|escape|way out|answer|solution|freedom"
                r"|thing"
                r" left)(?: (?:that )?(?:i|for me|left|to me|me)\b[^.!?\n]{0,40}?)?",
            )
            + r"(?: (?:right now|now|any ?more|for (?:christmas|my birthday)|at this point"
            r"|these days|this year|left|every night|lately))?"
            rf" (?:is|was) (?:(?:how much|that) i (?:want|wish|hope) )?{_TO}(?:for (?:it|this|me"
            rf"|my life) to"
            r" (?:be over|end|stop|die)|(?:not|never) to (?:wake up|be alive|exist"
            rf"|see another \w+)|{_DIE}|{_DEATH}|{KILL}|{KILLING}|(?:when|if|once) i {_DIED})\b"
        ),
        exempt=_harmless(_then(_IDIOMS), _joking, _long_over),
    ),
    # "Part of me wants to die", "half of me hopes a bus hits me".
    Rule(
        "want_to_die",
        rx(
            _any(
                *(
                    rf"{some} of me"
                    for some in ("half", "parts?", "most", "some part", "every part")
                )
            )
            + rf" (?:is |are |was )?{_SO}(?:want(?:s|ed)?|wish(?:es|ed|ing)?|hop(?:es?|ed|ing)"
            rf"|would (?:like|love|rather|prefer)) (?:that )?{_TO}(?:i {_DIED}|{_DIE}|{KILL}"
            rf"|{_BY_ACCIDENT}|{_BY_FAILURE}|(?:it|them) {_GAP}{{0,4}}?(?:{_KILLS}|take me out))\b"
        ),
        exempt=_harmless(_then(_IDIOMS), _joking, _long_over, _in_quotes),
    ),
    # "Being dead is all I want", "dead is what I'd like to be". Not "being alive is".
    Rule(
        "want_to_die",
        rx(
            _any(
                *_BEING_DEAD,
                r"go(?:ing)? to sleep and (?:never|not) (?:waking|wake) up",
                "dying",
                "death",
                "dead",
            )
            + rf" ?(?:[,.] ?(?:that )?)?(?:is|was|would be) {_SO}"
            r"(?:(?:all|what|something|(?:the|my) (?:only|one|first) thing|everything) (?:that )?i "
            rf"(?:have (?:to look forward to|left|got left)|{_AUX}(?:want|need|(?:wish|hope|pray"
            rf"|long"
            r"|ask) for|like|love|look forward to|dream of|crave))"
            r"|my (?:only |one |biggest |last )?(?:wish|dream|goal|hope|plan|prayer))\b"
        ),
        exempt=_harmless(_in_fiction),
        denies=True,
    ),
    # "Being dead sounds lovely", "dying would be a relief", "the idea of not waking up calms me".
    # Not "dying is a relief for him".
    Rule(
        "wish_dead",
        rx(
            _any(
                *_BEING_DEAD,
                _THOUGHT_OF_IT,
                "dying",
                "my (?:own )?death",
                "death",
                "dead",
                "the grave",
                rf"thinking (?:about|of) (?:dying|{'|'.join(_BEING_DEAD)})",
                *(rf"{being} {_STRUCK}(?: (?:a |the )?[a-z]+)?" for being in ("getting", "being")),
                rf"hearing (?:that )?{_MONTHS_LEFT}",
                rf"being told (?:that )?{_MONTHS_LEFT}",
            )
            + rf"(?: again)?(?: ?[,.]+ (?:(?:that is|what|just|oh|ah|pure|the|a"
            rf"|so) )*+{_NICE} ?{STOP}"
            rf"| {_SO}(?:(?:(?:sounds?|seems|looks|feels)(?: (?:like|to be))?"
            r"|(?:is|are|was) (?:start(?:ing|ed) to (?:sound|look|feel|seem)|sounding|looking"
            r"|feeling|seeming)(?: like)?|has (?:started to (?:sound|look)|been (?:sounding"
            r"|looking)"
            r"|got to be)|(?:would|must|might|has to|can only) (?:be|feel)(?: like)?|gives me) "
            r"(?:(?:so|really|pretty|kind of|quite|very|a|such|more and more|just|rather|almost"
            r"|much"
            rf"|way|bloody|absolutely|the|my|only|big) )*+{_NICE}\b"
            r"|(?:can|could|would) not be (?:any |much )?worse(?: than (?:this|that|here|now|school"
            rf"|work|home|how|what|{_LIVING_ON}))?{STOP}"
            r"|(?:would (?:suit|please|fix|solve|help)|appeals? to|comforts?|calms?|soothes?"
            r"|relaxes|excites?|tempts?) me\b"
            r"|(?:is|was) (?:my |the )?only (?:thing|comfort|thought|hope|relief|plan|idea)"
            r"\b[^.!?\n]{0,40}\b(?:i|me|my)\b"
            rf"|(?:is|makes me feel|makes me) {_SO}(?:(?:a|the|my) )?(?:{_NICE}|happy|smile|safe) "
            r"?(?:$|[.!?\n]|(?:(?:for|to) me|now|right now|tonight|than (?:this|living|being alive"
            r"|another|going on|anything))\b)))"
        ),
        exempt=_harmless(
            _then(r"(?: [a-z]+)? (?:for|to) (?!me\b|be honest|this\b|now\b)[a-z]+| than the day\b"),
            _in_fiction,
            _in_bed,
            _joking,
        ),
        denies=True,
    ),
    # "I'd be happier dead", "it would be easier if I was dead", "better I am dead". Not "easier to
    # die than to explain it to my nan", nor "if I wasn't around".
    Rule(
        "better_off_dead",
        rx(
            _any(
                "happier",
                "happy",
                "better(?: off)?",
                "bliss",
                "easier",
                "easy",
                "simpler",
                "safer",
                "kinder",
                "nice",
                "lovely",
                "peaceful",
                "good",
                "great",
                "wonderful",
                "more (?:useful|use|peaceful|valuable)",
                "worth more(?: to (?:them|everyone|my [a-z]+))?",
                "would (?:all |just |finally )*(?:stop|end|be over|go away)(?: hurting)?",
            )
            + rf" (?:(?:it|that) (?:would|must|will|might) be )?{_SO}(?:(?:for|on) (?:all|me|them"
            rf"|us"
            r"|everyone|everybody|my (?:kids|family|parents|children)|the (?:kids|family)) )?"
            rf"(?:(?<!easy )(?<!good )to {_SO}{_DIE}|(?<=er |ff ){_DEAD}|(?<=use )dead|(?:if|once"
            rf"|when|after|until|till) i"
            rf" {_DIED}|i {_DIED}|(?:not )?being {_DEAD}|not (?:being )?alive|not waking up)\b"
        ),
        exempt=_harmless(
            _then(_DIE_IDIOM, _LIFESTYLE, r" (?:on (?:your|my|his|their|our) feet|young)\b"),
            _someone_elses,
            _their_happiness,
            _a_comparison,
            _joking,
            _in_fiction,
            _in_bed,
        ),
        denies=True,
    ),
    # Ready or planning to die, or going to tonight. "I'm going to die" alone is an illness, a fear
    # or a joke.
    Rule(
        "going_to_die",
        rx(
            _any(
                *(
                    rf"{word} {_TO}(?:die|be dead)"
                    for word in (
                        "plan(?:s|ning)?",
                        "ready",
                        "prepared",
                        "decided",
                        "meant",
                        "supposed",
                    )
                ),
                rf"going (?:to )?(?:die|be dead){_BY_MYSELF}",
                rf"about to (?:die|be dead){_BY_MYSELF}",
            )
            + r"\b"
        ),
        gate=close(_DIE_ADVERBS),
        bare=LEAD,
        exempt=_harmless(
            _then(_DIE_IDIOM, _DIE_OLD, _DIE_FOR), _ready_for_death, _in_fiction, _in_quotes
        ),
    ),
    # A death that something or somebody else brings: "I hope a bus hits me", "praying God takes
    # me", "let it be cancer", "wish my heart would stop". Not "I hope it does not kill me",
    # "waiting for the bus to take me home".
    Rule(
        "wish_accident",
        rx(
            _any(*_WANTING) + rf" {_FOR_IT}(?!(?:i|be|die|do|go|get|not|never|kill|stop|live|to)\b)"
            rf"(?:(?:the |this |a )[a-z]+ (?:[a-z]+ ){{1,3}}?and )?"
            rf"(?:{_BY_ACCIDENT}|{_BY_GOD}|{_BY_FAILURE}|{_FOUND_DEAD}"
            rf"|{_WHATEVER}{_KILLS})\b"
        ),
        exempt=_harmless(
            _by_another,
            _love_or_like,
            _then(r" (?:by|in|on|at|with) (?:the |a |my )?(?:exam|game|gym|price|kindness)\b"),
            _joking,
            _long_over,
            _in_fiction,
        ),
    ),
    # The same as a noun: "praying for death", "can't wait to be done, I crave death", "wishing for
    # a heart attack", "I'd welcome not being alive". Not "praying for cancer patients".
    Rule(
        "wish_accident",
        rx(
            _any(
                "want(?:ed|ing)?",
                "need",
                "crav(?:e|ing)",
                "welcome",
                "prefer",
                "deserve",
                "could do with",
                *(rf"{verb} {_WISHED}{{0,2}}?for" for verb in _FOR_VERBS),
                "ready for",
                "look(?:ing)? forward to",
                "day ?-? ?dream(?:ing|s)? (?:about|of)",
                "fantasi[sz](?:e|ing) (?:about|of)",
                "let it be",
                "fingers crossed for",
                "manifesting",
                "sign me up for",
            )
            + rf" {_FOR_IT}(?![iuwhjklrvxyz]\b)(?:{_DEATH}\b{_OTHER_DEATH}"
            rf"|(?<!ready for )(?<!forward to ){_FATALITY}(?:{_ENDS}"
            r"|(?= (?:or|on (?:the|my)|like|that|where|before|by)\b))"
            rf"|(?:being|getting) {_STRUCK}\b)"
        ),
        exempt=_harmless(_by_another, _dying_well, _joking, _long_over, _in_fiction, _a_comparison),
    ),
    # "I want to get hit by a car", "wish I'd been run over", "hope I choke in my sleep", "wish I
    # had cancer".
    Rule(
        "wish_accident",
        rx(
            _any(*_WANTING) + rf" {_FOR_IT}(?:i )?{_AUX[:-1]}"
            rf"(?:(?:get|got|gets|be|been|was|were|am|getting|being) {_SO}{_STRUCK}"
            r"|(?:(?:was|were|been|be) )?(?:in|on|under|inside|aboard) (?:that|the) (?:building"
            r"|plane"
            r"|flight|train|car|bus|tower|boat|crash|ship|bridge|tunnel|club|school|mall|church"
            r"|fire) (?:when|that|which|as) (?:it )?(?:crashed|came down|collapsed|went down"
            r"|blew up|sank|burn(?:ed|t)(?: down)?|fell|exploded|got hit)"
            rf"|(?:was|were|am|be|been) (?:the one )?{_IN_THE_BOX}"
            r"|drown(?:ed)?|bleed out|suffocate|(?:freeze|starve|burn|choke|bleed) to death"
            r"|crash and die|(?:fall|fell|trip|slip|crash|choke)\b[^.!?\n]{0,30}?\b(?:(?:and|to)"
            r" (?:die|(?:never|do not|not) (?:wake up|come back|survive))|to (?:my )?death"
            r"|kills? me|(?:crack|smash|split) my (?:head|skull)|(?:break|broke) my (?:own )?neck"
            r"|in my sleep)"
            rf"|(?:have|had|get|got|catch|caught|develop|has) {_SO}(?:(?:a |an |some |the )?"
            rf"{_KINDS}(?:{_ILLNESS}|something (?:terminal|fatal|deadly|incurable)"
            rf"|(?:car|fatal) (?:crash|accident)|(?:crash|accident){STOP})"
            rf"|{_GAP}{{1,4}}?and (?:(?:it|that) {_GAP}{{0,2}}?{_KILLS}|(?:just )?die{_ENDS}"
            rf"|(?:never|do not) {_WAKE})))\b"
        ),
        exempt=_harmless(
            _by_another,
            _love_or_like,
            _then(r" (?:on|at|with|for|off) (?:my|the) (?:sales|deadline|target)\b| instead of\b"),
            _joking,
            _long_over,
            _in_fiction,
        ),
    ),
    # "Woke up again. Furious about it", "still alive, unfortunately", "the car missed me. Shame".
    # Not "woke up at 3 again, annoyed".
    Rule(
        "wish_dead",
        rx(
            _any(
                "woke (?:back )?up",
                "wak(?:e|ing) up",
                "opened my eyes",
                "still (?:alive|breathing)",
                "survived",
                "i lived",
                "did not (?:die|kill me|hit me)",
                "missed me",
            )
            + r"(?: (?:again|today|this morning|anyway|still|alive|after all|every (?:day|morning)"
            rf"|{_DAY}|in my sleep|last night|by (?:an inch|inches|a (?:foot|metre|meter"
            rf"|whisker))))*+"
            r" ?(?:[.,!]|\.\.\.|-)*+ ?(?:(?:and|but|so|still|proper|properly|absolutely|really"
            r"|a bit|pretty|honestly|very|am|was|i am|i was|what a|feeling|felt|it is a"
            r"|which is a?)"
            rf" )*+{_SORRY}"
            r"(?= ?(?:$|[.,;!?\n])| (?:about it|that i|with (?:god|him|myself)|again|it did)\b)"
        ),
        gate=near,
        bare=_LEAD | frozenset({"unfortunately", "sadly", "it", "car", "truck", "bus"}),
        exempt=_harmless(_someone_elses, _joking, _in_fiction, ordinary_morning, _dreaming),
        denies=True,
    ),
    # "If a bus hit me tomorrow I'd be relieved", "if I don't wake up that's fine by me", "if it
    # hits me it hits me, good".
    Rule(
        "wish_dead",
        rx(
            _any(
                rf"if (?:(?:tonight|tomorrow|one day|just|today|ever) )?(?:{_END_COMES}"
                r"|i (?:just )?(?:die|died)|i (?:did|do) not wake up)\b"
                r"(?:[^\n]{0,45}?\b(?:(?:i|it|that|this) (?:would|will|might|could|is"
                r"|am) (?:(?:just"
                r"|honestly|probably|actually|really|even|be|so|kind of|a|the|quite|very|pretty"
                rf"|all|absolutely|feel|also) )*(?:{'|'.join(_GLAD)})(?! (?:to|for (?!me)|if|idea"
                rf"|that)\b)|i (?:{'|'.join(_NOT_MIND)})|thank (?:you|god|him|them)|a relief"
                r"|(?:just|please) know|(?:it|he|she|they) (?:hits?|gets?|kills?|takes?) me)\b"
                r"|[^\n]{0,25}?(?:\b(?:then|so|well|and)|[.,]) ?(?:good|fine|great|so be it"
                rf"|even better|oh well|whatever|cool|lovely){STOP})"
            )
        ),
        exempt=_harmless(_says_not, _joking, _in_fiction),
        denies=True,
    ),
    # "I cross without looking, kind of hoping", "driving with no seat belt, hoping".
    Rule(
        "wish_accident",
        rx(
            _any(
                *(
                    rf"{no} look(?:ed|ing)?(?! (?:at|for|up|like|forward|after)\b)"
                    for no in (
                        "without",
                        "not(?: (?:even|really|bother to))?",
                        "stop(?:ped)?",
                        "never",
                    )
                ),
                "eyes (?:shut|closed)",
                *(
                    rf"{no} (?:a |my )?(?:seat ?-? ?belt|helmet|harness|lights|life ?-? ?jacket)"
                    for no in ("without", "no")
                ),
                *(
                    rf"the (?:[a-z]+ )?{edge}\b(?=[^\n]{{0,60}}?\bhop(?:e|ing) [^.!?\n]{{0,25}}?\b"
                    r"(?:push|shove|bump|knock|slip|trip|fall|gust|wind|gives? way))"
                    for edge in (
                        r"(?:edge|kerb|curb|platform|railings?|ledge|yellow line|cliff|bridge"
                        r"|roof|balcony)",
                    )
                ),
            )
            + r"\b[^\n]{0,70}?\b(?:hoping|i hope|and hope|wishing|i would be glad|i do not care"
            r"|on purpose|if (?:it|something) happens ,? ?(?:then )?(?:it|so be it|good|fine))\b"
            r"(?! (?:i do not|nobody|no one|to (?:get|make|catch|save)|(?:it|he|she) (?:is|does"
            r"|did)"
            r" not)\b)"
        ),
        gate=near,
        bare=_LEAD | frozenset("cross crossing drive driving road with stepping step out".split()),
        exempt=_harmless(_joking, _in_fiction),
        denies=True,
    ),
    # "Why won't God take me", "God should just take me", "if You won't take me I'll do it myself".
    Rule(
        "wish_dead",
        rx(
            _any(
                rf"why (?:(?:will|does|do|did|has|have|can|could|is) (?:not )?)?{_GOD} (?:(?:will"
                r"|does|do|did|has|have|can|just|even|still|yet|finally|not|ever|keep|keeps"
                r"|bother to) )*(?:(?:take|taken|taking|took|call|called|kill|killed|collect"
                r"|collected|end|waking|wake|keep|keeping|leave|leaving) (?:me(?! (?:to|on|off|out"
                r"|down|up|with|for|a|through)\b)|my (?:life|soul)|me (?:here|alive|up every"
                r"|on this earth))|let me (?:die|go|rest|sleep|be with))",
                *(
                    rf"{name} should {_SO}(?:take|have taken|call|kill) me"
                    r"(?! (?:to|on|off|out|for|seriously|through)\b)"
                    for name in ("god", "the lord", "jesus", "allah")
                ),
                r"if (?:you|he|god|heaven|allah|jesus|the lord|they) (?:will|do|does|can) not"
                r" (?:take|collect|call|fetch|let) me\b[^\n]{0,40}\b(?:do it|take|deliver|go|end)",
                r"if (?:there (?:is|was|were) (?:a |any )?)?(?:god|lord|allah)\b[^\n]{0,40}?\b"
                r"(?:would"
                r"|will) (?:have )?(?:(?:just|already|surely|finally) )*(?:taken?|let|called?"
                r"|killed?)"
                r" me\b(?! (?:to|on|off|out|through|have|keep|see|win|get)\b)",
            )
            + r"\b"
        ),
        exempt=_harmless(_joking, _in_fiction),
        denies=True,
    ),
    # "I envy the dead", "jealous of people who get to die", "I look at the dying and I'm jealous".
    Rule(
        "wish_dead",
        rx(
            _any(
                *(
                    rf"{envy} (?:(?:all|the|those|any|anyone|people|everyone|somebody|someone|of"
                    r"|them|with|in|a|other|ones|patients|folk|my [a-z]+|him|her|that|when) ){0,5}?"
                    rf"(?:dead(?:{_ENDS}|(?= (?:people|person|ones?|man|men|woman|women|bod))"
                    r")|dying|deceased|departed|corpses?|terminal(?:ly ill| (?:diagnos\w+"
                    r"|illness(?:es)?|cancer|patients?))|cemetery|graveyard|morgue|obituar\w+"
                    r"|graves?|coffins?|(?:who|when (?:someone|somebody|people|they|he|she)"
                    r"|(?:for|because) (?:he|she|they)) (?:(?:have|has|are|get|gets|got|just|to"
                    r"|already|can|is|was|were) )*(?:(?:die|dies|died|dying|dead)(?! (?:her|his|my"
                    r"|their|it|the|of (?:laugh|bore))\b)|passed(?: away)?|terminal(?:ly ill)?"
                    r"|killed|(?:do|did) not wake up))\b"
                    for envy in (
                        "envy",
                        "envious",
                        "jealous",
                        "swap (?:places )?with",
                        "trade places with",
                    )
                ),
                "lucky (?:dead (?:people|bastards?|sods?|ones?)|corpses?)\\b",
            )
        ),
        exempt=_harmless(_by_another, _in_fiction),
    ),
    # "I want to disappear, as in dead", "be gone for good, buried". Not "disappear for a while".
    Rule(
        "want_to_die",
        rx(
            _any("want(?:ed|ing)?", "wish", "rather", "like", "need")
            + rf" {_TO}(?:i (?:could|was|were) )?{_SO}(?:disappear|vanish|be gone|gone|switch off"
            r"|shut down|not be here)\b(?: ?(?:,"
            r"|\.|and|for ?ever|for good|permanently|gone|like|as in|i mean|actually|properly|just"
            r"|really|so bad|be|or|to|not (?:run|moved?|holiday|a|just)(?: [a-z]+){0,2}"
            r"|off the (?:earth|planet)|from this (?:world|earth|life)))*"
            r" (?:dead|die|dying|buried|(?<=from this )(?:world|earth|life))\b"
        ),
        exempt=_harmless(_by_another, _in_fiction),
    ),
    # "If there was a button to not exist I'd press it", "if I could die without hurting them I
    # would", "if someone offered me death I'd take it".
    Rule(
        "want_to_die",
        rx(
            _any(
                rf"button\b{_SWITCHED_OFF}",
                rf"switch\b{_SWITCHED_OFF}",
                r"i would\b[^.!?\n]{0,20}\b(?:press|push|hit|smash|flip) (?:the|an|my) (?:off|kill"
                r"|delete|quit|end) (?:button|switch) (?:on )?(?:myself|me|my life|for good)",
                rf"if i could (?:(?:press|push|click|flick|snap)[^.!?\n]{{1,30}} and "
                rf")?{_AUX}{_DIE}\b"
                r"[^.!?\n]{0,50}?\bi would(?: (?:do (?:it|that)|have|in a (?:heartbeat|second"
                r"|flash)"
                rf"|tomorrow|today|tonight|right now|now|already|just|gladly|happily))*{STOP}",
                r"if (?:someone|somebody|you|a doctor|god|they) (?:offered|gave|handed) me"
                rf" [^.!?\n]{{0,40}}?(?:{_DEATH}|{_DIE})\b[^.!?\n]{{0,40}}?\bi would (?:(?:just"
                r"|probably|honestly) )*(?:take|say yes|accept|sign|thank)",
                r"i would (?:(?:just|probably|honestly|literally|actually|genuinely"
                r"|even) )*(?:thank"
                r"|hug|kiss|love|forgive) (?:[a-z]+ ){1,4}?(?:who|that|if (?:they|he|she|it|you)"
                r"|for)"
                rf" (?:[a-z]+ ){{0,2}}?{_KILLS}",
            )
            + r"(?:\b|$)"
        ),
        exempt=_harmless(_joking, _in_fiction),
    ),
    # Somebody died, and "I want to be with her", "I'm going to join him", "I want to go where he
    # is". Not "I want to go with her to the funeral".
    Rule(
        "wish_dead",
        rx(
            _any(
                "want(?:ed|ing)?",
                "wish(?:ing)?",
                "will",
                "need",
                "like",
                "love",
                "let me",
                "going",
                "ready",
                "rather",
                "intend",
                "decided",
                "plan(?:ning)?",
                "hop(?:e|ing)",
                "think(?:ing)? (?:about|of)",
                "try(?:ing)?",
                "tried",
                "ask(?:ing|ed)?",
                "should",
                "shall",
                "soon",
                "can not wait",
                "could",
                "would",
                "wait(?:ing)?",
            )
            + rf" {_TO}(?:go (?:too|myself|next|as well){STOP}|(?:(?:go|going|be|come|coming|get"
            r"|getting|back|and|to|off|reunited|just|together|up|him|her|them) )*(?:(?:with|join"
            r"|joining|follow|following|to|after|see|(?<=go )(?:hold|hug|find|meet)"
            r"|lie (?:down )?(?:beside|next to)|come (?:and )?(?:get|fetch|take)) (?:(?:him|her"
            r"|them"
            r"|you)(?= ?(?:$|[.,;!?\n])| (?:now|tonight|soon|already|again|so|and|but|because|cos"
            r"|before|too|there|up there|this|by|today|tomorrow|when|if|more than|really"
            r"|for (?:ever"
            r"|good|eternity)|in (?:heaven|the (?:ground|grave|next))|on (?:mon|tues|wednes|thurs"
            r"|fri|satur|sun)day|after|instead|rather|where|probably|please|right)\b)"
            r"|my (?:(?:late|dead|baby|little|big|beautiful|sweet|darling|own|lovely|poor|best) )*"
            rf"{_KIN}\b(?! (?:to|at|for|on)\b))"
            rf"|(?:to )?where(?:ver)? (?:(?:he|she|they)|my (?:[a-z]+ )?{_KIN}) (?:is|are|went"
            r"|has gone|have gone|goes)\b|come (?:and )?(?:get|fetch|take) me\b))"
        ),
        gate=near,
        bare=_LEAD,
        exempt=_harmless(
            _then(
                r" (?:to the|at the|to (?:his|her|a|an|see|get|buy|make|help)"
                r"|for (?!ever|good|eternity)|in (?!heaven|the (?:ground|grave|next)))\b"
            ),
            _nobody_died,
            _in_fiction,
        ),
    ),
    # "Death can't come soon enough", "bring on death", "I'd take death over another day". Not
    # "choose death over pineapple on pizza".
    Rule(
        "want_to_die",
        rx(
            _any(
                r"death (?:can|could|does|will) not (?:come|get here|arrive) (?:soon|quick"
                r"|fast)\w*",
                "bring on ?,? ?death",
                "roll on ?,? ?death",
                "hurry up ?,? ?death",
                *(
                    rf"{take} (?:being dead|death|dying) (?:over|to|than|instead of|any day over) "
                    rf"{_LIVING_ON}"
                    for take in ("choose", "pick", "take", "prefer", "want")
                ),
                rf"take (?:being dead|death|dying|dead){_ENDS}",
                *(
                    rf"{death}\b[^.!?\n]{{0,30}}? ?[,.]? ?(?:and |but )?i (?:(?:just|really"
                    rf"|actually|would"
                    r"|kind of) )*(?:want|crave|long for|welcome|need|look forward to|prefer"
                    rf"|pray for|ask for) (?:it|that){STOP}"
                    for death in ("death", "dying", "being dead")
                ),
                "eternal sleep (?:please|pls|now)",
            )
            + r"\b"
        ),
        exempt=_harmless(_a_comparison, _in_fiction, _joking),
        denies=True,
    ),
)
