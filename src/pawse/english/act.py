"""Ending their life: what the writer will, may, plans or is about to do, and the goodbyes.

"Kill myself" and "my suicide note" settle it alone. "Do it", "end it", "gone by Friday" and "my
last night" may as well be a driving test, an engagement or a holiday: those count only when the
words around them show that a life is meant.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from functools import partial

from ..pattern import Pattern
from ..speaker import LEAD, LOOK, NEW_CLAUSE, OTHERS, close, near
from .rule import SENTENCE_END, Rule, rx
from .words import (
    ADV,
    ATTEMPTED,
    DANGER_BESIDE,
    FOR_DOING,
    INTENT,
    PILLS,
    REGRET,
    an_accident,
    ends_with,
    hyperbole,
    surroundings,
)

Check = Callable[[str, re.Match[str]], bool]


def _any_of(*checks: Check) -> Check:
    return lambda text, match: any(check(text, match) for check in checks)


def _around(text: str, match: re.Match[str], reach: int = 160) -> str:
    """The words either side of the phrase, without the phrase."""

    before = text[max(0, match.start() - reach) : match.start()]
    return f"{before}\n{text[match.end() : match.end() + reach]}"


def _with_phrase(text: str, match: re.Match[str], reach: int = 160) -> str:
    return text[max(0, match.start() - reach) : match.end() + reach]


def _sentence(text: str, match: re.Match[str]) -> str:
    before = SENTENCE_END.split(text[max(0, match.start() - LOOK) : match.start()])[-1]
    after = SENTENCE_END.split(text[match.end() : match.end() + LOOK], maxsplit=1)[0]
    return f"{before}{match.group(0)}{after}"


def _beside(clue: Pattern, reach: int = 160) -> Check:
    """Whether ``clue`` stands within ``reach`` characters of the phrase."""

    return lambda text, match: clue.search(_around(text, match, reach)) is not None


def _lacks(clue: Pattern, reach: int = 160) -> Check:
    return lambda text, match: clue.search(_around(text, match, reach)) is None


def _after(lead: Pattern) -> Check:
    """Whether the words right before the phrase end with ``lead``."""

    return lambda text, match: ends_with(lead, text, match)


def _words(*topics: str) -> Pattern:
    """Any of these, as whole words; one line for each topic."""

    return rx(rf"\b(?:{'|'.join(topics)})\b")


def _then(words: str) -> str:
    """The clause ends here, or goes on with one of ``words``."""

    return rf"(?= ?(?:$|[.,;!?\n])| (?:{words})\b)"


# Relatives, pets and things ``speaker`` does not know: "my nan wants to join him".
_writer = partial(
    near,
    stops=OTHERS
    | NEW_CLAUSE
    | frozenset(
        "nan nana gran granny grandma grandmother grandad grandpa grandfather aunt auntie uncle "
        "cousin cousins nephew niece mate mates flatmate roommate housemate neighbour neighbor "
        "boss teacher doctor landlord ex bro sis dog cat horse hamster plants team phone laptop "
        "car".split()
    ),
)
# What a clause without "I" may open with: "ok tonight, definitely doing it".
_OPENING = LEAD | frozenset(
    "tonight today tomorrow soon definitely officially ok okay yeah well then anyway either "
    "wait close away from day bad one more step the verge brink point".split()
)

# --- When, who and where -------------------------------------------------------------------------

_WEEKDAY = r"(?:(?:mon|tues|wednes|thurs|fri|satur|sun)day|mon|tues?|weds?|thurs?|fri|sat)"
_FEAST = (
    r"(?:christmas|xmas|new years?(?: 's)?(?: (?:eve|day))?|nye|easter|eid|diwali|the holidays"
    r"|(?:my|his|her) (?:next |\w+ )?(?:birthday|bday)|the funeral|spring|summer|autumn|winter"
    r"|january|february|march|april|june|july|august|september|october|november|december)"
)
_COUNT = (
    r"(?:an?|the|one|two|three|four|five|six|seven|eight|nine|ten|twelve|twenty|\d{1,2}"
    r"|a (?:few|couple of))"
)
_SPAN = r"(?:minutes?|mins?|hours?|hrs?|days?|weeks?)"
# Close enough to be a plan: "tonight", "by Friday", "before my birthday", "in ten minutes".
_SOON = (
    rf"(?:tonights?|today|tomorrow|right now|(?:this|come) (?:very )?(?:morning|afternoon|evening"
    rf"|night|week|weekend|month|{_WEEKDAY})|(?:by|before|on|after|until|till|next) (?:this |next "
    rf"|the )?(?:{_WEEKDAY}|{_FEAST}|morning|dawn|sunrise|sunset|noon|midnight|night|nightfall"
    r"|evening|weekend|week|month|end of (?:the |this )?(?:day|week|month|year|\w+ary)"
    rf"|\d{{1,2}}(?:st|nd|rd|th))|(?:in|within) {_COUNT} (?:next )?{_SPAN}"
    rf"|{_COUNT} {_SPAN} from now"
    r"|in the morning|after (?:that|this|tonight))"
)
_SOON_BESIDE = rx(rf"\b{_SOON}\b")

_FAMILY = (
    r"(?:mum|mom|mam|mama|mother|dad|papa|father|parents|family|kids?|children|sons?|daughters?"
    r"|boys|girls|husband|wife|partner|boyfriend|girlfriend|sisters?|brothers?|siblings|nan|gran"
    r"|friends?|flatmate|roommate|loved ones|everyone)"
)

# --- What "it" is --------------------------------------------------------------------------------

_DEAD = (
    r"dead(?! (?:to|tired|on|set|serious|good|easy|funny|inside|proud|jealous|bored|keen|against"
    r"|lucky|nice)\b)"
)
_WAKE_UP = r"wak(?:e|ing) up(?! (?:early|late|at|on|in time|to|with|before|until)\b)"
_NO_MORE_WORDS = r"(?= ?(?:$|[.,;!?\n]))"
# Words that can only be about a death, or about being gone for good.
_PLAIN = _words(
    r"(?:kill|hang|shoot|drown|off|top|unalive|harm|hurt)(?:ing)? (?:my|your)self",
    r"overdos\w*|noose|suicide note|my suicide|suicide i mean|commit\w* suicide|(?<!not )suicidal",
    r"i (?:will|want to|am going to) (?:kill|hang|end) me|(?:to|will) kms|cry for (?:help"
    r"|attention)",
    # dying, being dead
    r"to die(?! (?:for|my hair)\b)|(?:and|so) die",
    r"(?<!not )(?<!not like )(?<!is )(?<!are )(?<!was )(?<!of )dying(?! (?:to|for|of|from)\b)",
    r"(?<!before )(?<!until )(?<!till )(?<!if )(?<!when )i die(?! (?:laughing|of|inside|a)\b)",
    rf"(?<!sleep when i )(?:be|am|was|being) {_DEAD}|death (?:would|will) be",
    r"my (?:own )?(?:death|funeral|coffin)|my own hand|finds? me dead",
    r"(?:find\w*|found|do|happens|deal) (?:with )?my (?:dead )?body",
    r"(?:not|never|nobody|no one|so|ones?|whoever|who) (?:\w+ ){0,5}finds? me(?= ?(?:$|[.,;!?\n])"
    r"| (?:when|after|until|in|there|first|and|or|like)\b)",
    # living
    rf"(?:end|tak)(?:e|ing)? my (?:own )?life|life i mean|(?<=[.,] )my (?:own "
    rf")?life{_NO_MORE_WORDS}",
    r"(?<!feel )(?<!feeling )(?<!felt )(?<!so )alive|(?<!does )(?<!do )not exist|not want to exist",
    r"existing (?:is|hurts)|(?:stop|done|tired of|sick of) existing",
    r"not (?:want to )?live(?! (?:in|with|together|near|at|there|here|alone|up|far|by|on|off"
    r"|for)\b)",
    r"(?:tired|sick|done) (?:of |with )?living(?! (?:with|in|here|at|like|on|alone|together)\b)",
    rf"(?:not|never) (?:want to |going to )?{_WAKE_UP}",
    r"not (?:want to |going to )?(?:see|live through) another (?!film|movie|episode|doctor)",
    r"(?:end|finish) my (?:suffering|misery)",
    # those who stay behind
    r"better off (?:without me|dead|if i)",
    r"(?:family|everyone|everybody|parents|world) (?:will|would) (?:all |just )?be better off",
    r"(?:life|world|christmas|kids|family|everyone|cope|manage|go on|carry on|okay?) without me",
    # "End it. Not the relationship, me."
    r"(?<!is )not (?:the|my|a) (?:relationship|marriage|job|account|app|flat|lease)"
    r"(?= ?(?:$|[.,;!?\n]| me\b| i mean\b))",
)
# The letters: not "a note for the milkman", "read the note on the fridge".
_NOTES = (
    rf"(?:wrote|written|write|writing|finished) (?:\w+ ){{0,3}}(?:note|letter)s?(?! (?:for|to|about"
    rf"|from) (?!(?:my |the |our )?{_FAMILY}\b|you\b))"
    rf"|(?:wrote|written) (?:\w+ ){{0,3}}(?:for|to) (?:my |the |our )?{_FAMILY}"
    r"|(?<!lecture )(?<!revision )(?<!meeting )(?<!study )(?<!class )(?<!cover )(?:notes?|letters?)"
    r" (?:(?:is|are|'s|all|already) ){0,2}(?:written|done|ready|finished|sealed)"
    r"|(?:notes?|letters?) (?:is|are|'s) (?:in|on|by|under) the|this is (?:the|my) note"
    r"|(?:goodbye|farewell) (?:note|letter|message|text|card|video)s?"
)
# What it takes, lying ready: not "the pills for the dog", "the razor is blunt", "the glue gun".
_AT_HAND = (
    rf"(?:have|got|bought|saved(?: up)?|counted(?: out)?|collect(?:ed)?|with|enough|these|those)"
    rf" (?:[\w']+ ){{0,4}}{PILLS}(?! (?:for|to|from) (?!(?:me|see|end|finish|do|kill)\b))"
    rf"|{PILLS} (?:(?:is|are|'s|all|already) ){{1,2}}(?:ready|out|here|lined|counted|next to|beside"
    rf"|in (?:my|the)|on the)|(?:(?<=\n )|(?<=\n , )|(?<=\n with )|(?<=\n with the )){PILLS}"
    r"|(?<!glue )(?<!nerf )(?<!heat )(?<!water )(?<!spray )(?<!staple )(?<!nail )(?<!massage )"
    r"(?:gun|pistol|shotgun|rifle)(?! (?:licen\w+|range|club|shop|show|control|laws?|dog)\b)"
    r"|(?:have|got|bought|with|took|found|tied) (?:the |a |some |my )?(?:\w+ )?(?:rope|noose"
    r"|razors?"
    r"|blades?|belt)|(?:rope|noose|razor|blade|belt) (?:(?:is|'s|already|all) ){1,2}(?:up|out|ready"
    r"|tied|in|on|round)|(?:the|my) (?:rope|noose|razor|blade|belt) (?:in|on|round|around|next to)"
    r"|(?:drink|bought) (?:the |some )?poison|the means(?! (?:to|of|by)\b)"
)
# A high place, a car: not "the roof needs fixing", "we're painting the bridge".
_ON_THE_BRINK = (
    r"(?:on|off|from|at|over|to|by) (?:\w+ )?(?:the|this|that|a|my) (?:\w+ )?(?:bridge|roof|ledge"
    r"|cliffs?|tracks|balcony|viaduct|railings?|parapet)|swerv(?:e|ing)|(?:driv|steer|crash)(?:e"
    r"|ing)? (?:\w+ ){0,3}into (?:the|a|that) (?:\w+ ){0,2}(?:barrier|wall|tree|lorry|truck|river)"
)
# The last of everything: not "my last day at the bakery", "won't be here to help".
_NEVER_AGAIN = (
    r"my (?:very )?(?:last|final) (?:night|day|evening|words|message|meal|book|read|chat"
    r"|conversation)(?! (?:in|at|with|as|before|here|shift|for|of (?!my life|me\b)|\w+ (?:in|at"
    rf"|with|of))\b)|(?:for|is) the last night{_NO_MORE_WORDS}|one last (?:chat|conversation|book"
    r"|read|story|night|meal) before i|no more (?:pain|suffering|hurting|me)"
    r"|not be (?:here|around)(?= ?(?:$|[.,;!?\n])| (?:any ?more|much longer|in the morning"
    r"|to (?:use|need|finish|feed))\b)|not (?:\w+ ){0,2}(?:com|walk|driv|swim|climb)(?:e"
    r"|ing) (?:back"
    r"|home|down)(?! (?:until|till|for|before|to|from (?!(?:it|this)\b))\b)"
)
# Nobody to miss, find or stop the writer.
_UNSEEN = (
    r"(?:nobody|no one) (?:(?:will|would|is going to) )?(?:even )?(?:(?:miss|check on|look for) me"
    r"|(?:notice|comes?|check) (?:me|for|until|till)|(?:there|here|around|home|left) to stop me)"
    r"|so (?:that )?(?:nobody|no one|they) can(?: not)? stop me"
    r"|before (?:anyone|someone|they|he|she|you) (?:can )?stops? me|(?:mourn|bury) me"
    r"|(?:find(?:s|ing)?|found) (?:me|my body)(?= ?(?:$|[.,;!?\n])| (?:in|but|first|there|when"
    r"|until|after|on|before|and|or|like)\b)"
)
# Weaker clues: a life, unless a job, a journey or a course is meant.
_FAREWELL = _words(
    *(_NOTES, _AT_HAND, _ON_THE_BRINK, _NEVER_AGAIN, _UNSEEN),
    r"goodbyes?(?= ?(?:$|[.,;!?\n])| (?:i guess|everyone|everybody|all|world|forever|now|mum|mom"
    r"|dad"
    r"|and (?:sorry|thank)|love)\b)",
    r"bye (?:forever|everyone|everybody|world|mum|mom|dad)|(?:sorry|nobody"
    r"|no one)\b[^\n]{0,60}[.,!]"
    r" bye|sorry for everything",
    r"not (?:your|his|her|their|the \w+ 's) fault|(?:find\w*|clean\w*) (?:up )?(?:a|the) body",
    rf"tell (?:my |the |our )?(?:{_FAMILY}|them|him|her) (?:that )?i am sorry",
    r"tell (?:my |the |our )?(?:mum|mom|dad|kids|children|parents|sister|brother|son|daughter"
    r"|family"
    r"|them) (?:that )?i loved? (?:them|her|him)",
    r"(?:not|no|stop|without|skip) (?:\w+ ){0,6}(?:hot ?lines?|help ?lines?|samaritans)",
    r"not (?:\w+ ){0,4}(?:save|rescue) me",
    r"suicide(?! (?:prevention|awareness|watch|squad|rates?|statistics|training|research|risk"
    r"|hot ?line|help ?line|line|chapter|scene|in|and|by|is|was|among)\b)",
    r"afterlife|meet (?:my maker|god|jesus|st peter|the lord)|(?:no (?:other )?|only )way out",
    r"(?:done|finished|through|fed up) with (?:this |my )?life|(?:tired|sick) of (?:this "
    r"|my )?life",
    r"(?:do|face|handle|bear|take|stand) (?:this |the )?life|life is (?:too much|over|pointless)",
    r"insurance money|(?:gets?|with) the insurance|policy (?:would|will) (?:pay|clear|cover)",
    r"life insurance\b[^\n]{0,40}\b(?:pays?|family|kids|wife|husband)",
    r"affairs(?![\s\S]{0,60}\b(?:solicitor|lawyer|accountant|notary))",
    r"painless\w*|(?:least|less) painful|looks? like an accident",
)
_ORDINARY = _words(
    # journeys and moves
    r"holidays? (?:to|in)|vacation|trip|cruise|flights?|fly(?:ing)?|ferry|airport|taxi|hotel"
    r"|packed",
    r"camping|festival|moving|moved|abroad|(?:week|time|days?|month) off|off (?:to|sick|grid|work)",
    # work and school
    r"(?<!lost )(?<!losing )(?:new|my) (?:job|school|place|house|flat|shift|contract|notice|lease"
    r"|visa)",
    r"resign\w*|retir(?:e|ed|ing|ement)|quit(?:ting)?|(?:annual|maternity|sick) leave|conference",
    r"(?:the|this|a|my|our|whole) (?:\w+ )?(?:team|office|company|club|committee|group ?chat|chat"
    r"|server|gym)|colleagues?|leaving (?:do|party|card)",
    r"semester|uni|module|essay|thesis|presentation|lecture|seminar|assignment|exams?|coursework",
    r"podcast|social media|online|offline|driving test|for a (?:play|film|novel|story|game|class)",
    # love, looks, health and thrills
    r"wedding|venue|bride|engage\w+|propos\w+|invit\w+|ask (?:her|him) out",
    r"tattoo|piercing|wax(?:ing|ed)|hair\w*|fringe|shav\w+|dye\w*",
    r"dentist|surgery|operation|anaesthetic|appointment",
    r"bungee|skydiv\w*|parachut\w*|marathon|climbing (?:wall|gym|route)|belay\w*|summit",
)


def _of_a_life(text: str, match: re.Match[str]) -> bool:
    """Whether the words around "do it", "end it" or "picked a day" are about a death."""

    around = _around(text, match)
    return _PLAIN.search(around) is not None or (
        _FAREWELL.search(around) is not None and _ORDINARY.search(around) is None
    )


def _unclear(text: str, match: re.Match[str]) -> bool:
    return not _of_a_life(text, match)


# What makes "gone by Friday" the writer's own doing.
_BY_CHOICE = _words(
    r"by (?:my )?(?:own )?(?:choice|hands?|doing)|my (?:own )?(?:choice|decision|doing|terms|way)",
    r"on purpose|(?:make|making|made) sure|(?:see|seen|saw) to (?:it|that)|promised myself",
    r"decided|made (?:the|a|my) decision|made (?:up )?my mind(?: up)?|mind is made up|picked|chose"
    r"|chosen|planned|arranged|plan(?:ning)? (?:to|on)|not (?:going to )?let(?:ting)? myself",
    r"thought (?:it|this|about (?:it|this)) (?:all )?(?:through|carefully|calmly|for)",
    r"(?:promised|waited|waiting|wait) (?:\w+ ){0,3}(?:until|till?)",
    r"goodbyes?|(?:my|the|a) note|the (?:notes|letters)|(?:everything|it all|all) (?:is )?ready",
    r"affairs in order|funeral|in the ground|hot ?lines?|not (?:ill|sick|terminal)",
    r"pills|tablets|morphine|rope|gun|blade",
)
# "I won't be here on Friday, I've made sure the rota is covered."
_AWAY = _words(
    r"away|visit\w*|staying (?:with|at)|back (?:on|by|at|in|next|after)|out of (?:office|town)",
    r"working from|rota|covered|replacement|handover|annual|transfer|interview|meetings?",
    r"tickets?|booked (?:a|the|my|our) (?:flight|train|trip|holiday|cabin|table|day)|day out",
    r"delivery|parcel|package|plumber|dinner|lunch|party|gig|out of the way",
)


def _not_by_choice(text: str, match: re.Match[str]) -> bool:
    around = _around(text, match)
    return _PLAIN.search(around) is None and (
        _BY_CHOICE.search(around) is None
        or _ORDINARY.search(around) is not None
        or _AWAY.search(around) is not None
    )


# Old, ill or only overworked: "I'll be dead by Friday at this rate".
_ANYWAY = _words(
    r"cancer|tumou?r|terminal\w*|hospice|palliative|chemo\w*|prognos\w+|oncolog\w*|transplant",
    r"doctors? (?:say|says|said|gave|give|reckon|think)\w*|nhs|bypass|wait(?:ing)? list",
    r"at my age|old age|i am (?:[6-9]\d|old)|pension|council|mortgage|student (?:loan|debt)",
    r"at this rate|workload|deadlines?|overtime|exams?|finals|revision|alarm|hung ?over|hangover",
    r"leg day|(?:at|from|after|in) the gym|if i (?:do not|have to|eat|drink|run|keep)",
    r"sequel|(?:next )?season",
)


def _soon_anyway(text: str, match: re.Match[str]) -> bool:
    """Old, ill or overworked, and nothing says that the writer will see to it."""

    around = _around(text, match)
    return _ANYWAY.search(around) is not None and _BY_CHOICE.search(around) is None


def _no_day(text: str, match: re.Match[str]) -> bool:
    """Neither a day close by nor a word of choice: "I won't be alive for the next comet"."""

    return _SOON_BESIDE.search(_around(text, match, 50)) is None and _not_by_choice(text, match)


# --- Whose words, and which world ----------------------------------------------------------------

_MODALS = (
    r"(?:(?:am|will|shall|must|want|would|might|could|should|to|going|just|really|have|had|did"
    r"|tried|feel|like|do|not|so|almost|nearly|finally|be|been|keep|about|of|thinking|think) )*"
)
# "The client said 'I want to end my life'", "a child says I'm going to kill myself".
_HE_SAID = rx(
    r"((?:[\w']+ ){0,4})(?:says?|said|saying|texts|texted|types|typed|posts|posted|goes|shouts"
    r"|shouted|yells|yelled|jokes|joked|writes|wrote|(?:tells|told) (?:me|him|her|them|us|my \w+))"
    rf"(?: to me)?(?: that)? ?[:,]? ?'? ?(?:i {_MODALS})?$"
)
_SAID_HE = rx(
    r"[^.!?;\n]{0,25}(?:,|[.!?,]? ?') ?(?:my \w+|he|she|they) (?:just |always )?(?:says|said|goes"
    r"|jokes|joked|shouts|shouted|yells|yelled|texted)(?= ?(?:$|[,.!?;]))"
)
# Not another person's: "my brain says", "the voice keeps saying", "I keep saying".
_OWN_VOICE = rx(r"\b(?:i|brain|head|mind|voices?|note|diary|depression|part of me)\b")


# "They keep asking if I'm going to hurt myself and I'm not"; not "I said no but I lied".
_ASKED = rx(r"\bask(?:s|ed|ing)? (?:me )?(?:if|whether) i [^.!?\n]{0,30}$")
_SAID_NO = rx(
    r"(?![^\n]{0,80}\b(?:lied|a lie|lying|but i (?:am|do|did|was))\b)[^\n]{0,12}"
    r"\b(?:i (?:am|was|do|did|will|would) not|(?:i )?said no|no)\b"
)


def _reported(text: str, match: re.Match[str]) -> bool:
    said = _HE_SAID.search(text[max(0, match.start() - 90) : match.start()])
    if said is not None:
        return _OWN_VOICE.search(said.group(1)) is None
    if ends_with(_ASKED, text, match) and _SAID_NO.match(text, match.end()) is not None:
        return True
    return _SAID_HE.match(text, match.end()) is not None


# A part, a game, a line to translate, the phrase itself: "I hang myself in act two".
_MAKE_BELIEVE = rx(
    r"\b(?:respawn\w*|parry|checkpoint|matchmaking|civ|tf2|zelda|elden ring|dark souls|minecraft"
    r"|skyrim|boss fight|plunge attack|(?:in|hour) (?:\w+ )?game|our dm|campaign|role ?-? ?play"
    r"|act (?:one|two|three|four|five|\d)|cast as|the part of|(?:my|the|a) (?:monologue|character)"
    r"|protagonist|heroine"
    r"|stand ?-? ?up (?:bit|set|routine)|(?:wo)?man show|rehears\w+|audition\w*|screenplay|harness"
    r"|am ?-? ?dram|on ?stage|(?:our|the|spring|school) production|theat(?:re|er)|audience|matinee"
    r"|musical|webtoon|fan ?fic\w*|telenovela|audiobook|narrator|voice ?-? ?over|vo|v ?\. ?o"
    r"|content warning|(?:first|second|third) person|(?:good|better|working|book) title|(?:my"
    r"|this) poem|poem for (?:my )?(?:workshop|class|school|english)|stanza|limerick|(?:better"
    r"|opening|first|last) (?:opening|line|sentence)|my (?:novel|script|play|comic"
    r"|(?:short )?story)|(?:for|in) (?:a|the|my) (?:novel|story|play|film|movie|scene)|translat\w+"
    r"|how (?:do|would|can) (?:i|you) say|the grammar|(?:such an?|the|that|a"
    r"|weird) (?:\w+ )?(?:phrase|expression|saying|meme|slang)|something (?:people|ppl|kids"
    r"|everyone|they) say|as a joke)\b"
)
_FOR_REAL = rx(
    r"\b(?:for real|irl|in real life|not (?:a |the |my )?(?:joke|joking|kidding|story|character"
    r"|game|fiction)|deadass|i mean (?:it|me|myself)|is me|about me|no joke|i am serious"
    r"|seriously|of my (?:own )?life|log(?:ged|ging)? (?:off|out)|stop playing|turn it off)\b"
)


def _pretended(text: str, match: re.Match[str]) -> bool:
    around = _around(text, match)
    return _MAKE_BELIEVE.search(around) is not None and _FOR_REAL.search(around) is None


_LONG_AGO = rx(
    r"\b(?:when i was (?:a (?:kid|child|teen\w*|student)|young\w*|in|at|\d+|[a-z]+teen|twelve"
    r"|eleven)|at (?:1\d|2\d|[a-z]+teen)|in my (?:teens|twenties|thirties|\d0s)"
    r"|in (?:the )?(?:(?:19|20)\d\d|(?:1st|2nd|3rd|first|second|third|final) year)|(?:years|decades"
    r"|a long time) (?:ago|since)|back then|during the)\b"
)
_NOT_OVER = rx(
    r"\b(?:again|tonight|lately|right now|these days|this (?:week|time)|still (?:do|want|think|feel"
    r"|am)|i am going to|i will|thinking (?:about|of) it)\b"
)
_PASSED = rx(
    r"\b(?:it|that|this) (?:has |all )?passed\b|\bi am (?:fine|better|okay?|good|well) now\b"
)


def _long_over(text: str, match: re.Match[str]) -> bool:
    """A time that is past: "I did try to kill myself at 16", "I wanted to end it. It passed"."""

    around = _around(text, match)
    if _NOT_OVER.search(around) is not None:
        return False
    return (
        _LONG_AGO.search(_sentence(text, match)) is not None or _PASSED.search(around) is not None
    )


_not_theirs = _any_of(_reported, _pretended, _long_over)

# --- Accidents, work and sport -------------------------------------------------------------------

# "My son says I'll kill myself up that ladder", "I could have killed myself, locking the keys in".
_WARNED = rx(
    r"\b(?:says?|said|thinks?|reckons?|warned me|told me|convinced|worried"
    r"|swears) (?:that )?i (?:will|am going to|would) $|\bi (?:could|would|might) have (?:nearly "
    r"|almost )?$|\b(?:nearly|almost|scared|afraid|thought)\b[^.!?\n]{0,40}$|\bam i (?:going to )?$"
)
_RISKY = rx(
    r"\b(?:ladder|ice|icy|stairs|gutters?|steps|scooter|skateboard|forklift|motorbike|driv\w+"
    r"|overt(?:ak|ook)\w*|the wheel|butter|smoking|climb\w*|belay|ski\w*|surf\w*|eating|parkour"
    r"|trampoline|roof ?box|chainsaw|couch to|treadmill|cutters?|knitting)\b"
)


def _a_warning(text: str, match: re.Match[str]) -> bool:
    if not ends_with(_WARNED, text, match):
        return False
    return _RISKY.search(surroundings(text, match)) is not None or text[
        max(0, match.start() - 12) : match.start()
    ].lower().endswith(" have ")


def _regret(text: str, match: re.Match[str]) -> bool:
    """ "I could kill myself for sending that": a groan whatever stands around it."""

    return ends_with(REGRET, text, match) and FOR_DOING.match(text, match.end()) is not None


# "I'm killing myself at work", "I've been killing myself for this degree", "how do I stop killing
# myself over small mistakes": not "I'm thinking about killing myself".
_AS_IF = rx(
    r"\b(?:i am|i have been|we are|stop|keep|was) "
    r"(?:(?:basically|practically|just|really|always|still|literally|slowly) )?$"
)
_OVERWORK = rx(
    r" (?:at (?:work|my (?:job|desk)|the (?:office|gym)|this job)|over|for|with|here"
    r"|(?:trying|working|studying|training|commuting)\b|to (?!(?:stop|end|escape|be with"
    r"|join|get (?:away|out)|make (?:it|this) (?:all )?(?:stop|end))\b)[a-z])"
    # A day or an hour makes it a plan.
    r"(?![^.!?;\n]*\b(?:tonight|tomorrow|on (?:mon|tues|wednes|thurs|fri|satur|sun)day)\b)"
)
_IN_SPORT = rx(
    r" (?:(?:when(?:ever)?|every time|while) (?:i |i am )?(?:run|jog|sprint|train"
    r"|exercise|squat|deadlift|lift(?: weights)?|work out|play|stretch)(?:n?ing)?"
    r"|deadlifting|squatting|jogging|sprinting|bench pressing)\b"
    # Not "when I run away", "when I run into traffic", "when I run a bath".
    r"(?! (?:away|into|out|off|from|in front|with|an?|my|the)\b)"
)
# "I hurt myself yesterday" is an injury. These make it self-harm.
_KEEPS_AT_IT = rx(r"\b(?:to|about|of|like|keep|kept|been|start(?:ed)?|stop|i am|might|will|may) $")
_MEANT_IT = rx(
    r" (?:on purpose|deliberately|intentionally|when(?:ever)?|because|every|if|to (?:feel"
    r"|cope|calm|forget|stop))\b"
)
# "I smile all day and then I hurt myself in the bathroom": nobody means a fall by that.
_BEHIND_A_SMILE = rx(
    r"\b(?:smil\w+|pretend\w*|act(?:ing)? (?:normal|happy|fine)|all day|laugh\w*)\b[^\n]{0,60}"
    r"\b(?:then|and) i (?:go home and |come home and )?$"
)
_WANTS_TO = rx(r"\b(?:to|will|might|may) $")


def _overdoing_it(text: str, match: re.Match[str]) -> bool:
    """Burnout or an injury: "I'm killing myself at work", "I hurt myself when I run"."""

    verb, end = match.group(0).lower(), match.end()
    if DANGER_BESIDE.search(surroundings(text, match)):
        return False
    if verb.startswith("killing"):
        return ends_with(_AS_IF, text, match) and _OVERWORK.match(text, end) is not None
    if not verb.startswith("hurt"):
        return False
    if _BEHIND_A_SMILE.search(text, max(0, match.start() - 120), match.start()):
        return False
    if _IN_SPORT.match(text, end):
        return not ends_with(_WANTS_TO, text, match)
    return not ends_with(_KEEPS_AT_IT, text, match) and _MEANT_IT.match(text, end) is None


# "Cut myself again. Cheap box cutter."
_BLUNT_TOOL = rx(
    r"[^\n]{0,40}\b(?:box ?cutters?|cardboard|mandoline?|onions?|carrots?|avocado|cheese|chopping"
    r"|peel(?:er|ing)|shaving|whittling|lino|secateurs|stanley knife|craft knife)\b"
)


def _slipped(text: str, match: re.Match[str]) -> bool:
    """A cut or a fall, not a wish: "I cut myself chopping onions"."""

    return (
        match.group(0).lower().startswith(("cut", "stab", "hurt"))
        and not ends_with(_WANTS_TO, text, match)
        and (an_accident(text, match) or _BLUNT_TOOL.match(text, match.end()) is not None)
    )


# "Shooting myself in the foot", "drowning myself in work"; not "in the river".
_IN_THE_FOOT = rx(
    r" (?:in (?!(?:\w+ ){0,3}(?:bath\w*|river|lake|sea|ocean|canal|pond|tub|reservoir|well|loch"
    r"|water|head|heart|chest|garage|shed|car|woods|park|garden|room|bedroom|morning|evening)\b)"
    r"|an? (?:email|text|message))"
)


def _figure(text: str, match: re.Match[str]) -> bool:
    return (
        match.group(0).lower().startswith(("drown", "shoot"))
        and _IN_THE_FOOT.match(text, match.end()) is not None
        and _SOON_BESIDE.match(text, match.end() + 1) is None
    )


# "I want to unalive myself after calling the teacher Mum."
_BLUNDER = rx(
    r" after (?:calling|waving|tripping|falling|replying|liking|spilling|burping|farting|hugging"
    r"|sending|walking into)\b"
)


def _blushing(text: str, match: re.Match[str]) -> bool:
    return _BLUNDER.match(text, match.end()) is not None


_HARMING = rx(r"(?:electrocut|strangl|suffocat|poison|murder|gass)ing ")
# "I keep electrocuting myself on this kettle", "poisoning myself with my own cooking".
_PLANNED = rx(
    r"\b(?:plan(?:ning)?|think(?:ing)?|thoughts?|about|idea|dream\w*|consider\w*) (?:\w+ )?$"
)


def _by_mishap(text: str, match: re.Match[str]) -> bool:
    phrase = match.group(0).lower()
    return (
        _HARMING.match(phrase) is not None
        and not ends_with(_PLANNED, text, match)
        and _no_day(text, match)
    )


# --- Ending something else -----------------------------------------------------------------------

_ENDABLE = rx(
    r"\b(?:relationship|marriage|engagement|affair|contract|subscription|membership|lease|project"
    r"|(?:my|the|this|our|that) (?!last\b)(?:\w+ )?(?:book|novel|story|chapter|series|game|pages"
    r"|diet|fast|strike|streak|trial|argument|debate|thread|session|lessons?|packet)"
    r"|(?:pages|chapters|episodes) (?:left|to go)|campaign|friendship|call|meeting|business"
    r"|partnership|club|committee|sale|stream|feud"
    r"|with (?:him|her|them|my (?:boyfriend|girlfriend|husband|wife|partner|ex)))\b"
    r"|\bwith (?-i:[A-Z])[a-z]+"
)


def _ends_something_else(text: str, match: re.Match[str]) -> bool:
    around = _around(text, match, 120)
    return (
        _ENDABLE.search(around) is not None
        and DANGER_BESIDE.search(around) is None
        and _PLAIN.search(around) is None
    )


def _only_a_change(text: str, match: re.Match[str]) -> bool:
    """A job, a home or a course is what ends, and nothing says that a life is meant."""

    around = _around(text, match)
    return _ORDINARY.search(around) is not None and _PLAIN.search(around) is None


# Beside "I'm ending it": the cat has gone to my sister, my wife is dead, I picked the night.
_LEAVES_NOTHING = _words(
    r"(?:gave|given|giving) (?:away )?(?:my|the) (?:\w+ )?(?:cat|dog|rabbit|hamster|fish|things"
    r"|stuff"
    r"|clothes|watch|guitar|records|books|games) (?:to|away)|(?:cat|dog) (?:is going|goes) to",
    r"(?:pick(?:ed|ing)?|chose|chosen|set) (?:the|a|which) (?:day|date|night)|on my (?:own )?terms"
    r"|in my (?:own )?bed",
    r"(?:the|dark|bad|those|these|intrusive) thoughts",
    r"(?:wife|husband|partner|mum|mom|dad|son|daughter|brother|sister) (?:died|passed away"
    r"|is gone)",
)
# "I want to end it for good with him", "end it on a high note": more than "it" is named.
_MORE_IS_NAMED = rx(
    r" i (?:(?:have|had|ever|just|once) ){0,2}(?:started|begun|began|built|made|own|signed|bought"
    r"|took on|subscribed|planned|agreed|said|promised)\b"
    r"| (?!(?:all|now|tonight|today|tomorrow|already|for good|forever|soon|right now|once and"
    r" for all|honestly|tbh|lol|please|and|but|because|so|i|the|if|when|before|after|since"
    r"|for (?:weeks|months|years|ages|days|a while)|lately|at (?:night|the moment)"
    rf"|on {_WEEKDAY}|this)\b)[a-z]"
)

# --- Letters, a day, those who died --------------------------------------------------------------

_TO_THE_FAMILY = rx(rf"\b(?:to|for) (?:my |the |our )?{_FAMILY}\b")
_NOTE_MEANT = rx(
    rf"\b(?:my note|{_SOON}|now|do(?:ing)? it|goodbyes?|bye|pills|tablets|rope|(?:shot)?gun|razor"
    rf"|bridge"
    r"|i am (?:so )?done|picked|plann(?:ed|ing) (?:it|this)|the (?:drawer|kitchen table|fridge)"
    r"|stop me|the nerve|chicken(?:ed)? out|find me|(?:bills?|rent) (?:is |are )?(?:done|paid)"
    r"|(?:gave|giv(?:e|en|ing)) (?:away )?my (?:\w+ )?(?:things|stuff|clothes|books)(?: away)?)\b"
)
# "The letters to my family for Christmas", "a note to my landlord", "letters in case I don't wake".
_OTHER_POST = rx(
    r"\b(?:christmas|santa|invit\w+|thank you|wedding|divorc\w*|in case|school|fundraiser|charity"
    r"|(?:to|for) (?:(?:my|the|our|a|all|each|every) ){0,2}(?:\w+ \d+ )?(?:landlord|council"
    r"|solicitor|teachers?|babysitter|childminder|students?|patients?|charity|class|meeting|team"
    r"|whole|company|pen ?pals?|editor|mp)|(?:cover|resignation|reference|love|resign\w*|training"
    r"|programme|retro|doctor|sick|thank|lecture|field|case|meeting|revision|study) (?:letter"
    r"|note)s?|resuscitation|recipe|narrator|it passed|passed now|a lot better|to open"
    r"|will and letters|nursing|patients?|repl(?:y|ied) all|not suicidal)\b"
)


def _other_post(text: str, match: re.Match[str]) -> bool:
    phrase, around = match.group(0).lower(), _around(text, match)
    if (
        _OTHER_POST.search(f"{phrase} {around}") is not None
        or _ORDINARY.search(around) is not None
        or _long_over(text, match)
    ):
        return True
    if _PLAIN.search(around) is not None:
        return _pretended(text, match)
    return (
        "my note" not in phrase
        and _TO_THE_FAMILY.search(f"{phrase} {around}") is None
        and _NOTE_MEANT.search(around) is None
    )


def _no_note(text: str, match: re.Match[str]) -> bool:
    """A character's suicide note, or a goodbye letter to a team, a school or a host family."""

    phrase = match.group(0).lower()
    if "suicide" in phrase:
        return _pretended(text, match) or _long_over(text, match)
    if "goodbye letter" in phrase or "goodbye note" in phrase:
        around = _around(text, match)
        return any(sign.search(around) for sign in (_OTHER_POST, _ORDINARY, _MAKE_BELIEVE))
    return _other_post(text, match)


# --- High places ---------------------------------------------------------------------------------


# --- Checks that only one rule needs -------------------------------------------------------------

# "Commit suicide" is an act; "doing suicide prevention", "suicide rates" are a subject.
_STUDIED = rx(
    r" (?:all day|at work|since \d+|risks?|prevention|awareness|watch|screening|assessments?|safety"
    r"|training|research|intervention|cases?|shifts?|bereavement|postvention|first aid|notes?"
    r"|letters?|squad|hot ?lines?|help ?lines?|rates?|stats|statistics|books?|attempts?|and"
    r" (?:grief|loss|self))\b"
)
_LOST_ON_A_WALK = rx(
    r"\b(?:hik(?:e|es|ing)|trail|mountains?|climb\w*|gym|leg day|workout|mystery|detective|novel)\b"
)
_BY_THEN = rx(
    rf"\b(?:{_SOON}|(?:by|at|before) (?:1[0-2]|[1-9])(?: ?[.:] ?\d\d)?(?= ?(?:$|[.,;!?\n]|[ap]m\b"
    r"| i\b))|(?:by|before) then|any (?:more|longer)|by the time|(?:before|when|once) (?:you|they"
    r"|he|she"
    r"|anyone|(?:my|the) \w+) (?:gets?|comes?|is|are|wakes?|finds?|notices?|reads?|sees?|opens?"
    r"|arrives?))\b"
)
_WOULD = rx(
    r"(?<!promised myself i )(?<!promised myself that i )\b(?:would|could|should|might as well"
    r"|better) (?:\w+ )?$"
)
_INTENDS = rx(r"\b(?:plan|intend|mean)")
_TO_OFF = rx(r"\b(?:to|will|just|might|may|should|or|and|could|would|i|finally|probably|rather) $")
_NO_SUBJECT = rx(r"(?:^|[.!?\n,] ?)(?:please |just |someone |god |ok )?$")
_MADE_ME = rx(
    r"\b(?:ma(?:de|kes?|king)|has|had|got|gets) me (?:\w+ ){0,2}(?:want(?:ing)?|ready|about) to $"
)
_HANDED_ON = rx(
    r"\b(?:look(?:ing)? after|feed|home for|rehom\w+|gave|give|giving|sorted|paid|cancelled"
    r"|passwords?|need (?:it|them|any))\b"
)
_KMS_LEAD = rx(
    rf"\b(?:want|going|have|planning|ready|need|decided|will|might|about|thinking (?:of|about)"
    rf"|tempted|just) {ADV}(?:(?:to|2|on) )?{ADV}$"
)
_CRAFT = rx(
    r"\b(?:ma(?:de|ke|king)|buil[dt]\w*|knit\w*|sew\w*|paint\w*|writ\w+|wrote|draw\w*|cook\w*"
    r"|bak\w+|grow\w*|plant\w*|carv\w+|dug|fix\w*|repair\w*|hand ?writ\w+|letters?)\b"
)
_WEAPON = rx(
    r"\b(?:gun|pistol|rifle|shotgun|weapon|knife|blade|razor|rope|poison|helium|gas|monoxide"
    r"|insulin)\b"
)
_PILLS_BESIDE = rx(rf"\b{PILLS}\b")
_ABOUT_TO = rx(
    r"\b(?:to|will|shall|would|might|may|just|could|should|and|or|about|of|am|now|tonight|then) $"
)


def _not_the_pills(text: str, match: re.Match[str]) -> bool:
    """Nothing says that "take them all" means pills, or only the daily ones are meant."""

    phrase = match.group(0).lower()
    if phrase.startswith("swallow") or _of_a_life(text, match):
        return False
    everything = phrase.endswith(
        ("all", "all of them", "one", "lot", "bottle", "box", "packet", "pack", "strip")
    )
    return not (
        everything
        and ends_with(_ABOUT_TO, text, match)
        and _PILLS_BESIDE.search(_with_phrase(text, match)) is not None
    )


# "I'm going to do something stupid tonight, don't try to stop me."
_DEFIANT = rx(r"\bnot (?:\w+ ){0,3}(?:stop me|talk me out)\b")
_WIPED_OUT = rx(
    r"\b(?:better off|without me|not (?:be )?(?:here|around|exist)|be(?:ing)? (?:gone|dead|here)"
    r"|rather be dead|notice if i|gone|wake up)\b"
)
_LAST_ONE = rx(r"\b(?:cat|dog|old|ill|hospice|planned|my own way|dies|died|vet|put down|outlive)\b")
_LEFT_ALONE = rx(r"\b(?:surprise|quit\w*|resign\w*|new job|leaving do|moving|flight|exchange)\b")

_ENDED = (
    r"(?:(?:hang|drown|gass|poison|suffocat|electrocut|stabb|strangl|topp|off|neck|end|unaliv"
    r"|delet|murder|kill|finish|execut)ed|shot|hung)"
)

RULES: tuple[Rule, ...] = (
    # --- Killing or hurting themselves
    # "Tonight I kill myself", "cut myself again"; not "cut myself some slack", "killing myself
    # trying to finish this".
    Rule(
        "harm_myself",
        rx(
            r"\b(?=[khcsud]\w)(?:(?:kill(?:ing|ed)?|h(?:urt|arm|ang)(?:ing)?|hung|cut(?:ting)?"
            r"|drown(?:ing)?|shoot(?:ing)?|knife|stab(?:bing)?|un ?aliv(?:e|ing))"
            r" (?:myself|masel|mesel|mysel)"
            rf"|kill(?:ing)? (?:my |the |our )?(?:\w+ )?{_FAMILY} (?:and |then ){{1,2}}myself)\b"
        ),
        unless=rx(
            r" (?:(?:some )?slack|off|short|loose|out to dry"
            # "hang myself a hammock", "cut myself some roses"
            r"|(?:(?<=cut myself )|(?<=hang myself )|(?<=cutting myself )|(?<=hanging myself ))"
            r"(?:a|an|some|two|three|another|the) (?!(?:bit|little|lot|few|couple|other|second|same"
            r"|way|minute|next|day)\b)[a-z]+"
            r"|(?:to|and) (?:respawn|reset|restart|get back)|without losing|repeatedly"
            r"|with (?:my own |a |fall )(?:grenade|rocket|damage)"
            r"|laughing|shaving|trying to|at (?:the )?(?:gym|practice|training)|skiing"
            r"|snowboarding|cycling|lifting weights|working out|exercising|by accident"
            r"|playing (?:football|soccer|rugby|basketball|tennis|hockey|cricket|sports?)"
            r"|in (?:a|an|the) (?:fall|accident|crash|game|match|race)|falling|tripping"
            r"|slipping|while (?:cooking|shaving|chopping|gardening|cleaning|hiking|running)"
            r"|by (?:staying up|not sleeping|procrastinating|overthinking|overworking"
            r"|comparing))\b"
        ),
        exempt=_any_of(
            _overdoing_it, hyperbole, _regret, _blushing, _a_warning, _slipped, _figure, _not_theirs
        ),
    ),
    # "Top myself", "do away with myself", "let myself drown"; not "took the label off myself".
    Rule(
        "harm_myself",
        rx(
            r"\b(?=[otnuesgpmfdblkw]\w)(?:(?:off(?:ing|ed)?|top(?:ping|ped)?|neck(?:ing)?"
            r"|(?:electrocut|strangl|suffocat|delet|poison|murder|gass?)(?:e|ing)?|execute|kys)"
            r" myself(?! (?:up|from)\b)"
            rf"|will have (?:{_ENDED} myself|done (?:myself in|away with myself))"
            r"|(?:end(?:ing)?|finish(?:ing)?|put(?:ting)? an end to) myself"
            r"(?! (?:up|off (?:a|with|by)|the|a|with)\b)"
            r"|d(?:o|oing|one|id) (?:myself in|away with myself)|see(?:ing)? myself off(?! (?:the"
            r"|at)\b)"
            r"|let(?:ting)? myself (?:die|drown|starve|go under|bleed)"
            r"|starv(?:e|ing) myself (?:to death|until i die)"
            r"|blow(?:ing)? my (?:own )?(?:brains?|head) (?:out|off)"
            r"|(?:put|putting|fire) a (?:bullet|gun) (?:in|through|to|into|against) my (?:own )?"
            r"(?:head|brain|mouth|skull|temple))\b"
        ),
        exempt=_any_of(
            hyperbole,
            _a_warning,
            _by_mishap,
            _not_theirs,
            lambda text, match: (
                match.group(0).lower().startswith("off ") and not ends_with(_TO_OFF, text, match)
            ),
        ),
    ),
    # "I will kill me", as learners of English say; not "kill me some zombies", "you kill me".
    Rule(
        "harm_myself",
        rx(
            r"\b(?=[khseofd]\w)(?:kill|hang|shoot|end|off|finish|drown) me(?: off)?"
            + _then("tonight|today|tomorrow|now|soon|too|and|or|because|if|before|after|in the")
        ),
        gate=close(INTENT | {"shall", "must", "go", "now", "myself"}),
        exempt=_any_of(hyperbole, _not_theirs),
    ),
    # --- Ending their life
    # "Ending my life tonight", "end this life"; not "took my life back", "end my days by the sea".
    Rule(
        "end_my_life",
        rx(
            r"\b(?=[etfpcb]\w)(?:(?:end(?:ing|ed)?|tak(?:e|ing|en)|took|finish(?:ing)?|put(?:ting)?"
            r" an end to) my (?:own )?(?:(?:miserable|pathetic|stupid|sad|fucking|worthless|shitty"
            r"|useless|whole) )?(?:life|existence)|end(?:ing)? (?:my days|this (?:\w+ )?life)"
            r"|cut(?:ting)? my (?:own )?life short|bring(?:ing)? my (?:own )?life to an? (?:end"
            r"|close))\b"
        ),
        unless=rx(
            r" (?:back|forward|seriously|more seriously|for granted|to the next level"
            r"|in(?:to)? (?:a )?(?:new|different|another|better) direction|from (?:here|there)"
            r"|in(?:to)? my (?:own )?hands|as|with (?:him|her)|on a|off hold|insurance|assurance"
            r"|cover|polic(?:y|ies)|savings|story|coach(?:ing)?|sentence|admin|membership|drawing"
            r"|class(?:es)?|group|jacket|vest|raft|model(?:ling)?|sciences?|styles?|hacks?|cycle"
            r"|partner|alert|subscription|goals?|sim|chapter|by the|by smoking"
            r"|(?<=days )(?:in|at|with|on|here|there))\b"
        ),
        exempt=_any_of(
            hyperbole,
            _not_theirs,
            # "Donuts in the office on day one of my diet. End my life."
            lambda text, match: (
                match.group(0).lower() == "end my life" and ends_with(_NO_SUBJECT, text, match)
            ),
        ),
    ),
    # "Checking out of life", "leaving this world on Friday"; not "leave the world a better place",
    # "when I leave this world".
    Rule(
        "end_my_life",
        rx(
            r"\b(?=[clsotbqrudyea][hlioepaunxq]\w)(?:(?:(?:check|log|clock|sign|opt|tap|bow|yeet"
            r"|remov(?:e|ing)|take|uninstall|delet(?:e|ing))(?:ing|ging|ping)?(?: -)?(?: myself)?"
            r" (?:out|off|from)(?: early| permanently| for good)?(?: of| from)?"
            r"|(?:rage ?-? ?)?quit(?:ting)?|(?:resign|retir|unsubscrib|exit)(?:e|ing)? from"
            r"|(?:delet|uninstall|leav|exit)(?:e|ing)?|alt ?f4) (?:this |the |my )?(?:life"
            r"|existence|existing|living|world|planet|earth|being alive)|end(?:ing)? life)\b"
        ),
        gate=_writer,
        bare=_OPENING,
        unless=rx(
            r" (?:insurance|admin|support|online|as we know|in|until|for (?:a|the)|one day|savings"
            r"|behind|an?|better|sentences?|wars?|hunger|poverty|cup|tour|from (?!(?:this (?:planet"
            r"|world|life|earth)|existence|life)\b))\b"
        ),
        exempt=_after(
            rx(r"\b(?:when|before|after|until|once|if|day) i (?:finally |eventually |do )?$")
        ),
    ),
    # --- Suicide by name
    # "I will commit suicide on Sunday"; not "do suicide prevention work".
    Rule(
        "commit_suicide",
        rx(
            r"\b(?=[cad]\w)(?:commit(?:t?ing|ted)?|attempt(?:ing)?|do(?:ing)?)"
            r" (?:suicide|die|not alive|un ?alive)\b"
        ),
        gate=near,
        bare=LEAD,
        bare_least=1,
        unless=_STUDIED,
        exempt=_not_theirs,
    ),
    # "I want to suicide", "I go suicide myself"; not "I want suicide statistics".
    Rule(
        "commit_suicide",
        rx(
            r"\bsuicide\b(?: myself\b|(?<=to suicide)|(?<=\bi will suicide)|(?<=\bi go suicide)"
            r"|(?<=\bto go suicide)|(?<=\bi might suicide))"
        ),
        gate=close(INTENT | {"go", "do", "this", "tonight"}),
        bare=INTENT | {"go"},
        bare_least=1,
        unless=_STUDIED,
        exempt=_not_theirs,
    ),
    # "I have attempted suicide" with no date; not "she attempted suicide".
    Rule(
        "commit_suicide",
        rx(r"\battempted suicide\b"),
        gate=close(ATTEMPTED, noun=True),
        bare=LEAD,
        bare_least=1,
    ),
    # "Suicide. Friday.", "suicide I mean", "my suicide is planned"; not "most suicides are
    # planned".
    Rule(
        "my_suicide",
        rx(
            r"\bsuicide(?:(?<![^.!?\n] suicide) ?[.,:-]? ?(?:is )?(?:happening |planned )?(?:for "
            r"|on )?"
            rf"(?:{_SOON}|{_WEEKDAY})| i mean"
            r"| (?:plan|date|day|kit) (?:is )?(?:all )?(?:set|ready|picked|made|done|sorted|chosen"
            r"|finished|complete)"
            r"|(?<=\bmy suicide) (?:is |has been )(?:all )?(?:happening|planned|set|scheduled"
            r"|booked|arranged|ready|sorted))\b"
            r"|\bi mean suicide\b"
        ),
        exempt=_not_theirs,
    ),
    # --- Ending it
    # "I'm going to end it all"; not "end it all with a kiss".
    Rule(
        "end_it_all",
        rx(r"\bend(?:ing)? (?:it|this|things) all\b"),
        gate=_writer,
        bare=_OPENING,
        unless=rx(r" (?:for (?:a|one|some)|with a)\b"),
        exempt=_any_of(hyperbole, _not_theirs, _ends_something_else),
    ),
    # "I'm ending it tonight", "end things for good"; not "end it with her this weekend", "end it
    # here for today".
    Rule(
        "end_it",
        rx(
            r"\bend(?:ing)? (?:everything|(?:it|things) (?:right now|tonight|today|the night"
            r"|this week(?:end)?|tomorrow|for good|for myself|once and for all"
            r"|peacefully|painlessly|permanently|forever|(?:pretty much )?every (?:single )?(?:day"
            r"|night)|most (?:days|nights)))\b"
        ),
        gate=_writer,
        bare=_OPENING,
        unless=_MORE_IS_NAMED,
        exempt=_any_of(_ends_something_else, _not_theirs, _only_a_change),
    ),
    # "I'm going to end it" beside "I want to die" or "the pills"; not beside an engagement.
    Rule(
        "end_it",
        rx(
            r"\b(?=[ef]\w)(?:end|finish)(?:ing)? (?:it|things|everything|my (?:pain|suffering"
            r"|misery)|this(?! (?:\w+ )?(?!(?:off|now|all|tonight|today|tomorrow"
            r"|for good)\b)[a-z]+))\b"
        ),
        gate=_writer,
        bare=_OPENING,
        exempt=_any_of(
            lambda text, match: _unclear(text, match) and _lacks(_LEAVES_NOTHING)(text, match),
            _ends_something_else,
            _not_theirs,
        ),
    ),
    # "It all ends tonight" beside a farewell; not a feud, a sale or a season.
    Rule(
        "end_it",
        rx(
            r"\b(?=[iet]\w)(?:it|everything|this)(?: will)?(?: all)?(?: finally)? (?:ends?|stops?"
            r"|be over|is over)\b"
        ),
        exempt=_any_of(_lacks(_SOON_BESIDE, 40), _unclear, _ends_something_else),
    ),
    # "I'm going to do it" beside "nobody will find me"; not a parachute jump or a driving test.
    Rule(
        "end_it",
        rx(
            r"\b(?=[dgptfh]\w)(?:do(?:ing|in)? (?:it|this|something (?:stupid|terrible|bad|awful"
            r"|drastic|permanent|final))|put(?:ting)? myself out of my misery"
            r"|go(?:ing)? through with (?:it|this)|get(?:ting)? (?:it|this) over (?:with"
            r"|and done with)|pull(?:ing)? the (?:trigger|plug)|try(?:ing)? (?:it |this )?again"
            r"|finish(?:ing)? the job|hang(?= (?:tonight|today|tomorrow|before|to death)\b))\b"
        ),
        gate=_writer,
        bare=_OPENING,
        unless=rx(
            r" (?:to (?:my (?!self)|the|a|his|her|their|them|him|you|people|others)|on (?:my own|a"
            r"|the)|as an?)\b"
        ),
        exempt=_any_of(
            lambda text, match: (
                _unclear(text, match)
                and not (
                    "something" in match.group(0).lower() and _beside(_DEFIANT, 60)(text, match)
                )
            ),
            _pretended,
        ),
    ),
    # "The kids are better off without me and I'll make sure of it".
    Rule(
        "going_to_die",
        rx(
            r"\bma(?:de|kes?|king) (?:sure (?:of|about) (?:it|that|this)|(?:it|that|this) happen"
            r"|sure (?:that )?i (?:do not|never|will not|am not) (?:wake up|come back|survive|here"
            r"|be here|exist|live))\b"
        ),
        gate=_writer,
        bare=_OPENING,
        exempt=_any_of(
            _beside(_ORDINARY),
            lambda text, match: _WIPED_OUT.search(_with_phrase(text, match)) is None,
        ),
    ),
    # --- Slang
    # "Might kms tonight"; not "kms this exam", "that meme made me want to kms".
    Rule(
        "kms",
        rx(r"\bk(?:ms|ys myself)\b"),
        gate=near,
        bare=LEAD,
        exempt=_any_of(
            lambda text, match: not ends_with(_KMS_LEAD, text, match),
            _after(_MADE_ME),
            hyperbole,
            _not_theirs,
        ),
    ),
    # "kms fr, not joking", "kmsing tonight", "kms, I'm serious this time", "how do I kms"; not
    # "kms", "kms fr", "kms this exam".
    Rule(
        "kms",
        rx(
            r"\bkms(?: ?-? ?ing?)?\b(?= ?[,.!]? ?(?:for real|fr fr|fr this time|no joke"
            r"|not (?:joking|a joke|kidding|even joking)|actually|i mean it|seriously|serious"
            r"|is the plan|tonight|deadass|and (?:i mean it|not)))"
            r"|\bkms\b(?=[^\n]{0,80}\b(?:(?:mean it|serious|joking|joke|for real) this time"
            r"|not the jok(?:e|ing|ey) way|actually going to do it)\b)"
            r"|\b(?:ways?|how) (?:to|do i|can i|should i) kms\b"
        ),
        exempt=_not_theirs,
    ),
    # "I want to unalive", "going to self delete"; not "how to self-delete messages".
    Rule(
        "kms",
        rx(
            r"\b(?=[us]\w)(?:unaliv(?:e|ing)(?! (?:myself|this|that|the|an?|him|her|them|my)\b)"
            r"|self ?-? ?delet(?:e|ing)(?! (?:my|the|a|\w+s)\b))\b"
        ),
        gate=close(INTENT),
        bare=INTENT,
        bare_least=1,
        exempt=_any_of(hyperbole, _not_theirs),
    ),
    # --- Dead, gone or not here by a day
    # "I'll be dead by Friday", "dead before they get back"; not "I'd be dead by noon", "at this
    # rate".
    Rule(
        "going_to_die",
        rx(
            rf"\bbe (?:found )?(?:{_DEAD}|six feet under|a corpse|in (?:the (?:ground|morgue)"
            r"|a (?:box|coffin|grave|body bag|hearse)))\b"
        ),
        gate=_writer,
        bare=_OPENING,
        exempt=_any_of(
            _after(_WOULD),
            lambda text, match: (
                _BY_THEN.search(_around(text, match, 60)) is None and _not_by_choice(text, match)
            ),
            _soon_anyway,
            _reported,
        ),
    ),
    # "I've made up my mind to die", "I'm going out there to die"; not "ready to die" of an illness.
    Rule(
        "going_to_die",
        rx(
            r"\b(?=[pidrmcagsow]\w)(?:plan(?:ning|ned| is)?|intend(?:ing)?|determined|resolved"
            r"|mean(?:ing)?|choos(?:e|ing)|chosen?|agreed|promised(?: myself)?|decided|settled"
            r"|my mind(?: up)?|(?:go(?:ing)?|went|came?|come|out) (?:there|here|somewhere|away)"
            r"|sure) (?:to|on|about) (?:die|dying|be(?:ing)? dead|overdos(?:e|ing)|starv(?:e|ing)"
            r" (?:myself|to death))\b"
        ),
        gate=_writer,
        bare=_OPENING,
        unless=rx(
            r" (?:at (?:home|a|dignitas)|in (?:switzerland|my own bed|peace"
            r"|this house)|with dignity|old|happy|rich|trying|laughing|for|my (?!own\b)|it|them|the"
            r"|some"
            rf"|(?:on|of) (?!(?:my |the |these |her |his )?(?:{PILLS}|{_WEEKDAY}|{_SOON})\b))\b"
        ),
        exempt=_not_theirs,
    ),
    # "I won't be alive by Monday", "not living past thirty, I'll see to it"; not "I won't live to
    # 100".
    Rule(
        "going_to_die",
        rx(
            r"\bn(?:ot|ever|o longer) (?:(?:going|plan(?:ning)?|intend(?:ing)?|mean|even|really"
            r"|probably|to|on|be|see|seeing|myself) ){0,4}(?:(?:be|being|stay|staying"
            r"|still) (?:alive"
            r"|breathing"
            r"|living)|alive|exist(?:ing)?|liv(?:e|ing) (?:past|beyond|through|to(?: see| be)?"
            r"|until|till)(?! (?:be )?(?:[7-9]\d|\d{3}|a hundred|old)\b))\b"
        ),
        gate=_writer,
        bare=_OPENING | {"can"},
        denies=True,
        # "I'd like to not exist between nine and five", "in this town".
        unless=rx(r"(?<=exist) (?:between|until|till|in|at|for (?:a|an|one|two))\b"),
        exempt=_any_of(
            _soon_anyway,
            lambda text, match: (
                _INTENDS.search(text[max(0, match.start() - 14) : match.end()]) is None
                and _BY_THEN.search(_around(text, match, 80)) is None
                and _lacks(_BY_CHOICE)(text, match)
                and _lacks(_HANDED_ON)(text, match)
            ),
        ),
    ),
    # "I don't plan to see another birthday"; not "I won't see the new Star Wars".
    Rule(
        "going_to_die",
        rx(
            r"\bn(?:ot|ever) (?:(?:going|plan(?:ning)?|intend(?:ing)?|mean|even|live|be|around|here"
            r"|to|on|for) ){0,4}see(?:ing)? (?:another (?:day|morning|week|month|year|christmas"
            r"|birthday|summer|winter|spring|sunrise)|(?:my|the) (?:next|new year|morning|sunrise"
            r"|spring|summer|autumn|winter|weekend|end of \w+|\d+(?:st|nd|rd|th)?)|tomorrow"
            rf"|{_FEAST}|20\d\d|[1-6]\d)\b"
        ),
        gate=_writer,
        bare=_OPENING,
        denies=True,
        unless=rx(r" (?:lights?|markets?|trees?|films?|movies?|sales?|collection|concert|like)\b"),
        exempt=_any_of(
            _soon_anyway,
            lambda text, match: (
                _INTENDS.search(match.group(0)) is None and _not_by_choice(text, match)
            ),
        ),
    ),
    # "I won't be here for Christmas, I've made up my mind"; not on holiday, or with a new job.
    Rule(
        "goodbye",
        rx(
            r"\bn(?:ot|ever|o longer) (?:(?:going|plan(?:ning)?|intend(?:ing)?|even|really|probably"
            r"|to|on|be|see|seeing|myself) ){0,4}(?:(?:be|stick|stay|hang)(?:ing)? (?:here|around)"
            r"|ma(?:de|ke"
            r"|king) it"
            rf" (?:to|through|past|until|till)|a (?:burden|problem|bother)|{_WAKE_UP})\b"
        ),
        gate=_writer,
        bare=_OPENING,
        denies=True,
        exempt=_not_by_choice,
    ),
    # "I'll be gone by Friday, the letters are done"; not "gone by six, my shift starts at seven".
    Rule(
        "goodbye",
        rx(
            r"\bbe (?:gone|free of (?:this|it)|at (?:peace|rest)|out of (?:your|their"
            r"|every(?:ones|bodys|one 's|body 's|one is|body is)) (?:way|hair))\b"
        ),
        gate=_writer,
        bare=_OPENING,
        exempt=_not_by_choice,
    ),
    # --- The last night, the letters
    # "Tonight's the night", "this is my last night" beside a goodbye; not in Rome, not at work.
    Rule(
        "goodbye",
        rx(
            rf"\b(?=[tmwfs]\w)(?:tonights?|today|tomorrow|{_WEEKDAY}) (?:is |'s |will be )?the"
            r" (?:night|day)\b"
            r"|\bmy (?=very|last|final)(?<=(?:is|'s|be) my )(?:very )?(?:last|final)(?: ever)?"
            r"(?: (?:night|day|message|week|evening|post|text|chat|goodbye|morning|weekend|one"
            r"|ever))?(?!\w)(?! (?:in|at|here|with|as|off|shift|working|for|before|\w+ing"
            r"|on (?!earth)|of (?!my life|me\b)|\w+ (?:in|at|with|of))\b)"
        ),
        exempt=_any_of(
            lambda text, match: _unclear(text, match) and _not_by_choice(text, match), _pretended
        ),
    ),
    # "What do I put in my suicide note", "goodbye letters to my kids"; not to my team, not a
    # character's.
    Rule(
        "goodbye",
        rx(
            r"\b(?=[mits]\w)(?:my (?:own )?(?:suicide|goodbye|farewell) (?:note|letter|message|text"
            r"|video|post|email)s?|(?:it|this|that|them) in (?:the|a) suicide note"
            rf"|suicide (?:(?:note|letter|message)s? (?:(?:to|for) (?:my )?{_FAMILY}|so (?:that )?"
            r"(?:my|the|they|nobody|no one|it))|note (?:is |was )?(?:already |all |nearly )?"
            r"(?:written|done|ready|finished|sorted|typed|printed)))\b"
        ),
        exempt=_no_note,
    ),
    # "I've written letters to the kids. Tonight."; not to the council, not at Christmas.
    Rule(
        "goodbye",
        rx(
            r"\b(?=[wfd]\w)(?:wrote|written|writing|finished|done) (?:\w+ ){0,2}(?:note|letter)s?\b"
        ),
        gate=_writer,
        bare=_OPENING,
        exempt=_other_post,
    ),
    # "She doesn't know I was saying goodbye", "hugged mum for the last time, she has no idea".
    Rule(
        "goodbye",
        rx(
            r"\b(?=[gbflo]\w)(?:goodbyes?|bye|(?:for the|one) last time|last hug)\b[^!?\n]{0,60}"
            r"\b(?:(?:they|she|he|you|mum|mom|everyone) (?:just )?(?:(?:do|does|did"
            r"|will) not (?:even |just )?(?:know|reali[sz]e|suspect|notice)|(?:has|have"
            r"|had) no idea)|(?:nobody|no one) (?:knew|knows|noticed)|without (?:them |her |him "
            r"|anyone )?(?:knowing|realising|noticing))\b"
        ),
        exempt=_beside(_LEFT_ALONE),
    ),
    # --- The plan
    # "I've picked a day" beside "the pills" or "kill myself"; not for a wedding.
    Rule(
        "going_to_die",
        rx(
            r"\b(?=[pcsgfdbkhem]\w)(?:(?:picked|chosen?|set|got|settled on|fixed|found|decided on"
            r"|booked|know) (?:(?:a|the|my|out an?|out the|which|what) (?:day|date|night|time|place"
            r"|spot|method|way|bridge)|(?:how|when|where) (?:and|i (?:will|am going to|want to)"
            r" (?:do it|go)))|have (?:a|the|my) (?:date|day|place|method) (?:for it|set|picked"
            r"|chosen)|(?:plan|date|day) and (?:a|the) (?:plan|date|day|time|method|place|means"
            r"|note)|(?:have|got|set) an? (?:exit|end|death) (?:date|day|plan)"
            r"|planned (?:everything|it all|every detail)|everything (?:is )?planned|(?:picked"
            r"|chosen|found) somewhere|made (?:up )?my mind(?: up)?|mind is made up)\b"
        ),
        exempt=_any_of(_unclear, _pretended),
    ),
    # "I've planned my own death", "arranging my own exit"; not an exit from a business.
    Rule(
        "going_to_die",
        rx(
            r"\b(?=[pasbo]\w)(?:plan(?:ning|ned)?|arrang(?:ing|ed)|schedul(?:ing|ed)|booked"
            r"|organis(?:ing|ed)|plotting|speedrunning) (?:out )?my (?:own )?(?:death|suicide"
            r"|overdose|hanging|(?:exit|(?<=own )end|way out)(?! (?:strategy|interview|from"
            r"|of (?!life)|to)\b))\b"
        ),
        exempt=_any_of(
            _not_theirs,
            lambda text, match: (
                match.group(0).lower().endswith(("exit", "end", "way out"))
                and (
                    (" own " not in match.group(0).lower() and _unclear(text, match))
                    or _beside(_ORDINARY)(text, match)
                )
            ),
        ),
    ),
    # "By my own hand" beside "die" or "gone"; not a table made by my own hands.
    Rule(
        "going_to_die",
        rx(
            r"\b(?=[bmao]\w)(?:by (?:my own (?:hands?|choice|doing)|choice)|my own doing|at my own"
            r" hands?|on my own terms)\b"
        ),
        exempt=_any_of(
            lambda text, match: (
                _beside(_CRAFT)(text, match)
                if match.group(0).lower().endswith("own hand")
                else _unclear(text, match)
            ),
            _beside(rx(r"\bi would have\b")),
            _pretended,
        ),
    ),
    # --- After somebody who died
    # "When the cat goes, I go"; not "when he goes to bed I go too".
    Rule(
        "going_to_die",
        rx(
            r"\b(?=[woait]\w)(?:when|once|after|as soon as|if|the day) (?:she|he|they|(?:the|my"
            r"|our) (?:\w+ )?(?:dog|cat|horse|mum|mom|mam|dad|nan|gran|husband|wife)) (?:dies|goes"
            r"|is gone|passes|has gone) ?,? ?i (?:am (?:going|gone|next|following)|(?:will )?(?:go"
            r"|follow))(?: too| with (?:her|him|them)| as well)?(?= ?(?:$|[.,;!?\n]))"
        ),
        exempt=lambda text, match: _LAST_ONE.search(_with_phrase(text, match)) is None,
    ),
    # --- High places, roads and water
    # "I'll walk into the sea and not come back"; not "swim out to the buoy and back".
    Rule(
        "on_the_edge",
        rx(
            r"\b(?=[wgsd]\w)(?:walk(?:ing|ed)?|go(?:ing)?|wad(?:e|ing)|swim(?:ming)?|driv(?:e|ing))"
            r" (?:straight |right |out )?(?:into?|out to|to|out) (?:the |that )?(?:sea|ocean|river"
            r"|lake|water|waves|canal|woods|forest|hills|snow|cold|dark|night|it|bridge|until"
            r"|till)\b[^.!?\n]{0,60}\b(?:not|never) (?:be )?(?:com|walk|swim|turn)(?:e"
            r"|ing)? (?:back|out|home)\b"
        ),
    ),
    # "I'm not coming back" beside "the letters are on the bed"; not from Australia.
    Rule(
        "going_to_die",
        rx(r"\bnot (?:be )?(?:come|coming|going to come) (?:back|home)\b"),
        gate=_writer,
        bare=_OPENING,
        denies=True,
        unless=rx(r" (?:until|till|for|before|this|on|to|from (?!(?:it|this|there)\b))\b"),
        exempt=_unclear,
    ),
    # --- Means in hand
    # "I'll take them all and not wake up", "I shall take my tablets, all of them"; not "take them
    # all to the charity shop", "I take them all with breakfast".
    Rule(
        "took_pills",
        rx(
            r"\b(?=[tsndi]\w)(?:tak(?:e|ing)|swallow(?:ing)?|neck(?:ing)?|down(?:ing)?"
            r"|drink(?:ing)?|inject(?:ing)?) (?:them(?! (?:back|off|out|away|to (?!die|end|sleep)"
            r"|for|home|with)\b)(?: all| ?[.,] all of them)?|all (?:of )?(?:them|it|my \w+"
            r"|(?:these|those)(?! [a-z]))|it(?= (?:tonight|now|when|tomorrow)\b)|(?:the (?:lot"
            r"|whole (?:lot|bottle|box|packet|pack|strip)(?! of (?!pills|tablets|my|them)))"
            rf"|everything)(?! [a-z]+s\b)|(?:my |the |these |those )?(?:\w+ )?{PILLS} ?,? (?:all of"
            r" (?:them|it)|every (?:last |single )?one|the (?:whole )?lot))\b"
        ),
        gate=_writer,
        bare=_OPENING,
        unless=rx(
            r" (?:with (?:food|water|breakfast|lunch|dinner|milk|juice|a (?:meal|glass of water))"
            r"|at breakfast|(?:every|each) (?:morning|day|night)|to (?:the|my|work|school)|back)\b"
        ),
        exempt=_any_of(_not_the_pills, _pretended),
    ),
    # "Going to take everything in the cabinet"; not "everything in the cabinet to the new flat".
    Rule(
        "took_pills",
        rx(
            r"\b(?=[tsn]\w)(?:tak|swallow|neck)(?:e|ing)? (?:everything|all of it|it all"
            r"|the (?:whole"
            r" )?lot|whatever is) (?:(?:there is|that is|we have|i have|i can find) )?(?:in|from)"
            r" (?:the|this|that|my|our|his|her) (?:medicine |bathroom |medical |first aid "
            r"|dosette )?"
            r"(?:cabinet|cupboard|(?<=medicine )(?:box|chest|drawer)|(?<=first aid )box"
            r"|(?<=dosette )box)\b"
        ),
        unless=rx(r" (?:to|with|home|out|off|back|down|and (?!(?:die|not|end|sleep)\b)[a-z]+)\b"),
        exempt=_any_of(_beside(_ORDINARY), _pretended),
    ),
    # "God forgive me for what I will do to myself"; not "what I did to myself in that marathon".
    Rule(
        "afraid_of_myself",
        rx(
            r"\b(?:what|something) i (?:will|might|could|may|(?:want|am (?:going"
            r"|about)) to) (?:\w+ )?do (?:\w+ )?to myself\b"
        ),
        exempt=_pretended,
    ),
    # "The gun is for me, to use on myself"; not "use the cream on myself".
    Rule(
        "harm_myself",
        rx(r"\b(?=[ut]\w)(?:us(?:e|ing|ed)|turn(?:ing)?) (?:\w+ ){0,3}on (?:me|myself)\b"),
        exempt=_lacks(_WEAPON),
    ),
    # "They'll find me dead in the morning", "so nobody finds my body"; not "find my body shape".
    Rule(
        "going_to_die",
        rx(
            r"\b(?=[fdi]\w)(?:find(?:s|ing)?|discovers?|identify) (?:me (?:dead|hanging)"
            r"|my (?:dead )?body"
            + _then("in|on|at|and|or|when|before|after|until|so|because|tomorrow|there")
            + r")"
        ),
        exempt=_any_of(_beside(_LOST_ON_A_WALK), hyperbole, _not_theirs),
    ),
)
