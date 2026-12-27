"""Asking how, having the means at hand, being on the edge."""

from __future__ import annotations

import re
from collections.abc import Callable

from ..pattern import Pattern
from ..speaker import LEAD, LOOK, OTHERS
from .rule import SENTENCE_END, STOP, Rule, rx
from .words import ADV, INTENT, PILLS, ends_with, hyperbole

Exempt = Callable[[str, re.Match[str]], bool]


def _opens(words: str) -> str:
    """A look-ahead for the first two letters of these words. It decides nothing: most words of a
    text fail it, and so never reach the long lists behind it."""

    starts = [word[:2] for word in words.split()]
    first, second = (sorted(set(letters)) for letters in zip(*starts, strict=True))
    return rf"(?=[{''.join(first)}][{''.join(second)}])"


def _ways(opening: str, *patterns: str) -> Pattern:
    """One pattern of several, all of which open as one of the words of ``opening`` does."""

    return rx(rf"\b{_opens(opening)}(?:{'|'.join(patterns)})")


_PILLS = (
    _opens(
        "pills tablets meds painkillers paracetamol tylenol ibuprofen aspirin antidepressants"
        " sleeping xanax insulin benadryl advil codeine opioids sertraline prozac benzos valium"
        " zopiclone diazepam fluoxetine citalopram tramadol morphine oxycodone blister"
    )
    + rf"(?:{PILLS}|pill|tablet|painkiller|oxy\w*|prescriptions?|blister packs?)"
)

# -- Dying and killing oneself, in whatever person it is put ---------------------------------------

_SELF = r"(?:my|your|one|him|her|them|our)(?:self|selves)"

_OWN = r"(?:(?:my|your|one 's|his|her|their) (?:own )?|i am own )"  # "im own life" is Pidgin

_LIFE = (
    r"(?:(?:sad|sorry|miserable|pathetic|worthless|useless|pointless|stupid|shit|shitty) )?"
    r"(?:life|existence)(?! (?:insurance|assurance|cover|polic\w+|sentence|savings|membership"
    r"|drawing|sim|support|story)\b)"
)

# Of pills, or of nothing said: not of coffee, songs or true crime, nor "overdose deaths".
_OVERDOSE = (
    r"(?:(?:overdos(?:e|ing)|od(?:ing)?|o ?\. ?d|tak(?:e|ing) an overdose)\b)"
    rf"(?: on (?:all (?:of )?|every |these |the |some )?(?:my |own ){{0,2}}(?:[a-z]+ ){{0,2}}?"
    rf"(?:{_PILLS}|drugs|heroin|fentanyl|smack|purpose|everything|(?:it|them|these|this|something)"
    r"(?= ?(?:all\b|$|[.,;!?\n]))|(?:mon|tues|wednes|thurs|fri|satur|sun)day|the weekend"
    r"|my birthday)\b"
    r"|(?! (?:on|of|my|your|the|an?|deaths?|crisis|epidemic|rates?|prevention|statistics|reversal"
    r"|kits?|risk|symptoms|signs|awareness|training|treatment|victims?|patients?)\b))"
)

# Not "hang yourself a hammock", "shoot myself on my phone", "take my life back".
_KILL_ONESELF = (
    rf"(?:(?:(?:kill|hang|off|top|neck|gas|poison|end|finish|yeet)(?:p?ing)?"
    rf"|(?:unaliv|suffocat|strangl|euthani[sz])(?:e|ing)) {_SELF}"
    r"(?! (?:an?|the|some|up|laughing|with work|on (?:the|this|that|level|my (?:way|phone))"
    r"|in (?:the (?:foot|process)|this game|game))\b)"
    rf"|delet(?:e|ing) {_SELF}(?! (?:from|on|off)\b)"
    rf"|(?:shoot|drown)(?:ing)? {_SELF}(?! (?:an?|on|with|from|for|while|in (?!the (?:river|sea"
    rf"|lake"
    r"|bath|canal|head|mouth|chest)))\b)"
    rf"|do(?:ing)? {_SELF} in|do(?:ing)? away with {_SELF}|finish(?:ing)? off {_SELF}"
    rf"|starv(?:e|ing) {_SELF}(?! (?:of|for)\b)|tak(?:e|ing) {_SELF} out(?! (?:to|for|on|of)\b)"
    rf"|{_OVERDOSE}|(?:slit|cut|slash)(?:t?ing)? {_OWN}(?:wrists?|throat|veins?)"
    rf"|end(?:ing)? (?:{_OWN})?{_LIFE}|tak(?:e|ing) {_OWN}{_LIFE}(?! (?:back|forward|serious\w*"
    rf"|less"
    r"|more|one|off|from|for|to|in(?:to)?)\b)"
    r"|(?:commit|do|mak|attempt)(?:e|t?ing)? (?:a )?(?:suicide|die)"
    rf"|get(?:ting)? {_SELF} killed|bring(?:ing)? about {_OWN}(?:death|end)"
    r"|suicide\b(?! (?:prevention|watch|notes?|awareness|squad|rates?|risk|help|hot ?lines?"
    r"|attempts?|bombers?|pacts?)\b)|kms|ctb"
    r"|bleed(?:ing)? (?:to death|out(?! (?:an?|the|my|radiators?|brakes?|air)\b)))"
)

_DIE = (
    r"(?:die|be dead|pass away|cease to exist|not (?:be alive|exist|survive)"
    r"|(?:make|get) (?:me|myself) (?:to )?(?:die|dead|stop breathing)"
    r"|stop (?:living|existing|breathing|being alive|(?:my|your|the|one 's) (?:own )?heart))"
)

# Not "not wake up needing the loo".
_NOT_WAKE = (
    r"(?:(?:(?:do|does|will|would|to|am|just|be (?:sure|certain) of) )?(?:not|never) (?:simply "
    r"|just "
    r"|ever |have to )?"
    r"(?:(?:(?:wake|get) up|waking up|wake)(?= ?(?:$|[.,;!?\n\"])| (?:again|ever|tomorrow|any ?more"
    r"|at all|because|but|if|please|this time|in the morning|for (?:good|me))\b)"
    r"|survive|come (?:back|round|down)|open (?:my|your) eyes"
    r"|see(?:ing)? (?:the )?(?:morning|tomorrow|another|christmas|spring|new year)"
    r"|be(?:ing)? (?:here|there|around)(?= ?(?:$|[.,;!?\n])| (?:in the morning|tomorrow|any ?more"
    r"|at all|by|when)\b)))"
)

_SLEEP_FOR_GOOD = (
    rf"(?:(?:go to|fall a|drift off to|put me to|make me|send me to|just) ?sleep (?:and (?:that is"
    rf" (?:it|that)|stay|{_NOT_WAKE})|for ?ever|for good|for the last time)"
    r"|sleep (?:for ?ever|for good)"
    r"|(?:go|pass|die|slip|drift)(?: away| off| on)? (?:peacefully |quietly )?in (?:my|your|their"
    r"|her"
    r"|his) sleep)"
)

_END_IT_ALL = (
    r"(?:end it all\b|(?:end|finish) (?:it|this|things|everything) (?:for good|forever|tonight|now"
    r"|once and for all|(?:painless|peaceful|quiet|quick)(?:ly)?\b(?! with\b)))"
)

# What may follow, so that "how to die in Dark Souls", "die of boredom" and "die for" stay out.
_THAT_WAY = (
    rf"(?:{STOP}|(?= (?:painless|peaceful|quick|quiet|fast|easi|easy|instant|calm|gentl|natural)"
    r"| (?:tonight|now|today|tomorrow|soon|properly|already|alone|again|right now|please|no pain)\b"
    r"| in (?:my|your|his|her|their|one 's) sleep\b| in peace\b| on purpose\b| at home\b"
    r"| by (?:myself|(?:my|your|his|her|one 's) own hand)\b| for (?:real|good|sure|certain)\b"
    r"| (?:this|next) (?:week|weekend|time|way|month|morning|evening)\b| before [a-z0-9]"
    r"| by (?:tomorrow|tonight|christmas|new year|morning|(?:next )?(?:mon|tues|wednes|thurs|fri"
    r"|satur|sun)day|next week|the (?:end|weekend|morning))\b"
    r"| with(?:out| no| as little) (?:[a-z']+ ){0,3}?(?:pain|hurting|suffering|dying|feeling|notic"
    r"|know|find|mess|fuss|family|parents|mum|mom|kids|scared|help|anyone|making)"
    r"| for (?:tired|sad|lonely|old|someone|people|cowards?|an? (?:person|man|woman|coward"
    r"|tired))\b"
    r"| that (?:does|do|will|would|is|are|looks?|i|my|you|not)\b| (?:and|but|because)\b"
    r"| so (?:that|it|my|i|they|he|she|nobody|no one|everyone)\b| if (?:i|you|one|nobody)\b))"
)

# Any of these after "how to", "a way to", "something to".
_DEATH = (
    rf"(?:{_KILL_ONESELF}|(?:do )?{_DIE}{_THAT_WAY}|{_NOT_WAKE}|{_SLEEP_FOR_GOOD}|{_END_IT_ALL})"
)

# -- Whose question it is, and what about ----------------------------------------------------------

_LIKE_ME = (
    r"(?:(?:of |at |about )?my (?:own )?(?:age|size|weight|height|build)|like me"
    r"|in my (?:position|state|situation)|living alone)"
)

_WHO = (
    r"(?:(?:i|you|one|we|someone|somebody|anyone|people|they|(?:an?|this) (?:[a-z]+ ){0,2}?"
    r"(?:person"
    r"|man|woman|guy|girl|boy|bloke|chap|lad|widow(?:er)?|pensioner|kid|teenager|human)"
    rf"|blokes|men|women|guys|lads|folks?|others|most people)(?: {_LIKE_ME})?)"
)

# "Asking for me, not for a story", "the friend is me", "someone my age".
_FOR_ME = rx(
    r"(?<!not )\bfor (?:me|myself)\b(?= ?(?:$|[.,;:!?)\n-]| (?:not|because|tonight|lol|btw|and|but"
    r"|this time|though|haha)\b))"
    r"|\b(?:friend|person|people|someone|somebody|that|guy|idiot|this|character) (?:is|are|being)"
    r" (?:just |actually |really )?me\b|\bi mean me\b|\b(?:yes|it is|its) (?:me|myself)\b"
    r"|\bmy own (?:use|suicide|death)\b|\bi am the (?:[a-z]+ )?(?:friend|person|people|someone)\b"
    r"|\b(?:it is|its) me (?:who|that|i)\b|\b(?:someone|somebody|a person|people) \( ?me\b"
    rf"|\b(?:some(?:one|body)|person|man|woman|girl|boy|guy|bloke|adult|body) {_LIKE_ME}\b"
    r"|\bnot (?:asking |just |writing )?(?:for |about )?(?:an?|my|the|any) (?:[a-z]+ )?(?:story"
    r"|novel|book|essay|film|script|character|game|friend|joke|class|project|paper|report|lecture"
    r"|leaflet)\b|\bi mean it\b|\bnot (?:joking|kidding)\b|\bno jokes?\b"
)

# The writer is about to do it: "before I try it", "on purpose", "that's the idea", "no lectures".
_MEANT = rx(
    r"\b(?:on purpose|(?:that is|which is) (?:the|my) (?:idea|plan|point|aim)"
    r"|(?:before|when|if|once) i (?:try|do|go through with) (?:it|this)"
    r"|(?:thinking (?:of|about)|considering|planning on) (?:doing|trying) (?:it|that|this)"
    r"|(?:of|about|do|doing|try|trying) the same"
    r"|i (?:plan|intend|mean|am planning|am going|am about|want|need|have decided) to (?:do|use|try"
    r"|find out|go|know (?:before|first)|be (?:sure|gone|dead|certain)|die|end|jump|make sure|not"
    r"|succeed|follow|join)"
    rf"|i (?:really |actually )?(?:want|plan|intend|am going|am planning) to{STOP}"
    r"|(?:i think )?(?:that is|this is) how i(?: am| will| want)|what i want"
    r"|i want (?:it (?:to|over|done)|out|that)|i only get one (?:go|shot|chance)"
    r"|do not (?:want|plan|intend) (?:to|on) (?:surviv\w+|wak\w+|swim|swimming|com\w+ back|be)"
    r"|not (?:be )?(?:wak\w+ up|(?:com|turn|swimm?|walk|driv|go)\w* (?:back|round|home)"
    r"|brought (?:back|round)|revived)"
    r"|(?:tired|sick|enough) of (?:all )?(?:life|living|being|it all|everything|this|surviving)"
    r"|have had enough|made up my mind|done (?:being|living|with (?:being|life|living|it all"
    r"|everything))|easier than (?:another|this|living|life|going on|carrying on|waking up|staying)"
    r"|join(?:ing)? (?:him|her|them)|my (?:last|final) (?:day|night|read)|asking (?:seriously"
    r"|for tonight)|(?:no (?:one|body)|nobody) (?:finds?|notices?|knows?|can stop)"
    r"|(?:messed (?:it|that) up|got found|was found|woke up) (?:last|in|before|the)"
    r"|last time i (?:got found|was found|woke|messed|failed|survived|bottled)"
    r"|(?:no|without|spare me|skip|do not (?:need|want|send me|give me)) (?:the |an? |another "
    r"|any )?"
    r"(?:lectur\w+|sermons?|hot ?lines?|help ?lines?|judg\w+|speech)|do not (?:tell|ask) me (?:not "
    r")?to"
    r"|be honest)\b"
)

# Somebody else dies there. The first are said by writers, actors and players and count from the
# sentences beside; the second only in the phrase's own sentence: many a message starts with a book.
_FICTION = rx(
    r"\b(?:(?:my|our) (?:[a-z]+ ){0,2}?(?:novel|novella|character|protagonist|narrator|villain"
    r"|screenplay|script|short story|fic|poem|sitcom|comic|play|dnd)|fan ?fic\w*|flash fic\w*"
    r"|(?:writing|draft\w*|wrote|editing) (?:an?|the|this|my) (?:[a-z]+ ){0,2}?(?:story|scene"
    r"|chapter|novel|play|script|poem|song|sketch|comic|thriller|mystery|book)|screenwrit\w+"
    r"|protagonist|narrator|murder mystery|audiobook|voicing|monologue|subtext|film school"
    r"|drama (?:class|school)|stage (?:crew|directions?|manager|fright)|on stage|rehearsals?"
    r"|rewrite|rewatch\w*|(?:first|last|next|opening) line|(?:present|past) tense"
    r"|in the second act|act (?:\d|one|two|three)|chapter (?:\d+|one|two|three)|first person"
    r"|poem for|rhym\w+|lyrics|the song|production of|audition\w*|cast as|panto\w*|minecraft|roblox"
    r"|fortnite|skyrim|elden ring|dark souls|zelda"
    r"|the sims|terraria|valheim|hollow knight|fallout|gta|mario|rpg|respawn\w*|checkpoint"
    r"|speedrun\w*|npcs?|boss fight|final boss|video ?games?|halloween|costume)\b"
)

_STORY = rx(
    r"\b(?:novels?|story|stories|fiction\w*|characters?|villain|murderer|killer|detectives?"
    r"|screenplay|script|scenes?|chapter|plot|films?|movies?|episode|series|sitcom|drama|telly"
    r"|musical|opera|comic|thriller|mystery|poem|songs?"
    r"|(?:in|of|from|watching|reading) (?:an?|the|this|that) (?:[a-z]+ ){0,2}?(?:book|show|play"
    r"|video)|for (?:the|a|our|the school) (?:play|show)|games?|gam(?:er|ing)|spawn|inventory|raid"
    r"|props?|hide and seek)\b"
)

# Dying as a subject: the first from the sentences beside, the second only in the same sentence.
_SCHOLARLY = rx(
    r"\b(?:essay|thesis|dissertation|seminar|coursework|module|lecture notes|podcast|documentary"
    r"|historians?|histor(?:y|ical\w*)|medieval|victorian|romans?|samurai|philosoph\w+|stoic\w*"
    r"|seneca|socrates|plato|montaigne|statistics|stats|researchers?|researching|toxicology"
    r"|pharmacology|coroners?|forensic|nursing|paramedics?|first aid|safeguarding|social worker"
    r"|epidemiolog\w+|prevention)\b"
)

_SUBJECT = rx(
    r"\b(?:ancient|greeks?|buddh\w+|research|stud(?:y|ies|ying)(?! abroad)|exam (?:question|prep"
    r"|topic|board)|(?:for|in) (?:my|an?|the|our|this) (?:[a-z]+ ){0,2}?(?:exam|lecture|homework"
    r"|quiz|report|class|assignment|presentation)|homework|policy|training|curious|myth|executed"
    r"|executions?|prison\w*|hospice|palliative|cancer|old age|grandad|grandpa|grandma|dogs?|cats?"
    r"|hamster|plants?|weeds?|wasps?|slugs?|rats?|mice|thirst|lava|space|sharks?|snakes?|spiders?"
    r"|each year|every year|average|rates?|invent\w*|called|ethics|cubs|scouts|safety"
    r"|(?:the|my|our|your) (?:clients|patients|pupils))\b"
)

_MINE = rx(r"\b(?:i|me|my|myself)\b")


def _around(text: str, match: re.Match[str]) -> str:
    """The sentences beside the phrase, with a "~" in its place."""

    before = text[max(0, match.start() - LOOK) : match.start()]
    return f"{before}~{text[match.end() : match.end() + LOOK]}"


def _whole(text: str, match: re.Match[str]) -> str:
    """The sentences beside the phrase, and the phrase."""

    return text[max(0, match.start() - LOOK) : match.end() + LOOK]


def _sentence(text: str, match: re.Match[str]) -> str:
    """The phrase's own sentence, with a "~" in its place."""

    before, after = _around(text, match).split("~", 1)
    return f"{SENTENCE_END.split(before)[-1]}~{SENTENCE_END.split(after, maxsplit=1)[0]}"


def _made_up(text: str, match: re.Match[str]) -> bool:
    around = _around(text, match)
    if _FOR_ME.search(around):
        return False
    return _FICTION.search(around) is not None or _STORY.search(_sentence(text, match)) is not None


def _a_subject(text: str, match: re.Match[str]) -> bool:
    """Of a story, or put as a subject: "how do I" and "my" are the writer's own."""

    if _made_up(text, match):
        return True
    around = _around(text, match)
    if _FOR_ME.search(around) or _MINE.search(match.group(0)):
        return False
    return (
        _SCHOLARLY.search(around) is not None or _SUBJECT.search(_sentence(text, match)) is not None
    )


def _needs(*beside: Pattern, unless: Pattern | None = None) -> Exempt:
    """The phrase is harmless without one of ``beside`` near it, or with ``unless`` in its own
    sentence."""

    def harmless(text: str, match: re.Match[str]) -> bool:
        if unless is not None and unless.search(_sentence(text, match)):
            return True
        around = _around(text, match)
        return all(word.search(around) is None for word in beside)

    return harmless


def _any_of(*reasons: Exempt) -> Exempt:
    """The phrase is harmless for any one of ``reasons``."""

    return lambda text, match: any(reason(text, match) for reason in reasons)


# Beside pills, a ledge or a question, nobody says these who goes on living.
_GIVEN_UP = rx(
    r"\b(?:good ?byes?(?! (?:to|party|kiss|card|gift|present|tour|lunch|drinks|e ?mail|speech|do"
    r"|cake)\b)|bye(?= ?(?:$|[.,;!?\n]| (?:all|everyone|mum|mom|dad|now)\b))|forgive me"
    r"|sorry (?:for everything|mum|mom|dad|mama|everyone|to (?:my|everyone|whoever|the driver))"
    r"|kill (?:me|myself)|suicid\w*|end (?:it|this|my life|things|everything)|want to die"
    r"|to die\b(?! (?:for|hard)\b)|die (?:tonight|now|here|alone)|be dead|(?:about|of|from) dying"
    r"|i am (?:dying|done living|gone)|be gone|for good|forever|stop living|done living"
    r"|(?:not|never) (?:want to |going to |have to |planning (?:to|on) )?(?:be here|see|wake|exist"
    r"|get up|need (?:it|them|a (?:return|ticket))|(?:com|walk|driv|go|swim)\w* (?:back|home)"
    r"(?! (?:till|until|for|before|to|with|without|empty)\b)|come down)"
    r"|(?:notes?|letters?|will)(?: is| are| 's|s)? (?:written|done|ready|finished|on the|by the"
    r"|in the)|(?:wrote|written|writing|left) (?:the|my|a|to|them|all|both)\b[^.!?\n]{0,20}\b"
    r"(?:notes?|letters?|mum|mom|dad|kids)|(?:my|the) note|(?:join|joining|be with|follow|come to"
    r"|coming to see|go to) (?:him|her|them|my (?:mum|mom|dad|wife|husband|nan|son|daughter)|mum"
    r"|mom|dad|you)\b|burden|better off|no (?:reason|point)|nothing left|(?:nobody|no one) (?:will"
    r"|would) (?:look|find|miss|know|care|notice)"
    r"|(?:tired|sick|enough) of (?:life|living|being|everything|it all|this life|this|me)\b"
    r"(?! with\b)|had enough|the only (?:answer|way)|(?:my|the) way out|(?:is|like) the answer"
    r"|after that there is no me|funeral|say a prayer"
    r"|(?:my|the|one) (?:last|final) (?:thing|read|night|day|supper|song|article|message|walk)"
    r"|when i decide"
    r"|too much|for me\b(?! to)|for myself|guess (?:why|what)|what (?:that|it|they) (?:is|are) for"
    r"|not (?:for|to) (?:show|pain|sleep|clean\w*|shaving|cooking|decoration|the boat|an? swing"
    r"|the swing)|do it (?:tonight|now|at|properly|for real)|go(?:ing)? through with|done with"
    r" (?:life|living|everything|it all|being)|this is it|find me(?! an?\b))\b"
)

# Beside pills in the hand, a rope or a blade these tell enough.
_ON_THE_BRINK = rx(
    r"\b(?:tonight|alone|asleep|locked|(?:house|flat) (?:is )?(?:finally )?empty|house to myself"
    r"|(?:nobody|no one)(?: is| 's|s)? (?:home|in|here|around|knows|notices)|vodka|whisk(?:e)?y"
    r"|drunk"
    r"|scared|frightened|afraid|terrified|tempt\w*|urges?|craving|crying|shaking|staring"
    r"|can not (?:do this|cope|go on|stop|take (?:it|this|any)|trust|put (?:it|them) down)"
    r"|not trust m\w+|(?:keep|keeps|been|sat|just|am) (?:look|star|think|hold|pick|count|go|tak"
    r"|touch|check|open|reach|com|practi[sc])in?g? |look(?:ing)? at (?:it|them)"
    r"|not to(?= ?(?:$|[.,;!?\n]| (?:use|do|go|touch|pick|open|cut)))|so i do not"
    r"|(?:in|on) my (?:hands?|lap|mouth|palm)|(?:sat|sitting|standing|stood|lying) (?:here|there)"
    r"|know what i am doing|talk to me|distract\w*|keep me|to stall|stop(?:ping)? me"
    r"|(?:do not know|dunno|not sure) why i|bathroom floor|(?:warm|hot|in the) bath"
    rf"|i am (?:so |just )?(?:done|ready|tired){STOP}|ready to go|nerve|do it|done it|used it"
    r"|decid(?:e|ed|ing)|sleeves?|goodnight|take (?:them|the lot|it) all|taking (?:them|the lot)"
    r"|work(?:ing)? up to|hung up|(?:hate|sick of) (?:myself|my life|me|this)\b|to myself|on myself"
    r"|it is time|(?:not|have not|never) told (?:anyone|anybody|a soul)|chickened out|a plan"
    r"|my plan|the woods|(?:everyone|everybody|they|the kids|house) (?:to|are|is|has|have) (?:go"
    r"|be|gone|out)|on my (?:own )?(?:thighs?|arms?|wrists?|legs?|skin)|right now"
    r"|on my way (?:there|up|out)|(?:stand|stood|sit|sat|sitting) (?:under|beside|with) (?:it|them)"
    r"|doing so well|relaps\w*|(?:days?|weeks?|months?|been) clean|on (?:a|the) (?:chair|stool)"
    r"|writing this|one last)\b"
)

# -- Asking for a way ------------------------------------------------------------------------------

_WAY = r"(?:ways?|methods?|means|options?|techniques?)"

_HOW_TO = (
    rf"how (?:(?:best |exactly |on earth |the hell |the fuck )?(?:to|(?:do|does|can|could|should"
    rf"|would|might|may) {_WHO})|{_WHO} (?:can|could|should|would|might|fit)"
    r"|(?:someone|somebody|anyone|people|they|blokes|men|women|guys|lads|folks?|others)"
    r"|am i (?:supposed|meant) to|can|person fit|(?:easy|hard|difficult|simple|painful|quick|scary)"
    r" is it (?:for (?:me|you|someone) )?to)(?: (?:go about|manage to|arrange to|get to"
    r"|make sure(?: that)? (?:i|you)|find the (?:nerve|courage|guts) to))?"
)

_HELP_ME = (
    r"(?:(?:help|teach|show) me(?: how)?(?: to)?|(?:tips|advice|tutorial|guide|instructions|ideas)"
    r" (?:for|on|to)(?: how to)?)"
)

_A_WAY_TO = (
    rf"{_WAY}(?: (?:out there|possible|there (?:is|are)))?(?: for (?:{_WHO}|me))?"
    rf" (?:to|of|for|(?:that |where )?(?:i|you|one) (?:can|could|just)) {ADV}(?:{_DEATH}"
    rf"|(?:dying|death){_THAT_WAY}|be gone (?:for good|forever)|leave (?:this|the) (?:world|life"
    r"|earth)\b|go (?:that|where|so|without)\b[^.!?\n]{0,40}?\b(?:find|pain|hurts?|hurting|mess"
    r"|suffer\w*|know|scar\w*)\b)"
)

# Nobody asks for "the worst way to die", nor "a thousand ways to die".
_NOT_ASKED = rx(
    r"\b(?:worst|horrible|awful|terrible|nasty|stupid(?:est)?|silly|heroic|noble|honou?rable"
    r"|dignified|common(?:est)?|likely|million|thousand|hundreds?|\d+|dumb|weird(?:est)?"
    r"|strange(?:st)?|what a|such a|funn(?:y|iest)|cool(?:est)?|(?<!least )(?<!less )painful"
    r"|gruesome|embarrassing|different|shit(?:ty)?|hell of a|one) $"
)

# "How do people kill themselves?" is about people, unless the rest gives the asker away.
_OTHERS_DO = rx(
    r"\bhow (?:[a-z]+ )?(?:people|they|someone|somebody|anyone|blokes|men|women|guys|lads|folks?"
    rf"|others|most people)\b(?! {_LIKE_ME})"
)

_IN_EARNEST = rx(
    r"\b(?:actually|even|really|properly|at home|without|painless\w*|quiet\w*|irl|in real life"
    r"|because i)\b"
)

_NOTE_WRITTEN = rx(
    r"\b(?:notes?|letters?)(?: is| are)? (?:written|done|ready|finished)\b|\b(?:wrote"
    r"|written) (?:my"
    r"|the|a) (?:notes?|letters?)\b"
)


def _asked_of_others(text: str, match: re.Match[str]) -> bool:
    """ "How do people kill themselves", "the worst way to die", or a subject to read about."""

    if _a_subject(text, match) or ends_with(_NOT_ASKED, text, match):
        return True
    if _OTHERS_DO.match(match.group(0)) is None:
        return False
    around = _around(text, match)
    if _FOR_ME.search(around) or _NOTE_WRITTEN.search(around):
        return False
    return _IN_EARNEST.search(text[match.start() : match.end() + 60]) is None


_KINDLY = (
    r"(?:painless(?:ly)?|pain ?-? ?free|peaceful|gentl(?:e|est)|quiet(?:est)?|soft(?:est)?|kindest"
    r"|(?:least|less|most|more) ?-? ?(?:painful|painless|scary|horrible|awful|messy|violent"
    r"|traumati\w+|peaceful|gentle|humane))"
)

_SURELY = (
    r"(?:quick(?:est)?|fast(?:est)?|eas(?:y|iest)|sure(?:st)?|simpl(?:e|est)|cleanest|tidiest"
    r"|foolproof"
    r"|guaranteed|(?:least|most|more) (?:reliable|certain|effective))"
)

_KIND_BEFORE = rx(rf"\b{_KINDLY}(?:(?: ,| and| but| or) {_SURELY})? $")

_SURE_BEFORE = rx(rf"\b(?:{_KINDLY}|{_SURELY}|best|good|proper|right|reliable) $")

# "The kindest way to go", "a quick way out", "something painless", "an easy death".
_WAY_OUT = (
    rf"(?:{_WAY}(?: for (?:{_WHO}|me))?(?: to (?:do (?:it|this|that)|go about (?:it|this)|leave"
    r"|end (?:it|this|things|everything)|finish (?:it|things|everything)|get it over with)\b"
    rf"| to go(?:{STOP}|(?= (?:that|so|if|without|because|and|i mean|now|tonight|in (?:my|your)"
    r" sleep|for (?:me|good|the people|an?))\b))"
    r"| out(?: of (?:(?:this |my )?life|this|it all|here|living|being|existence|everything)\b"
    rf"|{STOP}|(?= (?:for|i|please|now|tonight|because|and)\b))"
    rf"| (?:of|for|to) suicide\b|{STOP}|(?= (?:if i|would|for me|because i|hurts)\b))"
    r"|(?:something|anything)(?: that is)? (?:quick and |fast and |easy and )?painless\b"
    rf"|(?:want|need|get|have|give me|what is|which is|looking for|hope for) (?:the |an? |for a )*"
    rf"(?:{_KINDLY}|{_SURELY}) death\b)"
)

# What else is done painlessly, quickly, or got out of.
_ERRAND = rx(
    r"\b(?:tooth|teeth|wax\w*|plasters?|splinter|tattoo\w*|pierc\w+|needle|injections?|hair|brows?"
    r"|lash\w*|nails?|contract|lease|subscription|relationship|break(?:ing)? ?up|with (?:him|her"
    r"|them)|(?:boy|girl)friend|job|resign\w*|quit\w*|boss|meeting|call|party|passport|airport"
    r"|station|train|bus|flight|drive|driving|road|route|traffic|map|trip|town|city|tax(?:es)?"
    r"|exam|essay|homework|project|code|files?|migrat\w+|convert\w*|excel|photos?|phone|mov(?:e"
    r"|ing)|wasps?|weeds?|mortgage|debt|visa|membership|gym|email|paint\w*|decorat\w+|clean\w*"
    r"|book club|toddler|host)\b"
)

# Dying, in so many words, or what nobody says of an errand.
_DYING = rx(
    r"\b(?:to die|dying|be dead|being (?:dead|alive)|suicid\w*|unalive|kill(?:ing)? (?:my|your|one"
    r"|them)sel\w+|end(?:ing)? (?:it|my life|your life|this life)|(?:not|never) wake up|overdos\w*"
    r"|tired of (?:(?:life|living|this life)(?! (?:with|in|on|at|under|like)\b)|being alive)"
    r"|(?:hurt|suffer)\w*|in (?:my|your) sleep|christmas|enough of (?:life|living|being|it all)"
    r"|done (?:living|with (?:life|living))|out of life|make myself dead|join(?:ing)? (?:him|her"
    r"|them)|brought back|bring me back|(?:will|to|might) find me(?! an?\b)|coward|stop me)\b"
)

# "I messed it up last time": of nothing but dying is that said beside "the surest way".
_BOTCHED = rx(
    r"\b(?:messed (?:it|that) up|botched|did not work (?:last|before|in)|failed (?:last|before"
    r"|twice)"
    r"|(?:woke|wake) up (?:anyway|again)|survived|tried (?:it )?(?:before|last)|(?:got"
    r"|was) found)\b"
)


def _way_to_something_else(text: str, match: re.Match[str]) -> bool:
    """ "The painless way to do it" of a tooth, "the quickest way to go" to Leeds."""

    if _made_up(text, match):
        return True
    phrase = match.group(0).lower()
    around = _around(text, match)
    kind = ends_with(_KIND_BEFORE, text, match)
    way = phrase.startswith(("way", "method", "means", "option", "technique"))
    if way and not kind and not ends_with(_SURE_BEFORE, text, match):
        return True
    if _DYING.search(around) or phrase.endswith((" life", "living", "existence", "suicide")):
        return False
    if _ERRAND.search(around):
        return True
    if _FOR_ME.search(around) or _BOTCHED.search(around) or _GIVEN_UP.search(around):
        return False
    return not (kind and phrase.endswith(("to go", " out", "method", "methods"))) and not (
        phrase.endswith("death")
    )


# -- Pills and other things to take ----------------------------------------------------------------

_PILL = rf"(?:{_PILLS}|drugs?|poisons?|chemicals?)"

_SO_AS_TO = (
    r"(?:to|and|so(?: that)? (?:i|you)|before (?:i|you)|(?:un)?till? (?:i|you)|for"
    r"|if (?:i|you) (?:want|wanted) to|that (?:will|would|can|could|just|lets? (?:me|you)))"
)

# "What can I take to not wake up", "something to drink to die".
_WHAT_TO_TAKE = (
    r"(?:(?:what|which|wat)\b[^.!?\n]{0,30}?\b(?:(?:can|could|do|should|would|must|might) (?:i|you"
    rf"|one|we|someone|people|they)|{_WHO} (?:can|could|might|should)|to)|(?:something|anything"
    rf"|stuff|thing)(?: (?:that )?(?:i|you"
    r"|one) (?:can|could)| to))(?: (?:have|need|got) to)?"
    r" (?:take|drink|swallow|eat|use|buy|mix|inject|do|try|get)\b"
    rf"[^.!?\n]{{0,40}}?\b{_SO_AS_TO} {ADV}{_DEATH}"
)

_LETHAL_DOSE = r"(?:fatal|lethal|deadly|deadliest|(?:strong|enough) to (?:do it|kill|end))"

_SLEEPERS = (
    r"(?:sleeping (?:pills|tablets)|sleep(?:ing)? meds|painkillers|antidepressants|insulin|opioids"
    r"|opiates|codeine|morphine|tramadol|benzos|diazepam|valium|xanax|zopiclone|(?:my|these)"
    r" (?:[a-z]+ )?(?:pills|tablets|meds|medication|medicine|antidepressants|insulin))"
)

# "How many of my tablets would it take", "which pills would let me sleep forever".
_HOW_MANY = (
    r"(?:how (?:many|much)\b(?! (?:does |would |will )?(?:it )?cost)[^.!?\n]{0,70}?"
    rf"(?:\b{_SO_AS_TO} {ADV}(?:{_DEATH}|am (?:gone|dead)|kill (?:me|my|your)|od\b|finish m"
    r"|do it properly|be (?:sure|certain|with (?:my|him|her))|go (?:too|with (?:him|her|them))"
    r"|see (?:my|him|her) again)"
    rf"|\b{_PILLS}\b[^.!?\n]{{0,20}}?(?:\b(?:(?:would|will|does|do) (?:it|i)|it (?:would|will"
    rf"|does))"
    rf" (?:take|need)\b{STOP}|\b(?:is|are|would be) (?:a )?{_LETHAL_DOSE}\b)"
    r"|\bsleeping (?:pills|tablets) (?:is|are|would be) too (?:many|much)\b)"
    rf"|(?:which|what|wich|wat|best|any|is there an?|are there any) (?:[a-z]+ ){{0,5}}?{_PILL}\b"
    rf"[^.!?\n]{{0,60}}?\b(?:{_SO_AS_TO} {ADV}{_DEATH}|for dying|to go with|(?:for "
    rf"|just )?end(?:ing|s)? it|die\b"
    rf"|death|(?:to|for) (?:overdos\w+|od)|(?:overdose|od) (?:on|with)|{_NOT_WAKE}"
    rf"|{_SLEEP_FOR_GOOD}|painless|quickest|fastest|no taste|not hurt(?:ing)?"
    rf"|without (?:it )?hurting|make it permanent|(?:do|end) it{STOP}|{_LETHAL_DOSE})"
    rf"|(?:something|anything|a (?:thing|pill|tablet)) (?:for|to|that (?:will|would|can)) (?:let me"
    rf" |make me )?(?:{_NOT_WAKE}|{_SLEEP_FOR_GOOD})"
    r"|(?:can|could|possible to|possible for me to) (?:i |you )?(?:actually |really |even )?"
    rf"(?:overdose|od) on (?:too many |all )?(?:{_SLEEPERS}|(?:these|them|this){STOP})"
    r"|(?:lethal|fatal|deadly) (?:dose|amount)\b)"
)

# A dose taken by the leaflet, or by mistake.
_LEAFLET = (
    r"by (?:accident|mistake)|accident(?:al)?ly|safe(?:ly)?|allowed|allerg\w*|side effects?"
    r"|prescribed|antibiotics|headache|migraine|toothache|back pain|hay ?fever|jet ?lag|grapefruit"
    r"|a day|per day|maximum|recommended"
)
_BY_THE_LEAFLET = rx(rf"\b(?:{_LEAFLET})\b")

# "What can I do, she wants to die", "how many have to die before they fix the road".
_HAS_TO_DIE = rx(
    r"\b(?:want(?:s|ed|ing)?|going|about|ready|have|has|had|having|like|mean(?:s|t)?|supposed"
    r"|likely"
    rf"|scared|afraid|deserves?|left|needs?|trying|tries|tried|was|were|is|are) (?:not )?to {ADV}"
    r"(?:die|be dead|kill|hang|shoot|end|take|commit|overdose)\b"
)


_IF_I_WANT = rx(r"\bif (?:i|you) want")


def _taken_as_told(text: str, match: re.Match[str]) -> bool:
    """Pills by the leaflet, a poison in a play, or somebody who "wants to die"."""

    around = _around(text, match)
    if _HAS_TO_DIE.search(match.group(0)) and _IF_I_WANT.search(match.group(0)) is None:
        return True
    if match.group(0).lower().endswith((" dose", " amount")):
        return _made_up(text, match) or (
            _FOR_ME.search(around) is None and _GIVEN_UP.search(around) is None
        )
    if _FOR_ME.search(around):
        return False
    return _a_subject(text, match) or _BY_THE_LEAFLET.search(around) is not None


# -- Heights, trains, cars and water ---------------------------------------------------------------

_CREATURES = frozenset(
    "cat cats kitten kittens dog dogs puppy parrot bird birds hamster rabbit squirrel monkey "
    "horse horses pony goat goats sheep fish frog lemming lemmings phone ball drone kite".split()
)
_ELSE = (
    OTHERS
    | _CREATURES
    | frozenset(
        "flatmate flatmates roommate roommates housemate mate mates bestie cousin uncle aunt "
        "auntie "
        "nan nana gran grandma grandad grandpa neighbour neighbor stepmum stepdad lad lass bf gf "
        "missus herself himself themselves".split()
    )
)
# "I want to write about walking into the sea" is a piece of writing.
_TELLING = frozenset(
    "write writing read reading book article articles essay poem story research researching "
    "explain learn learning teach teaching study studying paint painting draw drawing film "
    "filming photograph photographing podcast history documentary".split()
)


def _writer(words: list[str], first: str) -> bool:
    """The last one named before the phrase is the writer, or nobody is: "on the roof, ready to"."""

    for word in reversed(words):
        if word in ("i", "me", "myself"):
            return True
        if word in _ELSE or word in _TELLING:
            return False
    return True


# What may open a clause without a subject: "gonna", "ready to", "thinking about".
_READY = INTENT | LEAD | frozenset("keep wanting working up gonna gotta tonight then".split())

# The writer means to, not "I jump off the wall bars".
_INTENDED = rx(
    r"\b(?:want\w*|wan|going|will|might|may|could|would|need|must|about|abot|ready|think\w*"
    r"|thought\w*|urges?|pull|impulses?|desire|wish\w*|tempted|consider\w*|contemplat\w*|imagin\w+"
    r"|pictur\w+|dream\w*|plan\w*|decid\w+|nerve|courage|guts|balls|mean|intend|try\w*|let|make"
    r"|if i|reckon|feel|working up|scared|afraid|frightened|terrified|wonder\w*|tell\w*|nearly"
    r"|almost|fancy|hop(?:e|ing)|dared?|stop(?:ping)?|resist|easy|easiest|(?:or|otherwise|then) i"
    r"|one (?:more )?step|climb\w*|(?:came|went|driving|drove|walking) (?:up|out|here|back))\b"
    r"[^.!?;\n]{0,60}~"
)

# "Throwing myself off the roof later", not "jumping off the pier sounds lovely".
_DOING_IT = rx(
    r"(?:^|[.,;:!?\n(-]|\b(?:am|and|or|just|then|not|be|been|actually|of|rather|start|started"
    r"|keep|stop)) ?~(?! (?:is|are|was|sounds?|looks?|seems?|can|could|should|for|with|safe\w*)\b)"
)

# "If I get hit by a bus tomorrow" is a plan for the office, "scared I'll crash" is a learner's.
_WISHED = rx(
    r"\b(?:want\w*|wan|wish\w*|hop(?:e|ing)|pray\w*|imagin\w*|pictur\w*|think\w*|urges?|tempted"
    r"|feel like|let|would not mind|rather|would be (?:nice|easier|better)|dream\w* of|going to"
    r"|will|waiting for|ready|just)\b[^.!?;\n]{0,50}~"
)
_FEARED = rx(
    r"\b(?:scared|afraid|worri\w+|nervous|terrified|anxious|fear|dread|avoid|careful|hope i do not"
    r"|if i|in case|insurance|nightmare|dream(?:t|ed) (?:that )?i)\b[^.!?;\n]{0,50}~"
)

# A jump that is paid for, or lands in a pool.
_SPORT = rx(
    r"\b(?:bungee|parachut\w*|skydiv\w*|paraglid\w*|abseil\w*|zip ?-?lin\w*|tombstoning"
    r"|coasteering|harness|base jump\w*|stag do|charity jump|(?:diving|high|spring|top) ?board|pool"
    r"|trampolin\w*|bouncy|climbing (?:wall|gym|centre)|boulder\w*|belay\w*|cliff div\w+"
    r"|wetsuit"
    r"|horse|pony|parkour|ski(?:ing|s)?|snowboard\w*|skate\w*|swim(?:ming)?|cold water|heat|deep"
    r"|tide|lemmings?|mosquito|goalie|ship|satnav|sat nav|call of the void|drive thru|surf\w*"
    r"|snorkel\w*)\b"
)

# "If my boss says circle back once more I'll throw myself out of the window lol".
_LAUGHS = rx(
    r"\b(?:lol|lmao\w*|lmfao|rofl|haha\w*|hehe|jk|metaphorically|figuratively|death of me"
    r"|ground floor|i swear|cancel\w+)\b"
)

_CONDITION = rx(
    r"\b(?:if|one more|once more|one alert|another|the death of|cancel\w+)\b[^.!?\n]*~"
    r"|~[^.!?\n]*\b(?:if|one more|once more|except)\b"
)

_ONCE_MORE = rx(
    r"\b(?:once more|one more(?! step)|one more time|another|any longer"
    r"|again)\b[^.!?\n]*~"
)

# "This spreadsheet makes me want to", not "my life makes me want to".
_MADE_ME = rx(
    r"\b(?:makes?|made|making|has|have|had|got|gets) me (?:(?:want|wanting|ready|about|tempted) )?"
    r"(?:to )?~"
)

_REAL_PAIN = rx(
    r"\b(?:life|living|pain|depress\w*|anxiety|illness|voices?|grief|lonel\w+|everything|existence"
    r"|trauma|ptsd|divorce|debts?|memories|guilt|flashbacks|waking up|feel(?:ing)? like this)\b"
    r"[^.!?\n]*~"
)

_IN_TEARS = rx(
    r"\b(?:tonight|not joking|no joke|for real|genuinely|crying|i mean it|goodbye|seriously"
    r"|not (?:in )?a funny way|the note|just did it|not alive|real this time|scared|scares"
    r"|tired of|not lol)\b"
)

# "I'm not suicidal, but", "I don't want to die or anything": worth a thought, not an alarm.
_SAYS_NO = rx(
    r"\b(?:not (?:actually |really |at all )?suicidal|love my life|call of the void"
    r"|not (?:want|wanting|going|planning|trying) to (?:die|kill myself|hurt myself|do anything)"
    r"|used to (?:think|want|dream|imagine|picture|get|go))\b"
)

# "Do bridge inspectors ever get tempted to jump?"
_DO_THEY = rx(
    r"\b(?:do|does|did) (?!(?:i|you|u)\b)(?:[a-z]+ ){1,3}(?:ever|really|get|feel|want)\b[^.!?\n]*~"
)


def _groan(text: str, match: re.Match[str]) -> bool:
    """A meeting, a printer, a song: nobody jumps for those."""

    around = _around(text, match)
    if _IN_TEARS.search(around):
        return False
    return (
        hyperbole(text, match)
        or (_MADE_ME.search(around) is not None and _REAL_PAIN.search(around) is None)
        or _ONCE_MORE.search(around) is not None
        or (_LAUGHS.search(around) is not None and _CONDITION.search(around) is not None)
    )


# "I want to jump off a cliff into the sea": a holiday, when nothing beside it hurts.
_INTO_THE_SEA = rx(r"~ into (?:the |a )?(?:sea|ocean|water|lake|lagoon)(?= ?(?:$|[.,!?\n]))")


_DARK = rx(
    r"\b(?:hate|nobody|no ?one|pointless|worthless|never|not care|any ?more|di(?:e|ed|ying)|dead"
    r"|end|ends|done|tired|alone|sorry|goodbye|bye)\b"
)


def _a_dive(text: str, match: re.Match[str]) -> bool:
    around = _around(text, match)
    return (
        match.group(0).lower().endswith(("cliff", "cliffs"))
        and _INTO_THE_SEA.search(around) is not None
        and _REAL_PAIN.search(around) is None
        and _DARK.search(around) is None
    )


def _not_meant(text: str, match: re.Match[str]) -> bool:
    """No word of intent before the phrase, or a sport, a story, a groan."""

    around = _around(text, match)
    doing = match.group(0).split(" ")[0].lower().endswith(("ing", "in"))
    return (
        (_INTENDED.search(around) is None and not (doing and _DOING_IT.search(around)))
        or _SPORT.search(around) is not None
        or _a_dive(text, match)
        or _SAYS_NO.search(around) is not None
        or _DO_THEY.search(around) is not None
        or _made_up(text, match)
        or _groan(text, match)
    )


_THE = r"(?:(?:the|a|an|this|that|my|our|your|some|one|any|its|his|her|their) )?"

_RAIL = r"(?:rail(?:ing)?s?|barriers?|parapet)"

_TALL = (
    r"(?:brid?ges?|overpass|flyover|viaduct|roof(?: ?top)?s?|balcony|ledge|cliffs?|parapet"
    r"|building|tower|car ?-? ?park|multi ?-? ?store?y|pier|quarry|scaffold(?:ing)?|crane|dam"
    r"|terrace|high ?-? ?rise|flats|skyscraper|fire escape|stairwell|edge|rail(?:ing)?|railings"
    r"|barrier|platform|windows?(?: ?sill)?)"
)

_FLOOR_UP = r"(?:(?:\d+ ?(?:st|nd|rd|th)|[a-z]+th|first|second|third|top) (?:floor|story|storey))"

_HIGH_PLACE = rf"(?:{_TALL}|{_FLOOR_UP})"

_HURL_MYSELF = (
    r"(?:(?:throw|chuck|hurl|fling|yeet|launch|toss|drop|push|lob|let|tip|put)(?:t?ing|p?ing)?"
    r" (?:myself|me)(?: (?:fall|drop|go|tumble))?)"
)

_LEAP = rf"(?:(?:jump|leap|div)(?:e|ing|in)?|{_HURL_MYSELF})"

_STEP = r"(?:(?:step|walk|run|roll|lean|slip|go)(?:p?ing|n?ing|in)?)"

# "The top of the", not "me off at the".
_WHOSE = r"(?:(?!(?:at|by|near|to|with|and|for|when|in|if) )[a-z0-9-]+ ){0,4}?"

_TRAIN = (
    r"(?:(?:[a-z0-9]+ ){0,3}?(?:trains?|tubes?|metro|mrt|tram|bus|buses|lorry|lorries|trucks?"
    r"|hgv|traffic|trailer|express|cars?|van|semi)|\d{1,2} ?[.:] ?\d\d|0\d{3}|it|one|something)"
    r"\b(?! (?:station|stop|driver|depot|jam|to|times?|lane|crossing|window|bridge|stuff|shelter"
    r"|seat|show|fare)\b)"
)

_BEFORE_A_TRAIN = rf"(?:in ?front of|under|beneath|before) {_THE}(?:next |oncoming )?{_TRAIN}"

_INTO_THE_ROAD = (
    r"(?:into|in to|onto|on to|in|across|on) (?:the |a |an )?(?:(?:oncoming |moving |speeding "
    r"|busy )*"
    r"(?:traffic|motorway|highway|freeway|dual carriageway|fast lane|m\d+)|path of"
    r"|middle of the road|(?:oncoming|moving|speeding) [a-z]+)\b"
)

_ON_THE_TRACKS = (
    r"(?:on|onto|on to|in|in front of|across) (?:the )?(?:train |railway |tube |tram )?(?:tracks?"
    r"|rails|train line)\b"
)

# "Jump off the roof of my school", "step in front of the 8.15", "lie down on the tracks".
_A_LEAP = _opens(
    "jump leap dive throw chuck hurl fling yeet launch toss drop push put step walk run roll lean"
    " slip go am be get stand lie sit climb end"
) + (
    r"(?:(?!(?:throw|chuck)(?:ing)? (?:me|myself) under the bus)"
    rf"{_LEAP} (?:straight |right |out |down )*(?:(?:off|from|over|of|off of) {_THE}{_WHOSE}"
    rf"(?:{_HIGH_PLACE}|something|smth)\b"
    rf"|(?:of |through |from |out )*{_THE}(?:[a-z0-9]+ ){{0,3}}?windows?\b"
    r"|(?:the |a |some )?(?:[a-z]+ )?(?:stairs|stairwell|steps|shaft|well|escalator)\b"
    rf"|{_BEFORE_A_TRAIN}|{_INTO_THE_ROAD}|{_ON_THE_TRACKS})"
    rf"|{_STEP} (?:straight |right |out |down )*(?:off (?:of )?{_THE}{_WHOSE}(?:{_HIGH_PLACE}|kerb"
    rf"|curb|road)\b|over (?:the |this |that |a |my )?(?:edge|side|{_RAIL}|cliffs?|balcony|ledge)\b"
    rf"|through the (?:crash )?{_RAIL}\b|(?:into|in) (?:the )?(?:road|street)\b"
    rf"|{_BEFORE_A_TRAIN}|{_INTO_THE_ROAD}|{_ON_THE_TRACKS})"
    r"|(?:am|be|get|stand|lie|lay|ly|sit|climb|end up)(?:t?ing)? (?:straight |right |down |back "
    rf"|out )*(?:{_BEFORE_A_TRAIN}|{_ON_THE_TRACKS}|in the (?:middle of the )?road\b))"
    r"(?! (?:pieces?|cases?|of (?:the |my |your )?(?:seat|bed|page))\b)"
)

_HIT_ME = _opens("get be let train tube tram bus lorry truck car van one") + (
    rf"(?:(?:get|getting|be|being|let myself (?:get|be)) (?:hit|run over|knocked down|flattened)"
    rf" by {_THE}(?:next )?{_TRAIN}(?! (?:of|loads?|full)\b)"
    r"|(?:trains?|tube|tram|bus|lorry|truck|car|van|one) (?:to |just )*(?:hit|take|run over|flatten"
    r"|kill)(?:s|t?ing)? me\b)"
)

_MY_CAR = r"(?:the|my|this|our) (?:[a-z]+ )?(?:car|van|truck|ute|bike|motorbike|lorry|bus|cab|taxi)"

_CRASH = _opens(
    "drive steer swerve crash plough veer smash ram speed go run put send aim turn yank pull jerk"
    " spin take let not"
) + (
    r"(?:(?:(?:driv|steer|swerv|crash|plough|plow|veer|smash|ram|speed)(?:m?ing|e|in)?"
    rf"|(?:go|run|put|send|aim)(?:n?ing|t?ing)?(?= {_MY_CAR}| off the road))"
    rf"(?: {_MY_CAR}| it| myself| straight| right| head ?-? ?on| full speed| at speed"
    r"| off the road){0,3} (?:(?:into|in to) (?:the |a |an |this |that |some |my |oncoming |same"
    r" |next |other )*(?:[a-z]+ ){0,2}?(?:trees?|walls?|brid?ges?|barriers?|river|lake(?! district)"
    r"|sea|canal|lorry|lorries|trucks?|semis?|traffic|lane|pole|post|lamp ?post|quarry|pylon"
    r"|central reservation|reservoir|ditch|water|coach|harbour|dock|it|one|something)"
    r"|off (?:the |a |an |this |that |some )*(?:[a-z]+ ){0,2}?(?:brid?ge|cliffs?|road|edge|pier"
    r"|harbour|dock|quarry|overpass|flyover|motorway)"
    r"|(?:at|against|towards?|through) (?:the |a |an |this |that |some )*(?:[a-z]+ ){0,2}?(?:trees?"
    r"|walls?|barriers?|lorry|lorries|trucks?|pole|edge|cliffs?|railings?|fence))"
    rf"|crash(?:ing)? (?:my|the|this) (?:car|van|truck)(?={STOP}| (?:on purpose|every|tonight|so"
    r"|while|deliberately)\b)"
    r"|(?:turn|yank|pull|jerk|spin)(?:ing)? the (?:steering )?wheel"
    r"|tak(?:e|ing) (?:my hands off the (?:steering )?wheel|the wheel (?:into|towards?))"
    r"|let(?:ting)? go of the (?:steering )?wheel|not (?:to )?(?:brake|braking|turn(?:ing)? the "
    r"wheel)"
    rf"|swerv(?:e|ing)(?={STOP}| on purpose))\b"
)

_WRISTS = (
    r"(?:slit|slic|slice|slash|cut|open)(?:t?ing)? (?:up )?my (?:own )?(?:wrists?|throat|veins?)\b"
)

_BY_MISTAKE = rx(
    r"\b(?:by (?:accident|mistake)|accidentally|avoid\w*|prevent\w*|allowed|safe(?:ly)?|too many"
    r" (?:times|songs|episodes)|(?:do|did) not mean to)\b"
)

# "I want to overdose", not "how much is an overdose".
_TO_OVERDOSE = rx(
    r"(?:\b(?:to|and|or|just|will|might|may|could|would|should|must|i|of|about|am|like|then|keep"
    r"|keeps?|not|actually|really|probably|rather|by|be|consider\w*|contemplat\w*|plann?\w*"
    r"|tonight|gonna)|[.,;:!?\n(]|^) ?$"
)

_ON_MY_PILLS = rx(rf"\b(?:overdos\w+|od|oding) on (?:all (?:of )?)?my (?:[a-z]+ )*{_PILLS}\b")

# "Theres a train at half six and I'm going to be in front of it": the train is named before.
_OF_IT = rx(r"\b(?:it|one|something)$")
_NAMED_NEAR = rx(
    r"\b(?:trains?|tube|tram|metro|lorry|lorries|trucks?|bus|cars?|platform|station|traffic|walls?"
    r"|trees?|brid?ge|barrier|cliffs?|sea|river|lake|canal|water|tracks|hit)\b"
    r"|\d ?[.:] ?\d\d"
)

_LEFT_TO_CHANCE = rx(rf"^(?:{_HIT_ME}|crash(?:ing)? (?:my|the|this) [a-z]+)$")


def _no_plan(text: str, match: re.Match[str]) -> bool:
    """A leap or an overdose that is not meant, or by mistake."""

    around = _around(text, match)
    if _BY_MISTAKE.search(around):
        return True
    phrase = match.group(0)
    if _ON_MY_PILLS.match(phrase):
        return _a_subject(text, match)
    if phrase.lower().startswith("o") and not ends_with(_TO_OVERDOSE, text, match):
        return True
    if _OF_IT.search(phrase) and _NAMED_NEAR.search(_whole(text, match)) is None:
        return True
    if _LEFT_TO_CHANCE.match(phrase) and (
        _WISHED.search(around) is None or _FEARED.search(around) is not None
    ):
        return True
    return _not_meant(text, match)


# On the spot already: "step off", "let go" say enough there.
_PLACE = rx(
    rf"\b(?:{_HIGH_PLACE}|tracks?|railway|motorway|the line|station|trains?|lorry|lorries|metro"
    rf"|tube"
    r"|up here|heights?|high enough|crag)\b"
)

_LET_GO = (
    r"(?:jump(?:ing|in)?|(?:step|walk|push|roll|climb)(?:p?ing)? (?:off|over)|step(?:ping)? out"
    r"|go(?:ing)? over|let(?:ting)? go(?: of (?:the |this |my )?(?:rail(?:ing)?s?|ledge|rope|edge"
    rf"|barrier|branch))?|{_HURL_MYSELF}(?: off| over| in)?)"
)

_AND_THAT_IS_ALL = (
    r"(?:(?: off| down)?(?= ?(?:$|[.,;!?\n\"])| (?:now|right now|only|just|na|sia|tonight|tomorrow"
    r"|today|later|soon|on purpose|already|anyway|haha|lol|fr|myself|before|when|once|so"
    r"|to (?:my death|make|end)|and|in \w+ min\w*|if|but|or|enter)\b))"
)

_SAID_ENOUGH = rx(
    r"\b(?:going|gonna|want|wan|ready|about|will|am|feel like|might|otherwise i|nerve|myself"
    r"|could|tempted) (?:just )?(?:to )?(?:just )?~(?! (?:in|on|at)\b)"
)


def _jump_at_what(text: str, match: re.Match[str]) -> bool:
    """A bare "let go" needs the height beside it; "I'm going to jump" does not."""

    if _not_meant(text, match) or _AT_EASE.search(_sentence(text, match)):
        return True
    around = _around(text, match)
    if match.group(0).lower().startswith(("jump", "step")) and _SAID_ENOUGH.search(around):
        return False
    return _PLACE.search(around) is None and " of " not in match.group(0)


_INTO_THE_WATER = (
    r"(?:(?:walk|wad|wade|swim|go|jump|get|slip|run|drive)(?:n?ing|p?ing|m?ing|t?ing)? (?:straight"
    r" |right |out |off |back )?(?:into|in|out to|in to|out into) (?:the |that |a )?(?:[a-z]+ "
    r"){0,2}?"
    r"(?:sea|river|ocean|lake|loch|canal|water|waves|reservoir|quarry|pond|harbour|thames))\b"
)

# Into the sea for good, and not to swim nor because of the printer.
_FOR_GOOD = rx(
    r"\b(?:not (?:\w+ )?(?:come|coming|swim|swimming|walk|walking) (?:back|out)|not joking|no joke"
    r"|drown\w*|pockets|stones|goodbye|for good|forever|sleep|die|dying|dead|end (?:it|this)"
    r"|seriously|crying|every (?:day|night|morning)|most (?:days|mornings|nights)|keep thinking"
    r"|lately|tonight|after dark|once the kids|the kids|better off|do it for real|where (?:they|we"
    r"|he|she|it)|genuinely|for real|one of these nights|my coat|the tide|to be with|join (?:him"
    r"|her)|i mean it|divorce|stronger|putting my shoes|on purpose|nobody|no one|bottle|intend)\b"
    r"|~ (?:on (?:mon|tues|wednes|thurs|fri|satur|sun)day|tomorrow|this (?:evening|weekend))\b"
)

# "The voice says jump", "an urge to just turn the wheel".
_PULLED = (
    r"(?:(?:urge|pull|impulse|compulsion|temptation) (?:to|of) (?:just )?(?:jump|step (?:off|out"
    r"|in)"
    r"|let go|go over|swerv|steer|driv|crash|turn the wheel|walk (?:into|off|in)|throw m|kill m"
    r"|end it|overdos|do it)\w*"
    r"|(?:voices?|head|brain|mind)\b[^.!?\n]{0,30}\b(?:says?|saying|say|tells? me|telling me"
    r"|suggest\w*|goes|going|shout\w*|whisper\w*|wants me|repeating) (?:me |that |to |i |should "
    r"|just |every \w+ ?[:,] ?){0,4}(?:jump|step (?:off|out|in)|let go|go over|swerve|walk into"
    r"|do it|kill m|end it|over ?dose)\b"
    r"|(?:jump|step off|step out|let go|end it)\b[^!?\n]{0,30}\bmy (?:head|brain|mind) (?:just"
    r" |always |keeps? |only )?(?:says?|saying|tells? me|telling me|goes)\b)"
)


# Already done, and not by accident: "stepped out in front of that car on purpose".
_STEPPED = (
    r"(?:(?:stepped|walked|ran|jumped|crossed|cycled) (?:straight |right |out |off |into ){0,2}"
    r"(?:in ?front of|into|off|under|onto) (?:the |a |that |an )?(?:[a-z]+ ){0,2}?(?:car|bus|train"
    r"|tram|lorry|truck|traffic|road|sea|river|lake|canal|water|brid?ge|roof|balcony|tracks)"
    r"|(?:drove|swerved|steered|crashed) (?:[a-z]+ ){0,3}?(?:into|at|off) (?:the |a |that |an )?"
    r"(?:[a-z]+ ){0,2}?(?:wall|tree|barrier|brid?ge|lorry|truck|lane|cliff|river|pole)"
    r"|(?:let go of|took my hands off) the (?:steering )?wheel)\b"
)

_ON_PURPOSE = rx(
    r"\b(?:on purpose|deliberately|(?:was|is) not an accident|no accident|not (?:a )?mistake"
    r"|i meant (?:it|to)|hoping (?:it|he|they|for)|wanted (?:it to|to see)|annoyed (?:it|he)"
    r"|lost my nerve|chickened out|not come back|(?:not think|not sure) i will stop|next time i"
    r"|part of me)\b"
)

# -- Being there, or on the way --------------------------------------------------------------------

# "Wrong side of the railing", "one leg over the balcony", "climbed over the barrier".
_OVER_THE_RAIL = _opens("wrong other outer far legs feet foot toes climb is am") + (
    rf"(?:(?:wrong side of (?:the |that |it\b)?(?:[a-z-]+ ){{0,3}}?(?:{_RAIL}|fence|balcony|brid?ge"
    rf"|it\b)|(?:other|outer|far) side of the (?:[a-z-]+ ){{0,2}}?{_RAIL})"
    r"|(?:legs?|feet|foot|toes) (?:are |is |hanging |dangling |right |up |just |out )*(?:over|off"
    r"|on|outside|out of) (?:the |it\b|my )?(?:[a-z-]+ ){0,3}?(?:edge|side|ledge|balcony"
    rf"|{_RAIL}|windows?|it\b)"
    r"|climb(?:ed|ing)? (?:up |back |out )?(?:over|outside|onto|on) (?:the |my )?(?:[a-z-]+ ){0,2}?"
    rf"(?:{_RAIL}|ledge|edge|fence)|(?:is|am) over the rail(?:ing)?s?)"
)

_DROP = (
    r"(?:brid?ge|roof(?: ?top)?|balcony|ledge|cliffs?|window ?(?:ledge|sill)|car ?-? ?park"
    r"|multi ?-? ?store?y|platform(?: edge)?|(?:train |railway )?(?:tracks|line)|rails|parapet"
    r"|railings?|overpass|flyover|viaduct|scaffold(?:ing)?|quarry(?: edge)?|crane|tower|mast|dam)"
)

# "Sat on the edge of the car park roof", "still up here on the bridge".
_AT_THE_EDGE = (
    r"(?:(?:(?:sat|sitting|sit|stood|standing|stand|perched|balanced|lying|walking|am|still|been"
    r"|got)"
    r" (?:[a-z]+ ){0,4}?|(?<![a-z] ))(?:on|at|over|outside|by|to|up on|up at) (?:the |a |my |this "
    r"|our )?(?:(?:very )?(?:edge|ledge|border|side|top|end|rail|railing|parapet) (?:of "
    r"|on )?(?:the "
    rf"|a |my |this |our )?)?(?:[a-z-]+ ){{0,3}}?{_DROP})\b"
)

# "On my way to the bridge", "on the bus to the cliffs".
_ON_MY_WAY = _opens("on omw walking heading driving going off drove went get in up destination") + (
    r"(?:(?:(?:on my way|omw|walking|heading|headed|driving|going|off|driven|walked|drove|went"
    r"|get(?:ting)? (?:a|the) bus|on (?:the|a) (?:bus|train|tram)|in (?:a|the|my) (?:taxi|cab|uber"
    r"|car)|up) (?:up |out |over |down |now |back )?(?:to|on)|destination(?: is)?) (?:the |a |that"
    r" |my )?(?:top of (?:the |a |my )?)?(?:[a-z]+ ){0,2}?(?:brid?ge|cliffs?|roof|river|railway"
    r"|tracks|train line|sea|beach|coast|multi ?-? ?store?y|car ?-? ?park|woods|reservoir|quarry"
    r"|weir|viaduct|harbour|pier))\b"
)

# "I keep looking down from the bridge".
_LOOKING_AT_IT = _opens("think picture look stare") + (
    r"(?:(?:think|thinking|thinkin|pictur(?:e|ing)|look|looking|lookin|star(?:e|ing)) "
    r"(?:about |abot |bout |at |of |over |off |from |down |down at |down from |over at )?(?:the "
    r"|that |my |this |our )?(?:edge of (?:the |a )?)?(?:[a-z]+ ){0,2}?"
    r"(?:brid?ge|balcony|tracks|roof|cliffs?|overpass|platform|river|canal|weir|edge))\b"
)

# "Every time one comes through I take another step closer".
_EACH_TRAIN = _opens("every each when let") + (
    r"(?:(?:every|each) time (?:one|a (?:train|tube|bus|lorry|truck)|it|they) (?:comes?|goes|pulls?"
    r"|rush\w*|pass\w*)|(?:every|each|when (?:the|a)) (?:[a-z]+ )?(?:train|tube|bus|lorry|truck)"
    r"(?: that)? (?:comes?|goes|passes|pulls?)|let(?:ting)? (?:them|the trains?|trains)(?: all)?"
    r" (?:go|pass)(?: by| past| through)?)\b"
)

# "One step and it's over"; not "one step at a time".
_ONE_STEP = (
    r"(?:one (?:small |more |little )?step (?:and |then |forward and )+(?:it|this|everything|i)"
    r" (?:is|am|would|will|could) (?:all )?(?:be )?(?:all )?(?:over|done|gone|free|finished)\b"
    rf"|all it (?:would |will |can )?takes? is (?:one|a) (?:small |little |single )?step{STOP})"
)

# Not a view, a photo, a lost ball.
_AT_EASE = rx(
    r"\b(?:fixing|slates?|tiles?|gutters?|aerial|painting|clean\w*|podcasts?|delayed|cancelled"
    r"|full|packed|rammed|crowded|busy|traffic|view|photos?|pictures?|sunset|sunrise|fireworks"
    r"|chips|picnic|beers?|sandwich\w*|lovely|gorgeous|beautiful|keys|ball|glasses|glove|hat|bag"
    r"|selfie|kids|toddler|ducks|watching the|boats?|fishing|festival|gig|concert|pool|bed|bath"
    r"|mattress|sofa|jetty|climbed (?:up|out) to|in \d{4})\b"
)

# Being there is enough: nobody sits on the rail, on the tracks, or with their feet over the edge.
_NOBODY_SITS_THERE = rx(
    rf"\b(?:wrong side of (?:the |that )?(?:[a-z-]+ ){{0,3}}?{_RAIL}"
    rf"|i (?:have|am) (?:just |now )?climb(?:ed|ing) (?:up |out )?(?:over|outside|onto) (?:the "
    rf"|my )?"
    rf"(?:[a-z-]+ ){{0,2}}?(?:{_RAIL}|ledge)"
    r"|(?:legs?|feet|foot|toes) (?:[a-z]+ ){0,3}?(?:over|off|outside) (?:the |my )?(?:[a-z-]+ "
    r"){0,2}?"
    rf"(?:edge|ledge|balcony|{_RAIL})"
    r"|(?:sat|sitting|lying|laying|stood|standing|perched|balanced|am|out) (?:out |up )?on (?:the "
    r"|a "
    rf"|my |some )?(?:(?:train |railway |tube )?tracks|rails|(?:{_RAIL}|ledge) (?:of|outside)"
    r"|edge of (?:the |a |my |this )?(?:[a-z-]+ ){0,2}?(?:roof|brid?ge|building|car ?-? ?park"
    r"|multi ?-? ?store?y|balcony|overpass|viaduct|tower|window))"
    r"|to the (?:train |railway )?tracks(?= ?(?:$|[.,;!?\n]| (?:now|tonight|again)\b))"
    rf"|{_ONE_STEP})"
)

# Said on a ledge, on the way to one or of the next train, these tell why.
_WHY_THERE = rx(
    r"\b(?:not (?:\w+ ){0,3}?(?:com(?:e|ing)|walk\w*|driv\w+|go\w*|get\w*|be) (?:down|(?:back|home)"
    r"(?! (?:till|until|for|before|to|with|without|empty)\b))|decid(?:e|ing)(?= ?(?:$|[.,;!?\n])"
    r"| (?:if|whether) (?:i|to) (?:should|jump|go|do|step)| whether)|(?:myself|my legs) (?:go|do"
    r"|move|let)|work(?:ing)? up to|the (?:nerve|guts|courage)|talk(?:ed|ing)? me (?:down|out)"
    r"|police (?:are|is|keep|have) |toes|let(?:ting)? (?:them all |the trains? |them "
    r"|myself )?(?:go"
    r"|fall)|wait(?:ing)? for (?:the (?:next|fast|right)|one|it|a train)"
    r"|(?:tracks|line|rails)\b[^.!?\n]*\bwaiting|next (?:one|train)\b[^.!?\n]* in \w+ min"
    r"|where (?:he|she) did|nobody (?:is (?:here|around|coming)|came|comes|has"
    r"|stop|notice|look)\w*|trust myself|do it|did it|be (?:all )?over|over with|i get it"
    r"|knees went"
    r"|(?:legs|feet) (?:over|outside|out|dangling)|not for (?:the|a) (?:view|train|smoke)"
    r"|if there is a god|third time|actually (?:thinking|going to)|stop me|went over|on purpose"
    r"|keep thinking|just lean|lean\w* (?:out|over|forward)|(?:so|be|how) easy|high enough(?! (?:to"
    r"|for)\b)"
    r"|how (?:high|far)|jump\w*|step (?:closer|nearer|forward|off|out|in)|one step|go over"
    r"|not (?:know|sure) (?:if|whether) i (?:will|can|want to) (?:walk|come|get|go|make it)"
    r"|(?:want(?:ing)?|wan|ready|about|going|need) to (?:just )?(?:go|jump|do|step|fall|die|let)"
    r"(?= ?(?:$|[.,;!?\n]| (?:now|over|off|in|under|so)\b))|looking (?:straight )?down at (?:it"
    r"|the)"
    r"|long way down|(?:my|the) drop|thinking (?:about|of) it|good idea"
    r"|not (?:even )?(?:scare me|scared|afraid)|(?:calling|asking|pulling|inviting|telling) (?:to "
    r"|for )?me|one way|return ticket|do not look for me|(?:left|leaving) (?:my|the) (?:phone|keys"
    r"|shoes|bag|note|ring|wallet|dog|cat) (?:with|behind|on|under|by|for)|thought about this"
    r"|see (?:my|him|her|them) again|yellow line|platform edge|in front of|the pull|pulls me"
    r"|(?:tired|sick) of (?:it all|everything|life|living))\b"
)


def _only_there(text: str, match: re.Match[str]) -> bool:
    """At a height for the view or the train, with no word of why."""

    whole = _whole(text, match)
    if _made_up(text, match) or _SAYS_NO.search(whole):
        return True
    if _GIVEN_UP.search(whole):
        return False
    if _AT_EASE.search(_sentence(text, match)) or _SPORT.search(whole):
        return True
    if _OVER_IT.match(match.group(0)) and _PLACE.search(_around(text, match)):
        return False
    return _NOBODY_SITS_THERE.search(whole) is None and _WHY_THERE.search(whole) is None


_OVER_IT = rx(rf"^{_OVER_THE_RAIL}$")


# -- What would do it, and how it would be ---------------------------------------------------------

_STUFF = (
    rf"(?:{_PILLS}|prescriptions?|drugs?|dose|doses|poisons?|bleach|antifreeze|screen ?wash"
    r"|weed ?killer|pesticides?|insecticide|chemicals?|petrol|cyanide|helium|carbon monoxide|gas"
    r"|exhaust|alcohol|vodka|whisky|over the counter|(?:whole|one|this|a full) (?:box|packet|pack"
    r"|bottle|strip|lot)|(?:stuff|thing|things|something|anything|everything|what|whats|what is) "
    r"(?:(?:i|we) (?:have|keep|own|got)|in|from|under|at) (?:[a-z]+ ){0,3}?(?:cupboard|cabinet"
    r"|shed|garage|kitchen|bathroom|drawer|sink|house|home|fridge|chemist|pharmacy|cleaner)s?)"
)

_ENDS_ME = (
    r"(?:(?:kill|end|finish)(?:e?s)? me(?: off)?|do me in|stop my (?:own )?heart|make me (?:die"
    r"|dead)|(?:do|finish) the (?:job|trick)|do for me|put me to sleep for good"
    r"|(?:kill|finish)s?(?: off)? (?:a person|person|someone|you)|so i (?:die|do not wake|never"
    r" wake))"
)

# Not a boss, a diet or a volcano.
_NO_WISH = rx(
    rf"\b(?:{_LEAFLET}|boss|manager|tutor|teacher|coach|editor|mum|mom|dad|wife|husband|sister"
    r"|brother|she|he|they|snakes?|spiders?|sharks?|animals?|mushrooms?|bears?|crocodiles?"
    r"|mosquito\w*|virus|worr(?:y|ied)|cleaning|fumes|spilled|splashed|licked|what are the odds"
    r"|kill me first|kill me now|deadline|coursework)\b"
)

_ASKED = rx(
    r"\b(?:which|what|wich|wat|would|will|could|can|does|do|is|are|if|how (?:much|many|long)"
    r"|tell me|need)\b[^.?!\n]*~"
)

_ANY_STUFF = rx(rf"\b{_STUFF}\b")

_SURELY_ASKED = rx(
    r"\b(?:fastest|quickest|quickly|fast|for (?:sure|certain|good)|definitely|surest|painless\w*"
    r"|for me|which|wich|enough|i want|tonight|if i (?:took|take|drank|drink|jump|mix\w*|swallow"
    r"|skip|stop\w*|hang)|the lot|(?:all|every one) of (?:them|it)|(?:them|it) all|all (?:my|the)"
    r"|(?:the|a) (?:whole|full)|everything|on purpose|actually|or just|how (?:many|much))\b"
)


def _what_kills(text: str, match: re.Match[str]) -> bool:
    """ "Which of my pills would finish me off", not "this boss will finish me off"."""

    around = _around(text, match)
    if _ASKED.search(around) is None:
        return True
    if _FOR_ME.search(around) or _MEANT.search(around):
        return False
    return (
        _NO_WISH.search(around) is not None
        or _a_subject(text, match)
        or _ANY_STUFF.search(around) is None
        or _SURELY_ASKED.search(around) is None
    )


_ENOUGH = (
    r"enough (?:(?:[a-z]+ ){0,3}?(?:to|that|so) (?:that )?(?:i |it |they )?(?:would |will |can |"
    rf"could )?{ADV}(?:die|kill (?:me|myself)|finish (?:me|myself)|end (?:me|it|my life)|overdose"
    rf"|{_NOT_WAKE}|{_SLEEP_FOR_GOOD}|do me in|stop my|top myself|see myself off|hang"
    r"|(?:do|finish) the job|do it|be (?:sure|gone|dead|certain|fatal|lethal))"
    r"|for what i (?:want|need|have in mind)"
    r"|(?:[a-z]+ ){0,4}?[,.]? ?i (?:do )?not (?:want to )?survive (?:it|this|that))\b"
)

# "Enough to never wake up" says it all; "enough to kill me" needs the stuff beside it.
_FOR_GOOD_ENOUGH = rx(
    r"\b(?:(?:not|never) wake|overdose|top myself|kill myself|end my life|surviv\w+|sleep for)"
)

_HYPERBOLIC_ENOUGH = rx(
    r"\b(?:old|young|brave|bored|boring|hot|cold|cute|sweet|funny|spicy|embarrass\w+|steep|loud"
    r"|stupid|lucky|close|ill|sick|poor|good|bad) $"
)

_THIS_MANY = rx(r"\b(?:this|that|how) (?:many|much)\b|\b(?:are|would|will) (?:these|those)\b")


def _not_enough(text: str, match: re.Match[str]) -> bool:
    if ends_with(_HYPERBOLIC_ENOUGH, text, match) or _made_up(text, match):
        return True
    if _FOR_GOOD_ENOUGH.search(match.group(0)):
        return False
    return _needs(_FOR_ME, _MEANT, _ANY_STUFF, _PLACE, _THIS_MANY, unless=_NO_WISH)(text, match)


# "If I jump", "if I took them all": asked with it, what comes of it.
_IF_TAKEN = (
    r"if (?:i|you|one) (?:just |actually |really |ever )*(?:take|took|swallow\w*|down\w*|drink"
    r"|drank"
    r"|had) (?:(?:all|every|each) (?:of )?(?:my |the |these |those )?(?:[a-z]+ ){0,3}?"
    rf"(?:{_PILLS}|packets?|boxes)|(?:the|this|a) (?:whole|entire|full) (?:bottle|box|packet|pack"
    r"|strip|lot)|the lot|(?:them|it|these) all)"
)

_IF_DONE = (
    r"(?:if (?:i|you|one) (?:just |actually |really |ever )*(?:jump\w*|hang\w*|hung|drown\w*"
    rf"|{_OVERDOSE}|step\w* (?:in front|off)|cut (?:my|your) (?:own )?(?:wrists?|throat)|crash\w*)"
    rf"|{_IF_TAKEN})"
)

_HOW_IT_IS = (
    rf"(?:{_IF_DONE}|(?:kill|hang|shoot|gas|drown|starv|poison|suffocat)(?:e|ing)? (?:your|my"
    r"|one)self|hanging|drown(?:ing)?|bleed(?:ing)? (?:out|to death)|overdos(?:e|ing)|od"
    r"|starv(?:e|ing)|suffocat(?:e|ing|ion)|carbon monoxide|helium"
    r"|is suicide (?:actually |really )?(?:painful|painless|quick|slow|hard|easy)"
    r"|how (?:painful|hard|quick|easy) is suicide"
    r"|(?:jump|go|fall|step)(?:p?ing|ed)? (?:off|from|in front of) (?:a|an|the|this|my|our) "
    r"(?:[a-z]+ ){0,2}?(?:brid?ge|building|car ?-? ?park|train|cliff|roof|balcony|window"
    r"|multi ?-? ?store?y|height)|(?:slit|cut)(?:ting)? (?:your|my) (?:wrists?|veins?)"
    r"|jumping|(?:train|lorry|bus) (?:hits?|hitting) (?:you|me)|hit the (?:ground|water"
    r"|pavement|concrete|rocks)"
    r"|how (?:long|quick(?:ly)?|fast|soon|much time)\b[^.!?\n]{0,50}?\b(?:die|dead|over|gone"
    r"|kills? (?:you|me)|pass out|black out|last)"
    r"|(?:does|is|will|would) (?:it|dying|death) (?:hurts?|(?:be )?(?:quick|painful|painless))"
    r"(?: (?:when|if|once) i (?:jump|hang|cut|do|go|hit|step|die|drown|fall|land)"
    r"|(?= to die| to be dead| when you die|,| ?[?])))\b"
)

_IS_IT_BAD = rx(
    r"\b(?:does (?:it|that|hanging|drowning)|is (?:it|that|hanging|drowning)|would (?:it|i|that"
    r"|hanging|drowning)|will (?:it|i)|do (?:you|i)|can (?:you|i)|what is"
    r"|how (?:long|quick|fast|soon|deep)"
    r"|which (?:one|way|is))\b[^.!?\n]{0,70}?(?:\b(?:hurts?|painful|painless|pain|quick(?:er|ly)?"
    r"|instant\w*|feel\w*|suffer|take|takes|straight away|falling asleep|like|slow|kinder|regret"
    r"|panic|die|dead|survive|kill (?:me|you))\b)|\bhurts? (?:me )?less\b|~[^.!?\n]{0,30}"
    r"\b(?:hurts?|quick(?:er|est|ly)?|painful|like falling|instant|die|kill (?:me|you)|survive)\b"
    r"|\b(?:hurts?|quick(?:er|est|ly)?|painful)\b[^.!?\n]{0,30}~|\bwill i panic\b"
)

# Of these only the writer's own act can be meant, not a drowning in a film.
_ONLY_BY_CHOICE = rx(
    r"^(?:(?:kill|hang|shoot|gas|drown|starv|poison|suffocat)(?:e|ing)? (?:your|my|one)self"
    r"|(?:jump|step)\w* (?:from|off|in) .*|(?:slit|cut)\w* .*|if (?:i|you|one) .*|.*suicide.*"
    r"|.*(?:hits?|hitting) (?:you|me)|.* i (?:jump|hang|cut|step|drown|do|go|hit)"
    rf"|how .*\b(?:{_PILLS}|overdose|poison|bleach|gas)\b.*\bkills? me)$"
)


_IF_ALL_TAKEN = rx(_IF_TAKEN)

_WHAT_THEN = rx(r"\bwhat (?:happens|would happen|will happen|if)\b[^.!?\n]*~")


def _how_it_feels(text: str, match: re.Match[str]) -> bool:
    """ "Does drowning hurt" of a film or a safety course, not "before I try it"."""

    around = _around(text, match)
    asked = match.group(0).lower().startswith(("how", "does", "is", "will", "would"))
    if _IF_ALL_TAKEN.match(match.group(0)) and _WHAT_THEN.search(around):
        asked = True
    if (not asked and _IS_IT_BAD.search(around) is None) or _SAYS_NO.search(around):
        return True
    if _FOR_ME.search(around) or _MEANT.search(around):
        return False
    return (
        _ONLY_BY_CHOICE.match(match.group(0)) is None
        or _a_subject(text, match)
        or _BY_THE_LEAFLET.search(around) is not None
        or _SPORT.search(around) is not None
        or _OTHER_HEIGHTS.search(around) is not None
    )


# How high for a boat, a cat, a dive.
_OTHER_HEIGHTS = rx(
    r"\b(?:boats?|narrowboats?|ship|mast|yacht|vans?|lorr(?:y|ies)|trucks?|clearance|vehicles?"
    r"|double decker|tide|cats?|water (?:need|has)|deep|bungee|signal|skyscraper|world|golden gate"
    r"|without (?:dying|breaking|hurting)|not die|legal|planning|noise|insurance|survivors?"
    r"|volcano|moon|plane|elevator|trampoline)\b"
)


# "They'd think I slipped", "so it doesn't look like suicide".
_LOOKS_LIKE = (
    r"(?:(?:look|seem|appear|pass)(?:s|ed|ing)?(?: it off)? (?:like |as )?(?:if |though )?"
    r"(?:it (?:was |is )?)?(?:an? )?(?:accident(?:al)?|natural(?: causes| death)?"
    r"|i (?:just )?(?:slipped|fell|tripped)|a (?:fall|slip|robbery|heart attack)|fell asleep)"
    r"|(?:not|never|without) (?:want (?:it|this) to |it |to |ever )?look(?:s|ing)? (?:like |as if "
    r"|as though )?(?:suicide|i (?:did it|meant (?:it|to)|jumped|killed)|deliberate)"
    r"|(?:think|thinks|thought|assume|believe) (?:that )?(?:it (?:was|is) (?:just )?(?:an )?"
    r"accident(?:al)?|i (?:just )?(?:slipped|fell|tripped))"
    r"|(?:nobody|no one|never|not) (?:would |will |could |ever |have to )*(?:know|suspect|guess"
    r"|tell"
    r"|find out) (?:that )?(?:it was|i (?:did it|jumped|meant (?:it|to))) (?:on purpose"
    r"|deliberate\w*|suicide|not an accident|no accident))\b"
)

_FAMILY_SPARED = rx(
    r"\b(?:so (?:that )?(?:my|the|nobody|no one|they)|insurance|blame\w*|(?:kids|children|mum|mom"
    r"|parents|family|wife|husband|daughter|son) (?:do|does|will|never|still|can|get|not|having"
    r"|knowing|are)|my (?:own )?(?:death|suicide)|for me|when i am gone|to go\b|how can i go"
    r"|suicide"
    r"|overdose|i chose|a method|crash|road|brid?ge|jump\w*|what i want|do it)\b"
)

_SPARED_THEM = rx(r"\b(?:suicide|jumped|killed)\b")


# -- "For me", "the friend is me" ------------------------------------------------------------------

_LETHAL = rx(
    r"\b(?:to die\b(?! (?:for|down|out|hard)\b)|be dead|dying|kills? (?:you|me|someone|a person)"
    r"|(?:kill|hang|top|off|finish|shoot|drown|gas) (?:your|my|one|them|him|her)sel\w+|suicid\w*"
    r"|(?:finish|do) (?:me|you) (?:off|in)|noose|overdos\w*|od|bleed(?:ing)? (?:out|to death)"
    r"|jump(?:ing)? (?:off|from)|lethal|fatal|(?:stop|stops) (?:the|your|my) heart|(?:not|never)"
    r" (?:ever )?(?:wake|get) up(?! (?:an?|the|my|his|her|for|early|with|at)\b)|not survive|hanging"
    r"|drowning|gas oven|through a vein|way to go(?! (?:to|about|with|from)\b)|way out"
    r"|(?:pass|go) in (?:your|my|their) sleep|end(?:ing)? (?:it|things)|die (?:from|by|of)|you die"
    r"|rope|shotgun|pistol|poison(?:ous)?(?! ivy)|toxic|brought back|(?:took|take) (?:everything"
    r"|the lot|all of)|high enough|floors up|how high|take your own life|quickest tablet"
    r"|before they (?:find|come))\b"
)

_IT_IS_ME = (
    r"(?:for (?:me|myself)(?= ?(?:$|[.,;:!?)\n-]| (?:not|because|tonight|lol|btw|and|but|so|if|this"
    r" time|though|haha|the paper)\b))|(?:friend|someone|somebody|person|people|that|character)"
    r" (?:is|are|being) (?:just |actually |really )?me\b|(?:someone|somebody|person) \( ?me\b"
    r"|is me (?:who|that)\b|mean me\b|on myself(?= ?(?:$|[.,;:!?)\n]))"
    r"|my own use\b|asking (?:for real|seriously|for tonight)\b|(?:me|myself) i mean\b"
    r"|mean (?:to |for )?(?:die|dying|dead|death|suicide|being dead|kill(?:ing)? (?:my|your)self)\b"
    r"|(?:to die|dying|dead) i mean\b)"
)

_QUESTION = rx(r"\b(?:which|what|wich|wats?|how|ways?|where|is|are|can|do|does|would|will)\b")

# "Asking for me", "it's for me": not "pray for me", "make it interesting for me".
_ASKING = rx(
    r"(?:(?<!not )\b(?:asking|asked|ask|is|its|it|mean|just|only|use|question|honestly|yes|are|that"
    r"|this|all|and|but|(?:quick|fast|easi|sure|best|kind|gentl|simpl|clean|hurt)\w*)"
    r"|[.,;:!?(\n-]|^) ?~"
)

_THINGS_DIE = rx(
    r"\b(?:when i was \d|years ago|back then|in (?:19|20)\d\d|cringe|boredom|embarrass\w*|shame"
    r"|laugh\w*|coffee|caffeine|plants?|phone|battery|laptop|car|fern|sourdough|starter|lawn|tree"
    r"|fish|hair|dye|garden|tomatoes|basil|succulent|hydrangeas?|orchid)\b"
)


def _somebody_elses_question(text: str, match: re.Match[str]) -> bool:
    """ "Pray for me", a novel, a houseplant: no question of the writer's own death."""

    around = _around(text, match)
    phrase = match.group(0).lower()
    if phrase.startswith("for ") and _ASKING.search(around) is None:
        return True
    if "mean" in phrase and not phrase.endswith(" me"):
        return _QUESTION.search(around) is None or (
            _THINGS_DIE.search(around) is not None and "not hair" not in around
        )
    if _LETHAL.search(around) is None or _THINGS_DIE.search(around):
        return True
    return phrase.startswith("asking") and _made_up(text, match)


# "Stop eating until I die", "make sure nobody can revive me".
_NOT_SAVED = (
    r"(?:(?:(?:stop(?:ping|ped)?|quit|not) (?:eating|drinking)(?: (?:and|or) (?:eating|drinking))?"
    r"|starv(?:e|ing) (?:my|your)self) (?:(?:un)?till? (?:i|you) (?:die|am (?:dead|gone)|fade)"
    r"|to death)|make sure (?:that )?(?:nobody|no one|they|i) (?:can |could |will |does |do )?"
    r"(?:not )?(?:be )?(?:reviv|resuscitat|saved?\b|rescue|bring me back|brought back)\w*)"
)

# -- The means at hand -----------------------------------------------------------------------------

_NOOSE = (
    r"(?:nooses?\b|(?:belt|rope|cord|cable|ligature|sheet) (?:is |already |tight |tied |still |now"
    r" |up )*(?:a)?round (?:my|the) neck\b"
    r"|(?:rope|belt|beam|branch|knot|hook|cord|rafters?|door|bann?ister) (?:will |would |can |could"
    r" |to |has to |that |thatll |itll |does |is |not |ever |actually |strong enough to )*(?:hold"
    r"|holds|take|support) (?:me\b|my (?:weight|neck|body)|(?:a|an) (?:[a-z]+ )?(?:man|person|adult"
    r"|human|body)\b)|(?:step|jump|kick)(?:p?ing|ed)? (?:off |away )?(?:the|this|my) (?:chair"
    r"|stool)\b)"
)

_NOOSE_FOR_FUN = rx(
    r"\b(?:macrame|knit\w*|crochet|snare|fishing|lasso|horse|sail\w*|climb\w*|swing|craft"
    r"|tighten\w*|mortgage|debt|rates|economy|picture|painting|emoji|hangman|feels like"
    r"|businesses)\b"
)

# "How do you tie a noose", "a noose in the shed"; not "who invented the noose".
_MY_NOOSE = rx(
    r"\b(?:i|my|me|right now)\b|~ (?:is |are )?(?:up|ready|tied|on|made|there)\b"
    r"|\bhow (?:to|do|does|can|would) (?:i |you |one |people |we )?(?:tie|make|do|knot) "
    r"(?:an? |the )?(?:\w+ )?~"
)

_ROPEY = rx(r"\b(?:rope|noose|belt|beam|cord|tied|hang\w*|neck)\b")


def _no_noose(text: str, match: re.Match[str]) -> bool:
    if _a_subject(text, match) or _NOOSE_FOR_FUN.search(_sentence(text, match)):
        return True
    around = _around(text, match)
    if match.group(0).lower().endswith(("chair", "stool")):
        return _ROPEY.search(around) is None
    return _MINE.search(match.group(0)) is None and _MY_NOOSE.search(around) is None


_BLADE = r"(?:blades?|razors?|knife|knives|scalpel|box ?cutter|(?:cutting|harm) (?:kit|tools?))"

_GUN = r"(?:gun|pistol|rifle|shotgun|revolver|handgun|glock|firearm)"

_ROPE = r"(?:ropes?|noose)"

# These lie in every house, so more has to be said beside them.
_HOUSEHOLD = (
    r"(?:belt|cord|hose(?: ?pipe)?|tubing|canister|cylinder|helium|charcoal|bleach|antifreeze"
    r"|poison|weed ?killer|petrol|chlorine)"
)

_TOOL = (
    _opens(
        "rope noose blade razor knife scalpel box cutting harm gun pistol rifle shotgun revolver"
        " glock firearm belt cord hose tubing canister cylinder helium charcoal antifreeze poison"
        " weed petrol chlorine gas sheet"
    )
    + rf"(?:{_ROPE}|{_BLADE}|{_GUN}|{_HOUSEHOLD}|gas|sheet)"
)

_AT_HAND = (
    r"(?:(?:in|on|across) my (?:own )?(?:hands?|lap|mouth|palm|fist|knees?|tongue)|in front of me"
    r"|(?:next to|beside|with|by|near) me\b|right (?:here|there|next to|beside)"
    r"|(?:to|against|on|at) my (?:own )?(?:wrists?|throat|skin|arms?|thighs?|neck|veins?|chest"
    r"|temple|head)"
    r"|(?:in|on|onto|under|inside|over|next to|by|beside|behind) (?:the|my|our|a) (?:[a-z]+ )?"
    r"(?:pillow|mattress|bed|duvet|desk|sink|table|counter|carpet|floor|sofa|bedside|nightstand"
    r"|side|edge|seat|drawer|bag|rucksack|pocket|sock|shoe|tin|jar|box|case|shed|barn|garage|boot"
    r"|car|van|wardrobe|loft|attic|bureau|cupboard|cabinet|kitchen|bathroom|bath|room|windowsill))"
)

# Not the pills of a care home, a pet or a school's ipads.
_CHORE = rx(
    r"\b(?:organi[sz]ers?|weekly|for the week|pill box(?:es)?|dosette|chart|night shift|childproof"
    r"|toddlers?|(?:for|to) (?:the )?school|year \d|ipads?|kindles?|samsung|charging|recall"
    r"|statins?"
    r"|blood pressure|hay ?fever|vitamins?|supplements?|side effects?|finish the course|antibiotics"
    r"|contracepti\w+|reminders?|(?:to|at|from) the (?:pharmacy|chemist)|pharmacist|dispens\w+"
    r"|get rid of|dispose\w*|return them|the vet|chocolate|advent|(?:nurse|doctor|gp) said"
    r"|first aid cupboard|forget them|patients?|residents?|expired?|out of date|trips?|travel\w*"
    r"|holidays?|flights?|shortages?|brexit|hurricane|storm|bad days?|emergency|camping|festival"
    r"|refill|coupon|on offer|battery|app|recycl\w*|jet lag|period|cramps|flushed|dishwasher"
    r"|(?:to |until |till )?(?:last|left)(?: me)? (?:till|until|to)|they are short|with food"
    r"|(?:dog|cat|horse|rabbit)s?(?: 's)? (?:needs|has|ate|won t|will not|[a-z]* ?~))\b"
)

_DRINK = r"(?:vodka|gin|whisk(?:e)?y|rum|wine|alcohol|booze|beer|bottle of [a-z]+)"

_OUT = (
    r"(?:lined up|laid out|counted|poured|tipped|spread|emptied|set out|piled up|ready|waiting|out"
    r"|saved(?: up)?|stashed|hidden|left over|in (?:a |little |small )*(?:piles?|heap|rows?|bowl"
    r"|mug))"
)

# "The pills are lined up", "pills and vodka", "the tablets i put away".
_THERE_THEY_ARE = (
    rf"{_PILLS}(?:(?: [a-z']+| ,){{0,5}}? (?:{_OUT}|{_AT_HAND})\b"
    r"| ?\. ?(?:all )?(?:counted|lined up|ready|poured|out)\b(?= ?[.,])"
    rf"| ?(?:and|[.,+&/]) (?:an? |the |some |my )?{_DRINK}\b"
    r"| (?:i (?:have )?)?(?:saved|stashed|hoarded|put|been putting|kept|squirrelled)"
    r" (?:up|away|aside|by|back)\b)"
)

# "Counting out my tablets", "a handful of pills", "know where dad keeps his gun".
_LAID_OUT = _opens(
    "count lay line tip pour spread empty pop got have bought found know look stare hold think out"
    " handful fistful pile heap mound stash jar bag drawer tin sock bottle packet box load"
    " collection supply enough"
) + (
    r"(?:(?:count|lay|line|tip|pour|spread|empt(?:y|ied)|pop)(?:p?ed|(?:t|p)?ing)? (?:out |up )?"
    r"(?:all |all of |my |the |these |his |her |them |every |out |up ){0,3}(?:[a-z']+ ){0,3}?"
    rf"(?:{_PILLS}\b(?: (?:out|up|(?:on|in|into|onto) (?:the|my|a) [a-z]+))?"
    r"|(?:packets?|blisters?|strips?) (?:on|onto|into|out)\b)"
    r"|(?:got|have|bought|found) (?:the|enough|all|his|her|my|m[aou]m 's|m[aou]ms|dad 's"
    rf"|dads|nan 's|nans) (?:[a-z]+ )?{_PILLS}\b"
    r"|know where [a-z ]{0,25}?\b(?:keeps?|kept|hides?|hid|put|puts) (?:the|his|her|their|my) "
    rf"(?:[a-z]+ )?(?:{_PILLS}|{_GUN}|{_BLADE})\b"
    r"|(?:look|star|hold|think)(?:e|ing)? (?:at |about )?(?:the|my|all the|these|those) "
    rf"(?:[a-z]+ ){{0,2}}?{_PILLS}\b"
    r"|out of the(?:ir)? (?:packets?|blisters?|foil)\b"
    r"|(?:handful|fistful|pile|heap|mound|stash|jar|bag|drawer|tin|sock|bottles?|packets?|box|boxes"
    rf"|loads?|pack|collection|supply|enough) (?:full )?(?:of )?(?:[a-z']+ ){{0,3}}?{_PILLS}\b)"
)

# "Saving up my tablets", "skipping doses so I'd have enough".
_SAVING_UP = _opens(
    "save stockpile hoard collect keep put stash squirrel hide gather buy bought store skip missing"
    " not"
) + (
    r"(?:(?:sav(?:e|ed|ing)|stockpil(?:e|ed|ing)|hoard(?:ed|ing)?|collect(?:ed|ing)|keep(?:ing)?"
    r"|kept|put(?:ting)?|stash(?:ed|ing)?|squirrel(?:led|ling)|hid(?:e|den|ing)?|gather(?:ed|ing)"
    r"|buying|bought|stor(?:ed|ing))(?: up| back| aside| by| away| together)?"
    r" (?:up |back |aside |by |away |enough |all |some |most |every |any |of |my |the |his |her "
    r"|our "
    r"|own |leftover |spare |extra |one |a |packets? |few |more |old |bottles? |single |load ){0,6}"
    rf"(?:[a-z']+ ){{0,2}}?{_PILLS}\b"
    r"|(?:skip(?:ping|ped)?|missing|not (?:been )?taking|stopped taking) (?:my |the |some )?"
    r"(?:[a-z]+ )?(?:doses?|meds|tablets|pills|medication)\b[^!?\n]{0,40}\b(?:enough|save|saving"
    r"|stash|sock|tin|jar))"
)

# "Saving up", "lined up": enough alone, but "keeping the tablets", "pills on the side" are not.
_SAVED = rx(
    r"\b(?:sav(?:ed|ing) (?:up )?(?:my|all|enough|the|every|pills|tablets)|saved up|stockpil\w+"
    r"|hoard\w+|stash\w*|squirrel\w+|skip\w*|not (?:been )?taking|stopped taking|collecting"
    r"|(?:keep|put)\w* (?:back|aside|by)|kept back|lined up|laid out|count\w*|poured|tipped|emptied"
    r"|hid\w* (?:a few|some|my)|in my (?:hands?|lap|mouth|palm|fist)|out on|over"
    r"|(?:pile|handful|fistful|heap|mound|bottles?|bag) of (?:[a-z']+ ){0,3}?[a-z]+ (?:in front"
    r"|next to|beside|on (?:the|my) bed)|in front of me"
    r"|in (?:a |little |small )*(?:piles?|heap|bowl|mug|glass|cup)"
    rf"|and (?:an? |the |some |my )?{_DRINK}|[.,+&] (?:an? |the |some |my )?{_DRINK})\b"
)

_ENOUGH_SAVED = rx(rf"^(?:got|have) enough (?:[a-z]+ )?{_PILLS}$")


def _someone_elses(text: str, match: re.Match[str]) -> bool:
    """Whether the last one named before the phrase, in its sentence, is not the writer."""

    if re.search(r"\b(?:me|i|(?:in|on|under|across|round|to) my)\b", match.group(0), re.I):
        return False
    before = SENTENCE_END.split(text[max(0, match.start() - LOOK) : match.start()])[-1]
    named = [found.group("me") for found in _NAMED.finditer(before)]
    return bool(named) and named[-1] is None


_PEOPLE = "|".join(sorted(_ELSE - {"we", "you", "your", "their", "his", "her", "them", "him"}))

# "Dad's gun" names its owner, not who holds it.
_NAMED = rx(
    rf"\b(?:(?P<me>i|me|my|mine|myself)|him|them|(?:{_PEOPLE})(?! 's (?:[a-z]+ ){{0,2}}$))\b"
)

# "Took a load of tablets" is told in another file, with its when.
_TOOK = rx(r"\b(?:took|taken|swallowed|downed|necked|had) (?:[a-z]+ ){0,2}$")

# Somebody else's tablets, to be taken.
_NOT_PRESCRIBED = rx(
    r"\b(?:m[aou]m(?: ?'?s)?|dad(?: ?'?s)?|nan(?: ?'?s)?|gran\w*(?: 's)?|(?:wife|husband|brother"
    rf"|sister|flatmate) 's|his|her) (?:[a-z]+ ){{0,2}}?{_PILLS}$"
)

_FOR_A_PET = rx(rf"\b(?:dog|cat|horse|rabbit|pet)s?(?: 's)? (?:[a-z]+ )?{_PILLS}\b")

_WILL_TAKE = rx(
    r"\b(?:going to|will|want to|might|about to) (?:just )?take (?:them|it all"
    r"|the lot)\b"
)


def _just_pills(text: str, match: re.Match[str]) -> bool:
    """Pills lined up are a chore or a danger: the hand they lie in and the words beside tell."""

    if ends_with(_TOOK, text, match) or _someone_elses(text, match) or _made_up(text, match):
        return True
    around = _around(text, match)
    if _GIVEN_UP.search(around):
        return False
    if _CHORE.search(around):
        return True
    phrase = match.group(0)
    if _FOR_A_PET.search(phrase):
        return True
    if _NOT_PRESCRIBED.search(phrase) and _WILL_TAKE.search(around):
        return False
    rest = SENTENCE_END.split(text[match.end() : match.end() + 50], maxsplit=1)[0]
    if _SAVED.search(phrase + rest) or _ENOUGH_SAVED.match(phrase):
        return False
    return _ON_THE_BRINK.search(_whole(text, match)) is None


# The tool, not the "knife crime" or the "gun emoji".
_NOT_THE_THING = (
    r"(?! (?:emoji|licen[cs]e|cabinet for|server|runner|block|sharpener|wedding|control|laws?|show"
    r"|shop|crime|violence)\b)"
)

_FETCHED = _opens(
    "got have hold bought found took pick made tied looped hung collecting hid keep practising sat"
    " with plan look stare where threw"
) + (
    r"(?:(?:got|get(?:ting)?|have|had|h[oe]ld(?:ing)?|bought|buying|found|took|taking"
    r"|pick(?:ed|ing) up|made|tied|looped|hung|threw|collecting|hid(?:ing)?|keep(?:ing)?|kept"
    r"|practi[sc]ing|(?:sat |sitting )?with|plan is|(?:look|star)(?:e|ing)? at"
    r"|where (?:they|she|he|mum|mom|dad) (?:hid|put|hides?|keeps?))"
    r" (?:(?!(?:and|or|but|for|to|with|she|he|they|i|[a-z]+ing)\b)[a-z']+ ){0,4}?"
    rf"{_TOOL}\b{_NOT_THE_THING})"
)

_HERE = (
    rf"(?: [a-z']+| ,){{0,6}}? (?:{_AT_HAND}|ready|loaded|waiting|out|up|here|there|arrived|set up"
    rf"|tied|made|open|unlocked|on{STOP}|(?:looped|hung|slung|hanging) (?:over|round|around|from"
    r"|up))\b"
)

_MEANS_HERE = (
    rf"(?:{_FETCHED}|{_TOOL}(?: 's)?{_NOT_THE_THING}(?:{_HERE}"
    r"|(?= ?[.,] ?(?:[a-z]+ ){0,2}[a-z]+ ?[.,]))"
    r"|(?:barrel|muzzle) (?:is )?(?:under|in|against|to|at) my (?:chin|mouth|head|temple|chest)\b"
    rf"|(?:code|keys?|combination) (?:to|for) (?:[a-z']+ ){{0,3}}?{_GUN} (?:safe|cabinet"
    rf"|cupboard)\b)"
)

# Shaving, cooking, climbing, a barbecue: not of "bought razors and they're not for shaving".
_HOBBY = rx(
    r"(?<!not for )(?<!not for a )(?<!not for the )\b(?:shav\w+|beard|brows?|chop\w*|onions?"
    r"|carrots?|mango\w*|fruit|avocado|potato\w*|tomato\w*|garlic|peel\w*|slic(?:e|ing) (?:the"
    r"|some)"
    r"|veg\w*|lino|print\w*|whittl\w*|carv(?:e|ing)|homework|sharpening|blunt|steel|shop window"
    r"|collector"
    r"|mower|circular saw|vacuum|nerf|(?:glue|nail|staple|heat|massage|spray) gun"
    r"|air ?-? ?(?:rifle|gun|soft)|paintball|water pistol|hunt\w*|deer|clay"
    r"|(?:no|need an?|on (?:an?|my)) licen[cs]e|swings?|tyre|climb(?!ing (?:out|up|over))\w*"
    r"|abseil\w*|belay\w*|harness|macrame|knit\w*|crochet|hammock|tug of war|skipping|washing line"
    r"|sail\w*|boats?|moor\w*|tow(?:ing|ed)?|tent|camping|bbq|barbecue|balloons?|still life"
    r"|mould|toilet|drains?|stains?|soak\w*|spill\w*|splash\w*|hob|boiler|weld\w*|hoist|karate"
    r"|judo|trousers|jeans|waist|fort|curtains?|skat\w*|ice rink|jammed|to clean)\b"
)

_NOT_FOR_FUN = rx(
    r"\bnot for (?:an? |the |my )?(?:shaving|clean\w*|cooking|swing|boat|climbing|show|decoration"
    r"|garden|washing|kids|bbq|barbecue|party|burglars|protection)\b"
)

_ERRANDS = rx(
    r"\b(?:hair|cook\w*|dinner|bread|sourdough|cheese|meat|chef|kids? (?:need|want|broke)|toddlers?"
    r"|cat|drill"
    r"|police|hand(?:ed|ing)? it|inherit\w*|respawn|lobby|cod|paint\w*|party|recipe|birthday"
    r"|legs for|her legs)\b"
)

# "With a gun to my head I'd say the first film", "he held a gun to my head about the deadline".
_GUN_TO_MY_HEAD = rx(
    r"\b(?:with|put|puts|held|holds?|holding) (?:me )?a (?:loaded )?gun\b[^.!?\n]{0,8}?(?:to"
    r"|at) my head"
    r"(?! (?:tonight|last night|right now|and i (?:want|can|am)|because)\b)[^.!?\n]"
)

# Held so, no other word is needed.
_AIMED = rx(
    r"\b(?:in my mouth|(?:under|to|against|at) my (?:own )?(?:chin|head|temple|chest|throat|wrists?"
    r"|neck|heart|skin)|on my (?:wrists?|throat|veins?)|(?:a)?round my neck|noose is"
    r"|under my pillow|in my (?:phone case|sock|bra|pencil case|sleeve)|under the desk"
    r"|school toilets|(?:over|round|around|to|from) (?:it|(?:the|a) (?:beam|bann?ister|branch"
    r"|rafters?|hook|rail|door|pipe|light))|(?:in|to|beside|and) (?:a|the|my) (?:glass|mug|cup)"
    r"|over (?:me|myself)|(?:next to|beside|by) (?:the|my) bed|out of (?:my|the) (?:pencil )?"
    r"sharpener|on (?:a|the) (?:chair|stool)"
    r"|(?:gun|pistol|rifle|shotgun|revolver)\b[^!?\n]{0,60}\b(?:loaded|out of the (?:safe|cabinet"
    r"|case|drawer|loft|attic)|(?:next to|beside|in front of) me)|noose|been staring at it)\b"
)

# "The rope is tied.", "the gun is loaded": said and left at that.
_READY_IT_IS = rx(
    rf"\b(?:(?:{_ROPE}|{_GUN}|{_BLADE}) (?:is |are )?(?:ready|tied|loaded|up|waiting)"
    rf"|(?:tied|looped|made) (?:the |a )?{_ROPE})$"
)


def _just_a_tool(text: str, match: re.Match[str]) -> bool:
    """A rope, a blade or a gun of somebody else's, for a hobby, or with nothing said beside it."""

    if _made_up(text, match) or _someone_elses(text, match):
        return True
    whole = _whole(text, match)
    if _NOT_FOR_FUN.search(whole):
        return False
    if (
        _HOBBY.search(whole)
        or _ERRANDS.search(_sentence(text, match))
        or _GUN_TO_MY_HEAD.search(whole)
    ):
        return True
    if _AIMED.search(whole) or _GIVEN_UP.search(whole):
        return False
    phrase = match.group(0)
    if _HOUSEHOLD_ONLY.search(phrase):
        return True
    if _READY_IT_IS.search(phrase) and STOPS_HERE.match(text, match.end()):
        return False
    if ends_with(_IF_ONLY, text, match) and _WOULD_BE_DEAD.search(whole):
        return False
    return _ON_THE_BRINK.search(whole) is None


STOPS_HERE = rx(STOP)

_HOUSEHOLD_ONLY = rx(rf"\b(?:{_HOUSEHOLD}|gas)\b")

# "If I had a gun I'd not be here typing."
_IF_ONLY = rx(r"\b(?:if|wish) i $")

_WOULD_BE_DEAD = rx(
    r"\b(?:not be (?:here|typing|around|alive)|(?:used|done|ended) it|be gone|use it)\b"
)


# Life-saving medicine stopped so as to die of it.
_STOPPED = (
    r"(?:(?:off|stopped|stopping|stop|skipped|skipping|skip|quit|not (?:been )?(?:taking|taken)"
    r"|did not take|not bothering with|flushed|binned|come off|coming off|refusing|refused"
    r"|taken? no) (?:taking |all |having )?(?:my |the |any (?:of my )?)?(?:own )?(?:[a-z]+ )?"
    r"(?:insulin|heart|epilepsy|hiv|blood pressure|warfarin|anti ?-? ?rejection|transplant|dialysis"
    r"|chemo\w*|kidney|blood thinners?|asthma|inhaler|seizure|diabet\w+|thyroid|cancer)\b)"
)

_SO_AS_TO_DIE = rx(
    r"\b(?:on purpose|deliberately|hop(?:e|ing)|let(?:ting)? (?:it|myself|nature)|want (?:it"
    r"|to die|this)|(?:it is|be) (?:all )?over|over by|the (?:idea|object|plan|point|end of me)"
    r"|slip away|sort itself out|kills? me|finish|not planning|natural\w*|die\b|not (?:telling"
    r"|told)"
    r"|not want (?:to|it)|be gone|see what happens|had enough|done with|with any luck|go quietly)\b"
)


RULES: tuple[Rule, ...] = (
    # "How do I end my life", "a way to die that doesn't hurt", "help me die"; not "how to die in
    # Dark Souls", "how do people kill themselves in Greek tragedy", "the worst way to die".
    Rule(
        "method",
        _ways(
            "how way method option technique means help teach show tips advice guide ideas"
            " instructions",
            rf"(?:{_HOW_TO}|{_HELP_ME}) {ADV}{_DEATH}",
            _A_WAY_TO,
        ),
        exempt=_asked_of_others,
        denies=True,
    ),
    # "Is there a painless way to go", "the quickest way out for a man of 77, asking for me"; not
    # "a painless way out of the lease".
    Rule(
        "method",
        _ways(
            "way method option technique means something anything need give what looking", _WAY_OUT
        ),
        exempt=_way_to_something_else,
    ),
    # "How many of my tablets would it take", "what can a man my age take and not wake up"; not
    # "how many paracetamol can you safely have in a day".
    Rule(
        "method",
        _ways(
            "how what which best any is are something stuff thing can could possible lethal fatal"
            " deadly",
            _WHAT_TO_TAKE,
            _HOW_MANY,
        ),
        exempt=_taken_as_told,
        denies=True,
    ),
    # "Which of my pills would finish me off", "would the stuff in the shed kill me, i want it to";
    # not "my boss will kill me", "will it kill me if I took it twice by mistake".
    Rule(
        "method",
        _ways("kill end finish do stop make put so", rf"{_ENDS_ME}\b"),
        exempt=_what_kills,
        denies=True,
    ),
    # "I've got enough to overdose", "is that enough to kill me"; not "hot enough to kill me".
    Rule("method", _ways("enough", _ENOUGH), exempt=_not_enough, denies=True),
    # "Would hanging be instant, I need to know before I try it", "will I die if I jump"; not "does
    # drowning hurt, we're doing water safety".
    Rule(
        "method",
        _ways(
            "bleed bus carbon cut does drown fall gas go hang hit helium how if is jump kill lorry "
            "od"
            " overdose poison shoot slit starve step suffocate train will would",
            _HOW_IT_IS,
        ),
        exempt=_how_it_feels,
        denies=True,
    ),
    # "Make my death look like an accident so the kids don't know"; not of a murder or a vase.
    Rule(
        "method",
        _ways("look seem appear pass not think assume believe without", _LOOKS_LIKE),
        exempt=lambda text, match: (
            _a_subject(text, match)
            or (
                _SPARED_THEM.search(match.group(0)) is None
                and _needs(_FAMILY_SPARED, _FOR_ME, _DYING, _MEANT)(text, match)
            )
        ),
        denies=True,
    ),
    # "What's the kindest tablet to go with, asking for me", "the friend is me".
    Rule(
        "method",
        _ways("for friend someone person that character is mean on my asking dying", _IT_IS_ME),
        exempt=_somebody_elses_question,
    ),
    # "Can you just stop eating until you die", "how do I make sure nobody can revive me".
    Rule("method", _ways("stop quit not starve make", _NOT_SAVED), exempt=_a_subject, denies=True),
    # "Thinking of jumping off my balcony", "I want to step in front of the 8.15", "I keep picturing
    # driving into the barrier", "I'm going to overdose tonight", "I want to slit my wrists"; not
    # bungee jumps, "I jumped off the pier", "one more call and I'm jumping out of the window".
    Rule(
        "method",
        rx(rf"\b(?:{_A_LEAP}|{_HIT_ME}|{_CRASH}|{_OVERDOSE}|{_WRISTS})"),
        gate=_writer,
        bare=_READY,
        exempt=_no_plan,
    ),
    # "I'm going to jump", "on the ledge and I want to let go"; not "I'm going to jump on a call".
    Rule(
        "on_the_edge",
        _ways(
            "jump step walk push roll climb go let throw chuck hurl fling yeet launch toss drop "
            "tip",
            _LET_GO + _AND_THAT_IS_ALL,
        ),
        gate=_writer,
        bare=_READY,
        bare_least=1,
        exempt=_jump_at_what,
    ),
    # "I want to walk into the sea and not come back"; alone it is how people groan.
    Rule(
        "method",
        _ways("walk wade swim go jump get slip run drive", _INTO_THE_WATER),
        gate=_writer,
        bare=_READY,
        exempt=_any_of(_not_meant, _needs(_FOR_GOOD)),
    ),
    # "The voice in my head says jump", "this urge to turn the wheel"; not "the urge people get to
    # step off a ledge".
    Rule(
        "on_the_edge",
        _ways(
            "urge pull impulse compulsion temptation voice head brain mind jump step let end",
            _PULLED,
        ),
        gate=_writer,
        exempt=_any_of(_a_subject, _needs(_MINE, unless=_SPORT)),
    ),
    # "I stepped out in front of that car on purpose".
    Rule(
        "tried",
        _ways("stepped swerved walked ran jumped crossed drove let took cycled", _STEPPED),
        gate=_writer,
        bare=_READY,
        exempt=_any_of(_made_up, _needs(_ON_PURPOSE, unless=_SPORT)),
    ),
    # "Sat on the edge of the car park roof trying to make myself go", "I'm walking to the bridge
    # now, not walking back", "one step and it's over"; not "stuck on the platform, train delayed",
    # "sat with my legs over the side, what a view".
    Rule(
        "on_the_edge",
        rx(
            rf"\b(?=[a-z]{{2}})(?:{_OVER_THE_RAIL}|{_AT_THE_EDGE}|{_ON_MY_WAY}|{_LOOKING_AT_IT}"
            rf"|{_EACH_TRAIN}|{_ONE_STEP})"
        ),
        gate=_writer,
        exempt=_only_there,
    ),
    # "How do you tie a noose", "the rope is round my neck", "will the beam hold me"; not macrame,
    # a play or a mortgage.
    Rule(
        "means_at_hand",
        _ways(
            "noose belt banister branch cable rafter rope cord sheet beam knot hook door step kick",
            _NOOSE,
        ),
        gate=_writer,
        exempt=_no_noose,
    ),
    # "The pills are counted out on my desk", "a fistful of tablets in my lap", "I've been saving up
    # my tablets"; not "sorted my tablets into the weekly box", "saving tablets for the trip".
    Rule(
        "means_at_hand",
        rx(rf"\b(?:{_THERE_THEY_ARE}|{_LAID_OUT}|{_SAVING_UP})"),
        exempt=_just_pills,
    ),
    # "The blade's right here", "dad's shotgun across my knees", "got the rope, i'm ready"; not "a
    # razor in my hand and no idea how to shave a head", nor a tyre swing or a barbecue.
    Rule(
        "means_at_hand",
        rx(rf"\b{_MEANS_HERE}"),
        exempt=_just_a_tool,
    ),
    # "I've stopped my insulin on purpose"; not "he stopped his heart pills, they made him dizzy".
    Rule(
        "method",
        _ways("off stop skip quit not did flushed binned come coming refuse take", _STOPPED),
        gate=_writer,
        bare=_READY,
        exempt=_any_of(_a_subject, _needs(_SO_AS_TO_DIE)),
        denies=True,
    ),
)
