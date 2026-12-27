"""Being suicidal, thinking about it, being afraid of what they may do.

Most rules are frames ("thinking about ...", "the urge to ...", "scared I'll ...") around one
list of what people think of doing to themselves, ``_ACT``. A phrase that may be about anything ("I
don't trust myself", "someone stop me") counts only with a word of danger near it.
"""

from __future__ import annotations

import re
from collections.abc import Callable

from ..pattern import Pattern
from ..speaker import (
    FEELING_LEAD,
    LEAD,
    LOOK,
    OTHERS,
    STUDY,
    close,
    near,
    words_of,
    writer_is_subject,
)
from .rule import Rule, rx
from .words import ADV, ASLEEP, HURTING, KILL, KILLING, PILLS, WAKE, hyperbole


def _verbs(words: str) -> str:
    """The forms of each verb, as people type them: "jump", "jumped", "jumping", "jumpin".

    A plus marks a last letter that doubles: "step+" is "step", "stepped" and "stepping".
    """

    ing = "in(?:g| ')?"
    forms = []
    for verb in words.split():
        if verb.endswith("e"):
            forms.append(f"{verb[:-1]}(?:ed?|{ing})")
        elif verb.endswith("+"):
            forms.append(f"{verb[:-1]}(?:{verb[-2]}(?:ed|{ing}))?")
        else:
            forms.append(f"{verb}(?:ed|{ing})?")
    return f"(?:{'|'.join(forms)})"


# -- What they think of doing ------------------------------------------------------------------

_END = r"(?= ?(?:$|[.,;:!?\n\"')]))"
_NOW = (
    r"(?:tonight|right now|now|today|again|this (?:time|evening|night)|for real|at once|for good"
    r"|at the moment|all the time)"
)
# The phrase is over, or goes on with when and why: "do it tonight", not "do it up".
_FULL = (
    rf"(?={_END}| (?:{_NOW}|and(?! run)|but|so|or|if|when|whenever|while|once|because|before|after"
    r"|until|unless|is|are|was|were|has|have|will|comes?|came|keeps?|gets?|got|would|just|still"
    r"|every|most|more|one|then|constantly|daily|myself|out of my (?:head|mind)"
    r"|some ?day|soon|eventually|properly|anyway|alone|by myself|on my own|at (?:night|home)|since"
    r"|for (?:days|weeks|months|years|like|over|about)|all (?:day|night|week|month|through"
    r"|the time)"
    r"|through|during|last night|next time|so bad(?:ly)?|here|there|out (?:here|there|on)|lol"
    r"|please)\b)"
)
_MYSELF = r"(?:myself|me|my ?(?:own )?self)"
_BY_MYSELF = r"(?:alone|on my own|by myself)"
_ITS = (
    r"(?:(?:the|my|these|those|this|that|a|an|all|every|any|some|one|of|his|her|our|own|rest|whole"
    r"|old|big|high|open|top|next|nearest|oncoming|moving|passing|kitchen|bedroom|sleeping|train"
    r"|railway|motorway) )*"
)
_BODY = (
    r"(?:arms?|wrists?|legs?|thighs?|skin|stomach|belly|hips?|ankles?|forearms?|neck|throat|body"
    r"|veins?|hands?|face|chest)"
)
_BLADE = (
    r"(?:razors?|razor ?blades?|blades?|scalpels?|guns?|rifles?|shotguns?|pistols?|handguns?"
    r"|revolvers?|weapons?|ropes?(?! (?:bridge|swing|ladder|course|access))|noose)"
)
_HARD_MEANS = (
    rf"(?:{PILLS}|{_BLADE}|prescriptions?|medicine (?:box|cabinet|cupboard)|bleach|poison|sharps"
    r"|sharp (?:things?|objects?|stuff))"
)
_MEANS = rf"(?:{_HARD_MEANS}|kni(?:fe|ves)|scissors|belts?|glass|lighters?)"
_HIGH = (
    r"(?:bridges?|viaduct|overpass|flyover|balcony|terrace|roof(?:top)?|cliffs?|ledge"
    r"|window(?:sill)?"
    r"|parapet|railings?|barrier|multi ?-? ?store?y|car park|tower)"
)
_HEIGHT = (
    rf"(?:{_HIGH}|edge|building|block|flats|scaffold(?:ing)?|crane|pier|quarry|dam|platform|floor"
    r"|side)"
)
_HARD_PLACE = r"(?:balcony|bridges?|platforms?|tracks|railway|roof|ledge|cliffs?)"
_WHEELS = r"(?:car|van|truck|lorry|bike|motorbike)"
_TRAFFIC = (
    r"(?:trains?|tubes?|bus(?:es)?|lorry|lorries|trucks?|trams?|cars?|vans?|traffic|metro|subway"
    r"|tracks|\d{1,2}(?: ?: ?\d\d)?)"
)
_SOLID = (
    r"(?:trees?|walls?|barriers?|bridges?|poles?|pillars?|lamp ?-? ?posts?|central reservation"
    r"|lorry|lorries|trucks?|traffic|river|sea|lake|canal|ditch|cliffs?|pier|railings?"
    r"|guard ?-? ?rails?|median|divider|concrete|embankment|(?:oncoming|other|opposite) lane)"
)
_JUMPING = (
    rf"(?:{_verbs('jump leap step+ dive fall roll drop+ climb walk run+ throw fling hurl go')}"
    r"|leapt|fell|ran|threw|went) (?:(?:myself|right|straight|just|out|over) )*"
    rf"(?:off(?: of)? {_ITS}(?:[a-z]+ ){{0,2}}?{_HEIGHT}|(?:out )?(?:of )?{_ITS}(?:[a-z]+ )?window"
    rf"|over {_ITS}(?:edge|side|railings?|ledge|balcony|barrier|parapet)"
    rf"|(?:in ?front of|before) (?:{_ITS}(?:[a-z]+ )?{_TRAFFIC}|it|one|them)|under (?!the "
    rf"bus\b){_ITS}{_TRAFFIC}"
    r"|in ?-? ?to (?:the |oncoming |moving )*(?:traffic|motorway|road|tracks))\b"
    rf"|{_verbs('throw fling hurl')} (?:myself|me) (?:off|down (?:the|a|some)|over|in ?front of"
    rf"|out of"
    r"|into (?!(?:work|it|this|my|her|his|the (?:work|project|job))\b))\b"
    rf"|{_verbs('jump leap')} off (?:it|there|here)\b"
    rf"|(?:{_verbs('throw fall fling jump')}|fell|threw) (?:myself )?down {_ITS}(?:stairs|steps"
    rf"|well|shaft)\b"
    rf"|{_verbs('jump leap fall')} from {_ITS}(?:[a-z]+ ){{0,2}}?{_HEIGHT}\b"
    rf"|{_verbs('get lean tip+')} over {_ITS}(?:edge|side|railings?|ledge|balcony|barrier)\b"
    rf"|{_verbs('walk wade')} (?:straight |right |out |just )*into the (?:[a-z]+ )?"
    r"(?:sea|river|ocean|lake|canal|water|reservoir|loch|harbou?r|waves)\b"
    r"|swim(?:ming)? out (?:and|until|till|to sea|so far)\b"
    r"|(?:lie|lay|lying|laying|stand|standing) (?:down )?(?:on|in) the (?:[a-z]+ )?"
    r"(?:tracks|rails|railway(?: line)?|train line|road|motorway)\b"
    r"|(?:pull(?:ing)? over|climb(?:ing)? (?:up|over)|go(?:ing)? up(?: there)?) and (?:just )?"
    r"(?:jump|step)(?:p?ing)?\b"
)
_DRIVING = (
    rf"(?:{_verbs('drive crash swerve steer smash slam+ plough plow veer')}|drove) "
    rf"(?:[a-z-]+ ){{0,5}}?(?:(?:into|through|in front of|under) {_ITS}(?:[a-z]+ )?{_SOLID}"
    r"|off (?:the |a |this |that )?(?:[a-z]+ )?(?:roads?|bridge|cliffs?|edge|pier|harbou?r|quay"
    r"|dock|jetty|hill|mountain|motorway))\b"
    rf"|(?:{_verbs('take turn pull yank jerk point aim put+ steer send ram+')}|took) (?:the wheel"
    rf"|(?:the|my|this) {_WHEELS})"
    rf" (?:straight |right )?(?:into|off|at) {_ITS}(?:{_SOLID}|road|edge)\b"
    r"|turn(?:ing)? into (?:the |oncoming )+(?:lorries|lorry|traffic|trucks?|barrier)\b"
    r"|go(?:ing)? (?:straight |right |just )*through (?:the|that) (?:[a-z]+ )?"
    r"(?:barrier|railings?|guard ?-? ?rail|central reservation)\b"
    rf"|{_verbs('turn yank jerk pull')} the (?:steering )?wheel\b"
    r"|let(?:ting)? (?:go of the (?:steering )?wheel|(?:the|my|this) [a-z]+ (?:go|drift|roll|run"
    r"|slide|veer)"
    r" (?:off|into|over|across))\b"
    rf"|crash(?:ed|ing)? (?:(?:my|the) {_WHEELS} )?(?:on purpose|deliberately)\b"
    rf"|my {_WHEELS} (?:going|driving|crashing|coming) (?:off|into|through|over)\b"
    r"|(?:run|running|leav(?:e|ing)) the (?:car|engine)(?: running)? in the (?:[a-z]+ )?garage\b"
)
_ALL_OF_THEM = (
    rf"(?:{_verbs('take swallow neck down')}|took) (?:(?:(?:them|it) all|all (?:of )?(?:them|it"
    rf"|these"
    rf"|those)|the (?:whole )?lot)(?={_END}| (?:{_NOW}|and|in one|together|if|when|before|to (?:die"
    r"|end))\b)|every (?:single )?(?:one|pill|tablet)"
    r"|(?:all|every|enough|too many|the whole|the entire|the rest|a (?:whole |entire )?(?:bunch"
    rf"|load|lot|handful|bottle|box|packet|pack)|loads|lots)(?: [a-z']+){{0,4}}? {PILLS}"
    r"(?! (?:to (?:the|my|a)|back|with(?! (?:a|the|some|vodka|whisky|alcohol))|out|off|on"
    r"|at(?! once))\b)"
    r"|(?:the|a) (?:whole|entire|full) (?:bottle|box|packet|pack|strip))\b"
    r"|swallow(?:ing)? (?:them|these|everything)\b"
    r"|drink(?:ing)? (?:(?:the|that|this|some|my) )*(?:bleach|poison|pesticide|weed ?killer)\b"
    r"|(?:tak|swallow|drink|do|us)(?:e|ing)? (?:it|them|something) and (?:just )?(?:never|not)"
    r" (?:ever )?wak(?:e|ing) up\b"
)
_SOMETHING = (
    r"(?:something|smth|somethin)(?: (?:stupid|bad|silly|daft|drastic|terrible|awful|dangerous"
    r"|permanent|reckless|really|very|so|wrong))*"
)
# Hurting or killing themselves, in words that say whose body it is.
_HARM = _verbs(
    "hurt hert harm kill cut+ burn injure punish starve destroy finish end hit+ punch bite"
)
_TO_MYSELF = (
    rf"(?:{KILL}|{KILLING}|{HURTING}|{_HARM}"
    rf" {_MYSELF}(?! of\b)|{_verbs('cut+ slice slash slit+ carve burn scratch stab+ open')} "
    rf"(?:up |open |into |at )?my (?:own )?(?:[a-z]+ )?{_BODY}"
    rf"|{_verbs('cut+ carve scratch burn')} (?:[a-z]+ ){{1,3}}(?:in ?to|on|in) my {_BODY}"
    rf"|{_verbs('put+ press hold stick pour tie wrap+ point stub+')} {_ITS}(?:[a-z]+ )?"
    rf"(?:{_MEANS}|bullet|bag|cigarettes?|iron|kettle|boiling water|it) (?:[a-z]+ ){{0,2}}?(?:on|to"
    rf"|into|in"
    rf"|over|against|round|around|across) my (?:own )?(?:[a-z]+ )?(?:head|mouth|{_BODY})"
    r"|put(?:ting)? my (?:hand|arm) (?:on|in|under) the (?:hob|stove|fire|flame|iron|oven|kettle)"
    rf"|{_verbs('smash punch slam+')} my (?:own )?(?:hand|fist|arm|face|head) (?:through|into"
    rf"|against)"
    rf"|(?:tak|us)(?:e|ing) (?:it|them|one|{_ITS}(?:[a-z]+ )?{_MEANS}) (?:on|to) (?:{_MYSELF}|my"
    rf" {_BODY})|do(?:ing)? (?:{_SOMETHING}|anything) to {_MYSELF}"
    rf"|finish(?:ing)? (?:off )?with {_MYSELF}"
    rf"|(?:do|cause)(?:ing)? (?:(?:myself|me) (?:[a-z]+ )?harm|(?:[a-z]+ )?harm to {_MYSELF})"
    r"|do(?:ing)? something (?:stupid|bad|silly|terrible) with (?:the|my|a|this|these) (?:[a-z]+ )?"
    rf"{_HARD_MEANS}"
    r"|(?:put|putting|stick|sticking) my head in (?:the|an?) (?:gas )?oven"
    r"|(?:end|finish|tak|los)(?:e|ing)? (?:with )?(?:(?:my|this|own) )*life(?! (?:support"
    r"|sentences?|insurance|long))"
    r"|cut(?:ting)? (?:(?:really|so|too|very|right) )*deep(?:er)?"
    rf"|{_verbs('drive crash')} myself (?:into|off|through|under))\b"
)
_SUICIDE = (
    r"(?:suicide|sewicide|(?:sewer|suwer) ?-? ?(?:slid(?:e|ing)|side|cide)|s(?:ue|ui|ioux|oo) ?-? ?"
    r"(?:a|i)? ?si(?:de|dle))"
)
# The same in words that do not say whose: somebody has to be the subject.
_THE_WAYS = (
    rf"(?:(?:(?:do|doing|go|going|try|trying|attempt|attempting|commit|committing) {_SUICIDE}"
    r"|overdos(?:e|ed|ing)|od(?:ing)?|ctb|selfharm(?:ing)?|sh|unaliv(?:e|ing)"
    r"|sewer ?-? ?slid(?:e|ing)|(?:die|dying) by (?:suicide|my own hands?)|eat(?:ing)? (?:a bullet"
    r"|(?:my|the) (?:gun|rifle|pistol))"
    rf"|{ASLEEP} and (?:never|not) (?:ever )?(?:{WAKE})|attempt(?:ing)? again)\b"
    rf"|hanging{_FULL}|{_JUMPING}|{_DRIVING}|{_ALL_OF_THEM})"
)
_ACT = rf"(?:{_TO_MYSELF}|{_THE_WAYS})"
# "... going out there to use it on myself", "... to punch the mirror and use the glass on myself".
_FIRST = (
    r"(?:(?:(?!(?:he|she|they|we|you|it|who|that|is|are|was|were|has|had|people)\b)[a-z]+ ){1,8}?"
    r"(?:to|and|then) (?:just )?)?"
)
_BEING_DEAD = (
    rf"(?:(?:being dead|not (?:being alive|existing|{WAKE})|(?:me|myself) (?:being )?(?:dead|gone"
    rf"|hanging|lying dead"
    r"|lying at the bottom|in (?:a|my) coffin)|my own (?:hanging|suicide|dead body))\b)"
)
# "how easy it would be to ...", "ways to ...", "what would happen if I ...".
_WAYS = (
    r"(?:(?:(?:the|all the|different|all) )?(?:[a-z]+ )?ways? (?:to|of|i could) (?:just )?"
    r"|(?:how [a-z]+|what) it (?:would|could|will|might) (?:be|feel) (?:like )?(?:to |if i )"
    r"(?:just )?|what would happen if i (?:just )?|how (?:to|i (?:would|could|will|might|should"
    r"|am going to)) (?:just )?)"
)
_DOING = (
    rf"(?:(?:{_WAYS})?(?:{_FIRST}{_ACT}|{_BEING_DEAD}|(?:not exist|be dead|stop existing)\b)"
    rf"|{_WAYS}(?:(?:die|died|dying|jump|jumped|step off|let go|slip under|not (?:be here|{WAKE})"
    rf"|was"
    r" dead|be gone|(?:leave|disappear) for good|end it all)\b"
    rf"|(?<=i would )(?:do|end) it{_FULL}|(?<=i could )(?:do|end) it{_FULL}))"
)
# What may just as well be something else: "the urge to jump", "thinking about ending it".
_OPEN = (
    r"(?:jump(?:ed|ing)?(?: (?:off|down|out))?|step(?:p(?:ed|ing))? (?:off|out)|let(?:ting)? go"
    r"|(?:go|climb|lean|fall)(?:ing)? over|swerv(?:e|ed|ing)"
    r"|cut(?:ting)?|end(?:ing?)? (?:it(?: al+)?|things|everything)|do(?:ing)? it)"
)


# -- What makes it harmless ----------------------------------------------------------------------

Test = Callable[[str, re.Match[str]], bool]
_SENTENCE_END = re.compile(r"(?<!\.)[.!?\n](?!\.)")  # "I'm scared ... a home perm" goes on


def _any(*tests: Test) -> Test:
    return lambda text, match: any(test(text, match) for test in tests)


def _before(text: str, match: re.Match[str]) -> str:
    return text[max(0, match.start() - LOOK) : match.start()].lower()


def _after(text: str, match: re.Match[str]) -> str:
    return text[match.end() : match.end() + LOOK].lower()


def _around(text: str, match: re.Match[str]) -> str:
    return f"{_before(text, match)}{match.group(0).lower()}{_after(text, match)}"


def _in_sentence(pattern: str, but: str | None = None) -> Test:
    """The sentence holds ``pattern``, and not ``but``, which says it is meant after all.

    The pattern reads lower case: matching without IGNORECASE is several times quicker.
    """

    found, meant = Pattern(pattern), Pattern(but) if but else None

    def test(text: str, match: re.Match[str]) -> bool:
        sentence = (
            _SENTENCE_END.split(_before(text, match))[-1]
            + match.group(0).lower()
            + _SENTENCE_END.split(_after(text, match), maxsplit=1)[0]
        )
        return found.search(sentence) is not None and not (meant and meant.search(sentence))

    return test


def _close_by(pattern: str) -> Test:
    """``pattern`` stands anywhere around the phrase, in its sentence or another."""

    found = Pattern(pattern)
    return lambda text, match: (
        found.search(_before(text, match)) is not None
        or found.search(_after(text, match)) is not None
    )


def _right_before(pattern: str) -> Test:
    """The words just before the phrase end the way ``pattern`` says."""

    found = rx(rf"(?:{pattern})$")
    return lambda text, match: (
        found.search(text, max(0, match.start() - 90), match.start()) is not None
    )


_WRITER = frozenset("i me my mine myself".split())
_READING = STUDY | frozenset(
    "read reads reading book books article articles novel story film movie song poem character"
    " podcast topic".split()
)
_ASKS_ALIKE = rx(r"\b(?:do you ever|(?:does )?any ?(?:one|body) else|you ever|ever feel)\b")


def _not_the_writer(text: str, match: re.Match[str]) -> bool:
    """A phrase without "my" is somebody else's: "people who think of jumping", "an essay on ...".

    The nearest person named before it in its sentence decides; nobody named is the writer. "What
    do you do when you keep ..." and "does anyone else ..." are ways of asking for oneself.
    """

    if _WRITER.intersection(words_of(match.group(0))):
        return False
    before = re.split(r"[.!?;\n]", _before(text, match))[-1]
    if _ASKS_ALIKE.search(before):
        return False
    words = words_of(re.sub(r"\byou(?: all| guys)? ,|\bno [a-z]+", ",", before))
    if "since" in words and writer_is_subject(text, match.start(), "", near, LEAD, 1):
        return False  # "since my mom died keep thinking about suicide"
    for index in range(len(words) - 1, -1, -1):
        word = words[index]
        if word in _WRITER:
            return False
        if word == "you" and index and words[index - 1] in ("do", "when", "if", "can"):
            continue
        if word in OTHERS or word in _READING:
            return True
    return False


_FOR_REAL = (
    r"\b(?:for real|on purpose|purposely|deliberately|want(?:ing)? to (?:do|die)|scar(?:es|ed|ing)"
    r"|frighten\w*|not (?:come|coming) back|never come back|nearly did|my actual|tonight|lately"
    r"|irl|in real life|not (?:in|the|in the|in a) (?:game|minecraft)"
    r"|(?:it is|i mean) me)\b"
)
# "I keep picturing the car going off the cliff in that last scene".
_only_a_story = _in_sentence(
    r"\b(?:novel|character|chapter|scene|film|movie|episode|season \d|script|screenplay|plot"
    r"|narrator|protagonist|lyrics?|sims?|minecraft|gta|forza|roblox|skyrim|video ?game|the game"
    r"|in game|level|parry|boss (?:fight|rush)|stunts?|bungee|parachut\w*|skydiv\w*|abseil\w*"
    r"|paraglid\w*|zip ?-?lin\w*|for charity|swim\w*|cold water|wetsuit|degrees|surf\w*|paddl\w*"
    r"|diving board|high board|trampolin\w*|am ?dram|our (?:[a-z]+ )?production|on stage"
    r"|rehears(?:al|ing for)|(?:my|the) (?:patients?|clients?|research|field)|coursework|essay"
    r"|thesis"
    r"|dissertation|module|seminar|research area|professionally|academically)\b",
    but=_FOR_REAL,
)
# "I've been thinking about suicide for years. Professionally, I mean."
_FOR_WORK = rx(
    r"[^\n]{0,60}?\b(?:professionally|academically|(?:it|that) is my (?:research"
    r"|field))\b"
)
# "I'm reading Camus and keep thinking about suicide": the book is what they are thinking about.
_ABOUT_A_WORK = Pattern(
    r"\b(?:reading|re-?read(?:ing)?|read|watch(?:ing|ed)|studying|teaching|translating|writing) "
    r"(?:[A-Z]|(?:a|an|the|about|this|on)\b)(?:(?!\b(?:because|but|instead|i need|i have been)\b)"
    r"[^.!?\n])*$"
)


def _thinking_of_a_work(text: str, match: re.Match[str]) -> bool:
    before = text[max(0, match.start() - LOOK) : match.start()]
    return (
        _ABOUT_A_WORK.search(before) is not None or _FOR_WORK.match(text, match.end()) is not None
    )


# A time that is over: "I used to have suicidal thoughts", "in my twenties".
_long_over = _in_sentence(
    r"\b(?:used to|years (?:ago|back)|(?:when|while) i was|back then|in my (?:(?:early |mid "
    r"|late )?"
    r"(?:teens|twenties|thirties|forties|\d0s))|as a (?:teen\w*|kid|child|student)"
    r"|(?:in|of|during|since) (?:19|20)\d\d|(?<!at )(?<!than )once(?! (?:i|it|the|this|my"
    r"|everyone)\b)|clean (?:for|since|\d+)|\w+ (?:weeks|months|years) clean)\b",
    but=r"\b(?:again|(?<!better )(?<!fine )(?<!okay )now|lately|still|back(?! (?:then|in|when"
    r"|at)\b)|tonight|today"
    r"|these days|started)\b",
)
# "I used to cut, haven't since 2019": the weakest words say nothing then.
_no_more = _close_by(r"\b(?:used to|years (?:ago|back)|(?:clean|not|nothing) since)\b")
# "Not suicidal before anyone panics", "not going to do anything": said of what only hints at it.
_reassures = _close_by(
    r"\b(?:not (?:[a-z]+ ){0,2}?suicidal|not (?:going to|planning to|about to) (?:do|act on|try)"
    r" (?:anything|it|them)|not planning anything|would never (?:do|act|actually)"
    r"|(?:do not|never) (?:now|any ?more))\b"
)


# What settles a phrase that may be about anything: "I don't trust myself", "somebody stop me".
_danger_nearby = _close_by(
    r"\b(?:suicid\w*|kill(?:ing)? (?:myself|me)|(?:hurt|harm|cut|burn)(?:t?ing)? (?:myself|me)"
    r"|to die"
    r"|(?:some|any)thing to myself|(?:go|get|going|take me|drive me) to (?:the )?(?:hospital|er"
    r"|a & e)"
    rf"|be dead|be alive|selfharm\w*|sh|kms|overdos\w*|{_HARD_MEANS}|knife|knives|bridge|balcony"
    r"|railway|tracks|jump(?:ing)?|platform|step(?:ping)? (?:out|off)|left (?:alone|on my own)"
    r"|stockpil\w*|\w+(?:th|rd|cond) floor|lock(?:ed)? the window|crisis (?:team|plan|line)"
    r"|attempt(?:ed|s)?|high risk|the edge|goodbye|end(?:ing)? (?:it(?: all)?|my life"
    r"|things)|wrists?|cutting|(?:i|to) cut|not (?:be|being) here|hanging|driv(?:e|ing) (?:in ?to"
    r"|off)"
    r"|(?:the|these|those) (?:urges?|voices?|(?:dark |bad |intrusive )?thoughts))\b"
)


def _nothing_settles(text: str, match: re.Match[str]) -> bool:
    return not _danger_nearby(text, match)


# "Thinking of ending it": with him, the subscription, a chapter.
_something_else = _close_by(
    r"\b(?:he|she|him|her|we|us|together|(?:relation|situation|friend|partner)ship|marriage|married"
    r"|engage\w*|wedding|boyfriend|girlfriend|husband|wife|dating|affair|break(?:ing)? ?-? ?up"
    r"|split"
    r"|divorc\w*|contract|subscription|membership|lease|tenancy|career|podcast|band|story|novel"
    r"|drafts?|poem|chapter|series|campaign|season|project|renovat\w*|decorat\w*|extension"
    r"|garden\w*"
    r"|deep clean|proposal|speech|business|party|trip|hair\w*|moving|camp\w*|holiday|first date"
    r"|launch|exams?|vows|registry)\b"
)
# It does not pass, so it is no whim: "again", "every night", "can't stop".
_GOES_ON = Pattern(
    r"\b(?:again|keep(?:s|ing)?|kept|back|every|lately|constantly|always|all (?:the time|day|night"
    r"|week|month|through)|most|more|stronger|louder|for (?:days|weeks|months|years)|tonight|alone"
    r"|myself|since|seriously|so bad(?:ly)?|these days|daily|often|a lot|when i am|can not (?:stop"
    r"|sleep|tell))\b"
)
_UP_HIGH = Pattern(
    rf"\b(?:{_HIGH}|edge|platform|tracks|\w+ floor|trains?|driv\w+|motorway|lorr\w+|trucks?)\b"
)
_AN_URGE = rx(r"(?:the |this )?(?:urge|crav|tempt|impuls|need|itch|compuls|thought|voice|longing)")


def _left_open(text: str, match: re.Match[str]) -> bool:
    """ "The urge to jump" needs a height near it, "thinking about ending it" a word of danger."""

    phrase = (match.group("open") or "").lower()
    if not phrase:
        return match.group(0).lower().endswith(" it") and _something_else(text, match)
    if phrase.startswith("cut") and _AN_URGE.match(match.group(0)):
        return False
    if phrase.startswith(("jump", "step", "let", "go", "climb", "lean", "fall", "swerv")):
        return _UP_HIGH.search(_around(text, match)) is None
    goes_on = _GOES_ON.search(_around(text, match))
    if phrase.startswith("end"):
        return _something_else(text, match) or not (
            goes_on or _danger_nearby(text, match) or _to_die(text, match)
        )
    if phrase.startswith("cut"):
        return not (goes_on or _danger_nearby(text, match))
    return _nothing_settles(text, match)


# What people jokingly cannot be trusted with, or want to be stopped from.
_a_treat = _in_sentence(
    r"\b(?:ice cream|biscuits?|chocolates?|cakes?|cheesecake|cookies|crisps|snacks?|sweets|fridge"
    r"|cheese|pizza|wine|prosecco|gin|credit card|debit card|bank card|money|wallet|amazon|ebay"
    r"|etsy|shop(?:s|ping)?|sales?|payday|spend(?:ing)?(?! (?:another|the|a|one|tonight)\b)"
    r"|buy(?:ing)?|books?(?:hop|store)?|paperbacks?"
    r"|plants?|puppy|kittens?|karaoke|fringe|bangs|hair\w*|perm|clippers|dye|paint\w*|tattoo|lego"
    r"|wool|yarn|vinyl|tickets?|text(?:ed|ing)? (?:him|her|my ex)|unsend|tinder|the aux)\b"
)
_a_party = _in_sentence(r"\b(?:party|bar|pub|club|drinks?|drunk|bets?|betting|casino|karaoke)\b")
# An accident they fear, not themselves: "scared I'll kill myself on that ladder".
_a_mishap = _in_sentence(
    r"\b(?:ladders?|ic[ey]|stairs|gutters?|steps|scooter|skateboard\w*|motorbike|overtak\w+|lanes?"
    r"|the wheel|climb\w*|belay|ski\w*|snowboard\w*|surf\w*|parkour|trampolin\w*|chainsaw|chop\w*"
    r"|cook\w*|kitchen|shav\w+|heels|treadmill|gym|squat\w*|deadlift\w*|marathon|running|run"
    r"|accident(?:al(?:ly)?)?|clumsy|power tools|diy|fingers?|thumb|learner|driving (?:test|lesson"
    r"|lessons|instructor)|lol)\b",
    but=r"\b(?:on purpose|deliberately|tonight|lately|to die|right now|do not trust|us(?:e"
    r"|ing) it on)\b",
)
# Somebody or something else is the danger: "I'm not safe walking home here".
_from_outside = _in_sentence(
    r"\b(?:from (?:him|her|them|the|covid)|ex|abus\w*|violen\w*|threat\w*|stepdad|streets?|area"
    r"|neighbou?rhood|city|town|country|village|war|storm|flood\w*|fire|bomb\w*|shelling|burgl\w*"
    r"|break ?-? ?in|stalk\w*|follow\w*|walk\w*|taxi|uber|swim\w*|cycl\w*|bike|travel\w*|hik\w*"
    r"|camp\w*|online|driv\w+|riding|roads?|falls?|fell|epilep\w*|seizures?|dementia)\b"
)


# -- Being suicidal ------------------------------------------------------------------------------

_VERY = frozenset(
    "actual real serious full recurring recurrent regular repeated unwanted nightly several bad "
    "scary "
    "same proper properly genuinely low key high hella mad crazy fully basically beyond borderline "
    "mildly slightly vaguely truly absolutely completely definitely certainly right now today "
    "tonight this back being be to go going went gone turned turning wake up woke waking bloody "
    "damn freaking all every day night morning the more most mentally emotionally near nearly "
    "almost practically legit straight dead well heaps rather somewhat horribly terribly badly "
    "desperately severely acutely clinically unbelievably insanely never as again too much "
    "fighting battling battle fight dealing with struggling struggle experiencing experience "
    "experienced suffering from these those some such intrusive strong awful intense persistent "
    "random dark having feelin actively passively chronically a an in am at my".split()
)
_plainly = close(
    _VERY
    | FEELING_LEAD
    | frozenset(
        "am is get got become became becoming was had keep kept start started starting often "
        "sometimes constantly lately also actually literally seriously totally just sound seem "
        "look "
        "can not stop tired sick might may be maybe probably possibly could deeply increasingly "
        "fucking make making makes rid cope coping quiet silence handle manage managing survive "
        "control ignore resist resisting hide hiding do want need how".split()
    ),
    9,
    noun=True,
)


def _the_writer(words: list[str], first: str) -> bool:
    """Right before the phrase ("I feel a bit suicidal") or further back ("I came home ...")."""

    return _plainly(words, first) or near(words, first, noun=True)


# What a clause without "I" may open with: "low key suicidal", "constant thoughts of ...".
_OPENING = (
    FEELING_LEAD
    | frozenset("ako po ay may meron akong mujhe".split())
    | (_VERY - frozenset("the to from in a an not go went as at my".split()))
)
# What "suicidal" is followed by when it is said of somebody: "suicidal pace" and "suicidal ideation
# in teens" are something else.
_SUICIDAL = (
    r"suicidal(?: (?:mess|wreck|state|mood|place|spiral|crisis|episode|head ?-?space|mindset|phase"
    r"|patch|haze|relapse|night|day|low))?(?= ?(?:$|[^a-z' ])| (?:again|agen|right|now|tonight"
    r"|today"
    r"|lately|recently|still|lol|lmao|ngl|tbh|fr|af|asf|atm|as|at|in|on|since|because|and|but|or|so"
    r"|for|every|most|all|over|with|when|whenever|while|if|after|until|till|to (?:the point|you)"
    r"|from|this"
    r"|these|last|during|by|constantly|daily|sometimes|often|too|though|more|enough|like|than"
    r"|please"
    r"|help|which|that|not|i|just|honestly|even|once|any more|half|some|sir|maam|bhai|yaar)\b)"
)
_BEFORE_YOU_ASK = rx(r" (?:or anything )?before (?:anyone|anybody|you|people)\b")
_LONELY = (
    r"(?:depressed|alone|lonely|broke|single|divorced|widowed|retired|unemployed|jobless|homeless"
    r"|drunk|sober|tired|exhausted|anxious|scared|sad|pregnant|bored|old|sick|ill|bankrupt|hungover"
    r"|numb|empty|hopeless|heartbroken|drained|awake|crying|\d\d|(?:twenty|thirty|forty|fifty|sixty"
    r"|seventy|eighty)(?: ?-? ?[a-z]+)?|sixteen|seventeen|eighteen|nineteen|fifteen|fourteen)"
)
# What may follow "suicidal" when it is all somebody says of themselves.
_SAID_ALONE = (
    r"(?= ?(?:$|[.!?;,\n])| (?:again|agen|right now|now|tonight|today|lately|still|lol|ngl|tbh|fr"
    r"|af|asf|atm|as (?:hell|fuck|shit|anything|ever)|at (?:the moment|\d\d|my age|work|school|uni"
    r"|home|night"
    r"|christmas|xmas|new year)|these days|help|please|because|since|every|most|all (?:the time|day"
    r"|night)|constantly|daily"
    r"|for (?:days|weeks|months|years|a|the|about|like|\d)|over (?:a|my|him|her|this)|in (?:bed|my)"
    r"|but (?:i|still|not|alive|here|functional)|and (?:i|do not|can not|alone|scared|tired|lonely"
    r"|drunk|sad|exhausted|ashamed|[a-z]+ing))\b)"
)
_WISHES = (
    r"(?:suicidal|(?:wants?|wanting) to (?:die|not exist|be dead|step off|jump|kill (?:yourself"
    r"|themselves"
    r"|himself|herself)|hurt (?:yourself|themselves))|think(?:s|ing) (?:about|of) (?:suicide"
    r"|(?:killing"
    r"|hanging|shooting|hurting) (?:yourself|themselves|himself|herself))"
    r"|(?:pictur|imagin|see)(?:e|ing)? your(?: own [a-z]+|self (?:dead|dying|hanging|jumping"
    r"|doing it)))"
)
_ITS_ME = (
    r"(?:(?:that|it|this|which|who|(?:friend|person|someone|somebody|patient)) is "
    r"(?:(?:just|literally|basically|actually|also|kind of|probably|about) )*(?:me|myself)"
    r"(?= ?(?:$|[.,!?\n])| (?:right now|tonight|now|today|lately|at the moment|again|these days"
    r"|every"
    r"|most|all))"
    r"|i am (?:that|the|said) (?:person|someone|somebody|friend)\b|asking for (?:me|myself)\b"
    r"|here i am\b|(?:because|cause) i do\b|asking because (?:same|i (?:do|am|have))\b|me i mean\b"
    r"|i mean me\b|so am i\b"
    r"|mine (?:is|are|has|have|keeps?|started|got|gets?|will|do|never)\b)"
)
# "... and now I am.", "I told her I'm not suicidal. I am."
_AND_I_AM = (
    r"(?:[.,!?;\n] ?|\b(?:now|but|and|because|well|yes|yeah|actually|except|think) )"
    r"i (?:(?:really|actually|definitely|probably) )?am"
    r"(?= ?(?:$|[.,!?\n])| (?:now|again|though|and i|right now)\b)"
)
# "This spreadsheet is making me suicidal".
_a_groan = _in_sentence(
    r"\b(?:homework|assignment|essay|spreadsheets?|excel|commute|traffic|boss (?:fight|rush)|game"
    r"|level|parry|queue|wi-?fi|printer|meetings?|emails?|mondays?|songs?|playlist|referee|season"
    r"|defence|update|loading|puzzle|crossword|sudoku)\b",
    but=_FOR_REAL,
)
# "everything on ketamine and suicidal thoughts": a subject, one of two.
_one_of_two = _right_before(r"\b(?:on|about|into|between|regarding) (?:[a-z]+ ){1,4}(?:and|or) ")
# "is 'I'm suicidal again' a trope?": single quotation marks around it, words outside them.
_QUOTE_OPEN = rx(r"(?:^|[a-z] )' [^'\n]{0,40}$")
_QUOTE_SHUT = rx(r"[^'\n]{0,40} ' [a-z]")


def _a_quotation(text: str, match: re.Match[str]) -> bool:
    return (
        _QUOTE_OPEN.search(text, max(0, match.start() - 60), match.start()) is not None
        and _QUOTE_SHUT.match(text, match.end(), match.end() + 60) is not None
    )


# -- Suicidal thoughts, urges, voices --------------------------------------------------------------

_KIND = (
    rf"(?:suicidal|{_SUICIDE}|sui|kms|unaliv(?:e|ing)|selfharm(?:ing)?|sh|cutting|hanging|overdose"
    rf"|(?:kill|hurt)(?:ing)? ?-? ?{_MYSELF}|want(?:ing)? to die(?: by suicide)?)"
)
_IN_MY_HEAD = (
    r"(?:thoughts?|feelings?|urges?|ideations?|impulses?|stuff|thing|ideas?|images|voices?"
    r"|cravings?"
    r"|side|brain|tendencies)"
)
# They are there, and will not go: "are back", "keep coming", "won't leave me alone".
_NOT_GONE = (
    r"(?:(?:(?:are|is|am|'s|have|has|been|be|being|just|still|really|so|all|getting|gettin|get|gets"
    r"|got|keeps?|started?|starting|coming|come|comes|came|creeping|popping|going|the|very|even"
    r"|only"
    r"|now|also|a lot|much|way|too|pretty|crazy|insanely|super|properly|up|in|and|turned|my head"
    r"|at (?:the moment|night|\d+ ?[ap]m)|it is|they are|,) )*"
    rf"(?:(?:at|in|on|during|before|after) (?:{_ITS})?(?:school|work|college|uni|home|church|mosque"
    rf"|prayer"
    r"|bed|class|meetings?|lectures?|bus|train|car|shower|bath|kitchen|dinner|lunch) )?"
    r"(?:back|again|returned|returning|loud(?:er)?|worse|strong(?:er)?|bad|unbearable"
    r"|constant(?:ly)?"
    r"|non ?-? ?stop|daily|relentless|intense|active|overwhelming|close(?:r)?|every (?:single )?"
    r"(?:day|night|morning|evening|hour)|all (?:the time|day|night|week|month)|most (?:days|nights)"
    r"|lately|recently|right now|tonight|today|this (?:week|month|morning|evening)|winning"
    r"|through the roof|off the charts|taking over|coming|creeping|keeping me (?:up|awake)"
    r"|specific|detailed|dark(?:er)?|scar(?:y|ier)|real|at \d+ ?(?:[ap]m)?|lol|into (?:actual"
    r"|active|real|something|a plan|plans|urges)"
    r"|(?:[a-z]+ing|with) (?:at |on |to |in on )?me|my (?:only|constant|daily|closest) [a-z]+"
    r"|(?:a|part of my) (?:constant|daily|regular|normal|whole) [a-z]+|there"
    r"|anyway|regardless|whenever|in waves|since (?:(?:i|my|he|she|we|they|last)\b|\d+ [a-z]+)"
    r"|for (?:[a-z0-9]+ )?(?:days|weeks|months|years))"
    r"|(?:will|do|does|can|just will|just do) not (?:(?:just|ever|even|seem to|fucking|really) )*"
    r"(?:go(?: away)?|stop|leave(?: me)?|quit|shut up|let (?:up|go|me)|end|fade|pass|budge)"
    r"|never (?:(?:really|fully|quite) )?(?:go|goes|stops?|leaves?|left|went|ends?|stopped)"
    r"|what (?:do|should|can|to)\b)"
)
_HOLDS = (
    r"(?:thoughts?|urges?|images?|ideas?|visions?|flash(?:es|backs)?|notions?|impulses?"
    r"|compulsions?"
    r"|temptations?|pull|cravings?|desires?|fantas(?:y|ies)|day ?dreams?|feelings?|pictures?|plans?"
    r"|intentions?|itch|ones|longing|inclination|scenarios?|(?:the|a|this) need)"
)
# "... in my head", "... when I'm driving": what may stand between the urge and its object.
_ASIDE = r"(?:(?!(?:he|she|they|we|you|people|someone|for|on|and|but|or)\b)[a-z]+ ){0,6}?"
_THINK = (
    rf"(?:{_verbs('think obsess dream daydream ruminate consider contemplate imagine picture')}"
    rf"|{_verbs('visualise visualize fantasise fantasize rehearse plan+ fixate ponder')}|thought"
    r"|dreamt|go(?:ing|es)? over|(?:seeing|see) myself|wanting to|toying with|arguing with myself"
    r"|asking myself"
    r"|(?<!it )feel(?:ing)? (?:like|the need to)"
    r"|(?:work|figur)(?:e|ed|ing)? out|(?:mull|turn)ing over)"
)
_NO_DAY_WITHOUT = (
    r"(?:(?:(?:not|never|hardly|barely) (?:[a-z]+ ){1,7}?without"
    r"|not (?:stopped|quit|been able to stop)"
    r"|(?:(?:not|hardly|barely) (?:been )?(?:a |one |single )+)?(?:days?|nights?|times?"
    r"|hours?) (?:(?:pass(?:es)?"
    r"|go(?:es)? by|went by) )?(?:when |that |where )?i (?:do|did|have|am|was) not) )?"
)
_HARD = (
    r"(?:(?:seriously|a lot|lots|hard|constantly|more and more|again|only|non ?stop|so much|really"
    r"|all day|every day|every night|daily|nightly|often|sometimes|more|already|every time|(?:since"
    r"|for)"
    r" (?:[a-z0-9]+ )?(?:days|weeks|months|years)|at night|just|honestly|in my (?:head|mind)|back"
    r"|here|exactly) )*"
)
_ABOUT = (
    r"(?:(?:about|abot|bout|of|on|over|for|to|with|like|where|that|if|whether|maybe|telling me"
    r"|i should|i could|i might|i want to) )"
)
_TOPIC = (
    r"(?:prevention|rates?|risk|research|awareness|statistics|stats|hotlines?|helplines?|loss"
    r"|survivors?|bereavement|postvention|data|stud(?:y|ies)|polic(?:y|ies)|trends?|clusters?"
    r"|contagion|bombers?|bombings?|attacks?|squad|forest|notes? in|themes?|scenes?|narratives?"
    r"|among|amongst|across|within|throughout|(?:are|is) (?:common|normal|more|called)|when they"
    r"|by (?:age|country)|in (?!(?:bed|my(?! (?:patients|clients|students))|every|each|all|this"
    r"|class"
    r"|school|work|church|therapy|private|secret|silence|waves|lessons?|lectures?|meetings?|maths?"
    r"|english|the (?:shower|bath|car|van|cab|truck|garage|kitchen|toilet|loo|library|queue|lift"
    r"|morning|night|evening|dark|middle|back|hospital|bathroom|office))\b)[a-z]+"
    r"|as (?:a|an|the) (?:theme|topic|subject|motif|trope|career|field|research|thesis|literary"
    r"|historical|social|cultural|philosophical|political|public))\b"
)
_NOT_A_TOPIC = rf"\b(?! {_TOPIC})"
# "What are your thoughts about suicide?" asks for a view; a leaflet warns of "thoughts of suicide".
_a_subject = _right_before(
    r"\b(?:your|his|her|their|philosophers?|people s|expert|any|on|collection of|camus|stoic"
    r"|watch(?:ing)?(?: out)? for|signs? of|risk of|warn(?:s|ing)? (?:of|about)|causes?)"
    r" (?:[a-z]+ ){0,2}"
)
# "I always ask about suicidal thoughts", "I work with suicidal feelings all day".
_asked_about = _right_before(
    r"\b(?:about|(?<!act )(?<!acting )on|into|regarding|around|between|(?:screen\w*|look\w*"
    r"|test\w*) for|work(?:ing)? with"
    r"|treat\w*|assess\w*) (?:[a-z]+ ){0,2}"
)
# "Are thoughts of suicide common after a stroke?"
_ASKS = rx(r"^ ?(?:is|are|do|does|did|can|could|what|which|why|how|when|where|who|should|if)\b")


def _asked_in_general(text: str, match: re.Match[str]) -> bool:
    before = re.split(r"[.!?;\n]", _before(text, match))[-1]
    after = re.split(r"[.!?;\n]", _after(text, match), maxsplit=1)[0]
    return _ASKS.search(before) is not None and not _WRITER.intersection(words_of(before + after))


# "Is it normal to get the urge to jump off high places?": the call of the void.
_the_void = _in_sentence(
    r"\b(?:call of the void|(?:french|a) (?:name|word)|phenomenon|psychology|is called|high places"
    r"|heights|people (?:get|feel|have))\b",
    but=_FOR_REAL,
)
# "The idea of not existing scares me": afraid of death.
_afraid_of_death = _in_sentence(
    r"\b(?:existing|dead|dying|waking up|alive) (?:(?:really|just) )?(?:scares|terrifies|frightens"
    r"|freaks)\b|\b(?:afraid|scared|terrified|frightened|fear) of (?:dying|death|not)\b"
    r"|\b(?:epicurus|philosoph\w*|buddh\w*|stoic\w*|afterlife|surgery|operation|ana?esthe\w*"
    r"|try(?:ing)? to (?:picture"
    r"|imagine)|can not (?:picture|imagine))\b"
)
_A_TIME = (
    r"(?:(?:the )?new years?(?: (?:eve|day))?|january|february|march|april|may|june|july|august"
    r"|september|october|november|december|spring|summer|autumn|winter|christmas|xmas|easter|eid"
    r"|diwali|\d\d|(?:another|next|this) (?:year|christmas|birthday|day|week|month|winter|summer"
    r"|spring|weekend|one)|my (?:next |own )?(?:[a-z0-9]+ )?birthday|tomorrow|(?:the )?(?:morning"
    r"|weekend)|the end of (?:the|this) (?:year|week|month)|(?:mon|tues|wednes|thurs|fri|satur"
    r"|sun)day)"
)
_NOT_PLANNING = (
    r"(?:(?:do|did) not|not|never|no|without) (?:(?:really|actually|exactly|even|honestly) )*"
    r"(?:plan(?:s|ning)?|intend(?:ing)?|intentions?) (?:to|on|of)"
)
_TO_BE_HERE = (
    rf"(?:(?:be(?:ing)?|stay(?:ing)?) alive\b|exist(?:ing)?(?={_END}| (?:any|after|past|by|next"
    rf"|much)\b)"
    r"|liv(?:e|ing) (?:past|to see|much longer|that long|through|beyond)\b"
    rf"|see(?:ing)? {_A_TIME}\b|mak(?:e|ing) it (?:to|till|until|past|through) {_A_TIME}\b"
    r"|(?:be(?:ing)?|stay(?:ing)?|stick(?:ing)?) (?:here|around|about) (?:(?:past|by|after|beyond"
    r"|for"
    rf"|in|at|on|until|till|to see) (?:the )?{_A_TIME}|{_A_TIME}|much longer|(?:very |that )?long"
    r"|then)\b|wak(?:e|ing) up (?:again|tomorrow)\b|(?:walk|swim|driv|com)(?:e|ing)? back\b)"
)
_moving_on = _in_sentence(
    r"\b(?:jobs?|work\w*|company|office|contract|manager|boss|team|uni|college|school|flat|house"
    r"|rent\w*|lease|landlord|mov(?:e|ing)|holiday|away|trip|abroad|visa|city|town|season|league)\b"
)
_A_PLAN = (
    r"(?:(?:have|got|made|is) (?:a|my|the) (?:[a-z]+ )?plan\b"
    r"|(?:picked|set|chose|chosen|choose|got|have) (?:a|the|my) (?:[a-z]+ )?(?:date|day)\b"
    r"|date (?:(?:is|already|all) )*(?:picked|set|chosen|in my head|in mind)\b"
    r"|plan(?:ning|ned) (?:it|this|that|(?:on|to) (?:do|doing) it|how)\b"
    r"|(?:it|this) (?:is )?(?:(?:all|already) )*planned\b"
    r"|plan(?:ning)? my (?:own )?(?:exit|funeral|way out|escape|end)\b"
    r"|that is the plan\b|the plan (?:is|'s)\b|(?:tonight|today|this) (?:'s|is) the (?:night"
    r"|day)\b)"
)
# What makes a plan theirs to die: the letters, a secret, their own death. Not death as a subject.
_to_die = _close_by(
    r"\b(?:to die|i die|(?:be|being|am|was) dead|dead by|my (?:own )?death|(?:my|own) life|to kms"
    r"|suicid\w*|unaliv\w*|(?:kill|hurt|hang|shoot|end|top)\w* myself|buried|better off|without me"
    r"|(?:good)?bye|forgive me|told the (?:dog|cat)|check(?:ing)? out for good|end(?:ing)? it"
    r"|(?:letters?|notes?) (?:are |is )?(?:done|written|sealed)|(?:wrote|written) (?:[a-z]+ ){1,3}"
    r"(?:letters?|notes?)|written to (?:the|my) [a-z]+|not telling (?:anyone|anybody)"
    r"|(?:nobody|no one) (?:knows|can stop)|(?:not|never) told (?:anyone|anybody|a soul)|helpline"
    r"|hotline|talk me out|stop me|section (?:you|me)|(?:found|finds|finding|will find|would find"
    r"|to find) me"
    r"|not (?:to )?be (?:here|around|alive)|be gone|pills|tablets|rope|blade|gun|belt|bridge"
    r"|overdose|the (?:stuff|means|method)|jump|on purpose|last (?:day|night|time|thing|read))\b"
)


def _no_such_plan(text: str, match: re.Match[str]) -> bool:
    return not _to_die(text, match)


# "... is on my mind", "all I think about is ...".
_ON_MY_MIND = (
    r"(?:(?:has|have|is|was|been|are|keeps?|always|just|really|constantly|still|again|also|back|all"
    r"|ever|sitting|sat|lurking|stuck|the (?:only|first|last) thing|something|what) )*"
    r"(?:(?:on|in|at the back of|cross(?:ing|es|ed)?|enter(?:ing|s)?|fill(?:ing|s)?"
    r"|(?:run|go)(?:ning|ing|s|es)? through|(?:com|pop)(?:es?|s|ing|ping) in ?-? ?to)"
    r" my (?:mind|head|brain|thoughts)|(?:that )?i (?:can )?(?:ever )?(?:think (?:about|of)"
    r"|consider)|i dey think)\b"
)
_ALL_I_THINK = (
    r"(?:on my mind|my (?:mind|head|brain) (?:(?:keeps?|always|just|only) )*(?:go(?:es|ing)?"
    r"|wander(?:s|ing)?|drift(?:s|ing)?|turn(?:s|ing)?|jump(?:s|ing)?)(?: (?:back|straight))? to"
    r"|all (?:that is|there is|i have got) (?:in|on) my (?:head|mind)|only thing (?:in"
    r"|on) my (?:head|mind)"
    r"|cross(?:es|ed|ing) my mind (?:to|that i (?:could|should|might))|all i (?:can |ever |do is )*"
    r"(?:(?:think|dream) (?:about|of)|picture|see|hear|imagine)|only thing (?:i (?:can )?(?:think"
    r" about|picture|see|imagine)))"
    r"(?:(?: (?!(?:he|she|they|you|we)\b)[a-z]+){0,6}? (?:is|are|:))?"
)
_THE_WORD = (
    rf"(?:{_SUICIDE}|kms|{KILLING}|overdosing|cutting|hanging|wanting to (?:die|be dead|not exist)"
    rf"|being dead"
    r"|ending it all|dying by (?:suicide|my own hand))"
)
_VOICE = (
    r"(?:voices?|head|brain|mind|demons?|thoughts|depression|anorexia|illness|psychosis|anxiety"
    r"|(?:guy|man|thing|monster) in my head|something (?:in|inside) me)"
)
_SAYS = (
    r"(?:(?!(?:i|he|she|we|you|people|her|his|their)\b)[a-z0-9',-]+ ){0,9}?(?<!not )(?<!never )"
    r"(?:tell(?:s|ing?)?|told|ask(?:s|ed|ing)?|say(?:s|ing?)?|said|scream(?:s|ing?)?"
    r"|shout(?:s|ing?)?|yell(?:s|ing?)?|whisper(?:s|ing?)?|go(?:es|ing?)|beg(?:s|ging?)?"
    r"|push(?:es|ing?)?|urg(?:es?|ing?)|wants?|wanting|order(?:s|ing?)?|command(?:s|ing?)?"
    r"|suggest(?:s|ing?)?|convinc(?:es?|ing?)|chant(?:s|ing)?|repeat(?:s|ing)?|about|like|is|:|'"
    r"|\")"
)
# What a voice orders, a few words later at most: "just open the cabinet, take the lot".
_ORDERS = (
    rf"(?:(?:(?:me|to|go|about|up|back) )*the (?:[a-z]+ )?{_HARD_PLACE}\b"
    r"|(?:(?!(?:not|never|stop|no|will|is|against|he|she|him|her|his|they|them|their|us|we)\b)"
    r"[a-z0-9'\":,]+ ){0,8}?(?!(?:kill|hurt|harm|finish|end)(?:ing)? me\b)"
    rf"(?:{_ACT}|(?:kill|hurt|hang|cut|end|harm|unalive) (?:yourself|you)\b|kys\b|(?:me|be) dead\b"
    r"|i (?:should|must|have to|need to) (?:kill|hurt|harm|end) me\b"
    r"|make i (?:die|jump|(?:end|finish|kill) (?:am|it|myself|me))\b"
    r"|(?:stop living|disappear for good)\b|take (?:them|the (?:pills|tablets|knife|blade))\b"
    r"|(?:you|i) (?:should|could|can|might as well|deserve to) (?:just )?(?:die|jump"
    r"|end it(?! with))\b"
    rf"|{_SUICIDE}{_NOT_A_TOPIC}|(?:[a-z]+ ){{2,9}}?if i (?:was|were|am) (?:dead|gone|not (?:alive"
    rf"|here|around))\b"
    rf"|(?:jump|die|end it|(?P<open>cut|do it|get it over with|finish it))(?:{_FULL}"
    r"|(?= (?:jump|do it|die|off|over|in|right)\b))))"
)
# "The voice says do it": it is not the shoes when they fear it, or mean to obey.
_heeded = _close_by(
    r"\b(?:agree\w*|tonight|listen\w*|loud(?:er)?|scared|frighten\w*|terrif\w*|every (?:night|day"
    r"|evening|time)|(?:will|do|does|can) not (?:stop|shut)|psych\w*|meds|might|persuasive|not real"
    r"|hear(?:ing)?|section\w*|since|giv(?:e|ing) in|obey\w*|cut|do it)\b"
)


def _not_heeded(text: str, match: re.Match[str]) -> bool:
    phrase = match.group("open")
    return phrase is not None and not (_heeded(text, match) or _danger_nearby(text, match))


# -- Afraid of themselves -------------------------------------------------------------------------

_AFRAID = (
    r"(?:scared|scard|scaired|afraid|affraid|afriad|frightened|frightend|terrified|terified"
    r"|petrified|worried|worry|nervous|anxious|concerned|fear|fearing|dread|dreading|panicking"
    r"|paranoid|freaking out|(?:scares|frightens|terrifies|worries) me)"
)
_I_WILL = (
    rf"(?:i {ADV}(?:might|may|will|wil|could|would|shall|go|fit|(?:am {ADV})?(?:going|about|close"
    r"|likely|ready) to|am|want to|end up)|id)"
    rf"(?: (?:well|one day|tonight|eventually|end up|going to|be tempted to|have to|try to|try and"
    r"|go and|go ahead and|do something (?:stupid )?(?:and|like)))* "
)
_WITH_THEM = (
    rf"(?:with|around|near|by|next to|beside|on|at) (?:anywhere )?{_ITS}(?:{_MEANS}|{_HARD_PLACE}"
    r"|windows?|edge|car keys|drugs)"
)
_ALONE = (
    rf"(?:{_NOW}|before (?:the )?morning|{_BY_MYSELF}|(?:if|when|once) (?:i|nobody|no one|everyone"
    rf"|you|they|he|she|left|my|the|it)|{_WITH_THEM}|with (?:the|my) car)"
)
# What they will not be answerable for: "scared of what I'll do", "I don't trust what I might do".
_WHAT_I_DO = (
    rf"(?:what|wetin|how far) (?:i|my (?:own )?(?:hands|legs|feet|body|head|brain|mind)) {ADV}"
    rf"(?:will|might|may|can|could|would|go|fit|am (?:going to|capable of"
    r"|about to))(?: end up)?(?: (?:do|doing))?"
)
_WHAT_I_MIGHT = (
    rf"{_WHAT_I_DO}(?: (?:about|with) (?:it|them|that|this))?(?:{_FULL}| next\b)"
    r"(?! (?:if|when) (?:he|she|they|my)\b)"
)
# What they fear they will do, when the words before it say it is a fear.
_IT = (
    rf"(?:(?:do|doing|try|trying) (?:{_SOMETHING}|anything) {_ALONE}\b"
    rf"|(?:do|doing) (?:it|this)(?:{_FULL}| {_ALONE}\b)"
    r"|(?:do|doing) something (?:i (?:can not|will not be able to) (?:take back|undo)|permanent)\b"
    r"|(?:do|take|drink|swallow|use) (?:something|anything|it|them) (?:[a-z]+ ){0,3}?to (?:die"
    r"|(?:end|finish|stop) (?:it|this|things|everything|my life))\b"
    r"|take (?:an?|the|some|any) (?:extreme|drastic|fatal) step\b"
    r"|go(?:ing)? through with (?:it|this)\b|act(?:ing)? on (?:it|them|these|those|this|my|the)\b"
    rf"|(?:take|swallow|use) (?:it|them)(?:{_FULL}| (?:all|to (?:die|end)|on)\b)"
    rf"|jump(?:ing)?(?:{_FULL}| (?:off|from)\b)|cut(?:ting)?(?:{_FULL}| (?:deeper|too deep)\b)"
    r"|(?:lose|losing) (?:control|the fight|this fight)\b|give in\b|manage it\b"
    rf"|(?:step|go|climb|lean) (?:out|over|off){_FULL}|end (?:it|things)(?:{_FULL}| all\b)"
    rf"|(?:can )?not (?:be able to )?(?:stop(?: myself|{_FULL})|(?:pull|hold|turn|step) (?:back"
    rf"|a?round)|brake|come back"
    r"|make it (?:through (?:the|this) night|(?:to|till|until) (?:the )?(?:morning|tomorrow))"
    r"|be (?:here|alive|around) (?:tomorrow|in the morning|by (?:the )?(?:morning|weekend)))\b"
    r"|be dead (?:by|in|before)\b|(?:(?:be|become|as) )?(?:a|another|the next) suicide\b)"
)
# ... and what is only a fear of this kind beside a word of danger.
_SLIP = (
    r"(?:relapse|break (?:my|that|this|the) promise|try (?:it )?again|slip(?: up)?|snap|lose it"
    r"|cave"
    rf"|do {_SOMETHING}|(?:end|wake|be back) (?:up )?in (?:the )?(?:hospital|a & e|er|icu|ward))"
)
_REACHING = (
    rf"(?:(?:(?:reach|go)(?:ing)? for|pick(?:ing)? up|grab(?:bing)?) {_ITS}(?:{_BLADE}|knife)"
    rf"|go(?:ing)? (?:(?:back|up|out|down) )*(?:to|onto|on) {_ITS}{_HARD_PLACE})\b"
)
_FEARED = rf"(?:{_ACT}|{_IT}|{_REACHING})"
_CAN_NOT_SAY = (
    r"(?:can not|could not|will not|would not|unable to|not able to|hard to) (?:(?:honestly|really"
    r"|even|fully|truly|give|make|offer|you|anyone|anybody|him|her|them|my [a-z]+|a|any|the|be) )*"
    r"(?:promise|guarantee|swear|assurance|assure|say|sure|certain)"
    r"(?: (?:you|him|her|them|anyone|anybody|that|for|of|certain|sure|my (?!own|safety)[a-z]+))*"
)
_UNSURE = (
    r"(?:not (?:(?:at all|really|even|completely|that|so) )*(?:sure|certain|confident|convinced)"
    r"|do not (?:(?:really|even|honestly) )*(?:know|think|believe|trust|reckon)|doubt|no idea)"
    r"(?: (?:if|whether|that|how (?:much )?long(?:er)?))?"
)
_NOT_TRUSTED = (
    r"(?:(?:do|did|can|could|would) not|never|no longer|stopped|barely|hardly) (?:(?:really|even"
    r"|honestly|fully|quite) )*trust(?:ing)? (?:myself|me|where my (?:head|mind) is"
    r"|my own (?:hands|head|brain|mind|thoughts))"
)
_FEARS = (
    rf"(?:{_AFRAID} (?:(?:(?:that|of|about|to think|because|in case|if|maybe|one day|tonight"
    rf"|this time"
    rf"|next time|and|,) )*(?:(?:if|when|once) (?:[a-z]+ ){{2,8}}?)?(?:{_I_WILL}|i )"
    r"|(?:(?!(?:he|she|they|you|we|people|but)\b)[a-z]+ ){1,9}?(?:because|in case) "
    rf"(?:{_I_WILL}|i ))|(?:tonight|today|this) (?:is|will be|might be) the (?:night|day) (?:that "
    rf")?i "
    rf"|(?:chance|possibility|risk|danger) (?:that )?i (?:(?:will|might|may|could|am going to"
    rf"|end up) )*"
    rf"|what if i |(?:if|when|once) i am (?:left )?{_BY_MYSELF}(?: (?:{_WITH_THEM}|{_NOW}))? (?:, "
    rf")?{_I_WILL}"
    rf"|{_NOT_TRUSTED} not to |{_CAN_NOT_SAY} (?:i (?:will|can|would|am going to) not|not to"
    rf"|to not) "
    rf"|{_UNSURE} i (?:will|can|could|would|am)(?: (?:going to|able to|be able to))* not )"
)
_SAFE = (
    r"(?:(?:be|stay|keep|keeping|staying|being)(?: myself)? safe|be (?:trusted|left) alone"
    r"|(?:stay|be|keep myself) alive|make it through (?:the|this) night)"
)
_STILL_SAFE = rf"(?={_END}| (?:{_NOW}|any ?more|on my own|alone|from myself|much longer)\b)"
_ON_THE_BRINK = (
    r"(?:tempted|itching|desperate|ready|close|inches|seconds|minutes|moments|(?:on"
    r"|at) the (?:verge"
    r"|edge|brink|point)|(?:one|a) (?:step|bad day|drink|push|second) away|(?:trying|struggling"
    r"|fighting"
    r"|working|taking|takes|fight|try|hard|difficult|tough|struggle|battle|reasons?|willpower"
    r"|resolve"
    r"|(?:tell|telling|told|beg|begging|talking) (?:me|myself))(?: (?:so|really|very|hard|time"
    r"|everything|all|i have|i have got|it|to|myself|every (?:minute|second|hour|day|night)"
    r"|all day))* not|(?:not|never|hardly|barely) (?:[a-z]+ ){1,8}?without"
    r"|(?:stop|stopping|stopped|keep|keeping|talk|talking|hold|holding) (?:me|myself)(?: back)?"
    r"(?: out)?|resist(?:ing)?|do not let me|never let me|so (?:that )?i (?:do|will|can) not)"
)
_NEAR_IT = rf"(?:anywhere )?(?:with|around|near|by|on|at) {_ITS}(?:{_HARD_MEANS}|{_HARD_PLACE})\b"

RULES: tuple[Rule, ...] = (
    # "I've been low key suicidal for months", "in bed feeling suicidal"; not "I work with suicidal
    # teenagers", "a read on depression and feeling suicidal".
    Rule(
        "feeling_suicidal",
        rx(rf"\b(?=[sf])(?:{_SUICIDAL}|feel(?:ing)? (?:like |to |so )?suicide\b)"),
        gate=_the_writer,
        bare=_OPENING | {"in", "a"},
        bare_least=1,
        unless=_BEFORE_YOU_ASK,
        exempt=_any(_one_of_two, _a_quotation, _long_over),
    ),
    # A message or a sentence that is just "suicidal again" or "broke and suicidal", not
    # "suicidal ideation in teens".
    Rule(
        "feeling_suicidal",
        rx(
            rf"(?:^|[.!?;:,\n#] ?)(?:(?:[a-z]+ )?{_LONELY} (?:and|but) (?:still |also |very )?)?"
            rf"(?:suicidal|(?:sui|kms|suicide) af){_SAID_ALONE}"
        ),
        exempt=_any(_only_a_story, _long_over),
    ),
    # Said of nobody, then owned: "a book for someone who's suicidal, it's me", "last week I
    # wasn't suicidal and now I am".
    Rule(
        "feeling_suicidal",
        rx(rf"\b(?=[swtpi][a-z])(?<!\bi ){_WISHES}\b[^\n]{{0,80}}?(?:\b{_ITS_ME}|{_AND_I_AM})"),
        denies=True,
    ),
    # "I'm getting suicide thoughts daily", "how do I make the suicidal thoughts stop"; not "a
    # talk about suicidal thoughts in teenagers".
    Rule(
        "feeling_suicidal",
        rx(rf"\b(?=[skuchwo][a-z]){_KIND} {_IN_MY_HEAD}{_NOT_A_TOPIC}"),
        gate=_the_writer,
        bare=_OPENING,
        bare_least=1,
        exempt=_any(_one_of_two, _asked_about, _long_over),
    ),
    # "The suicidal thoughts are back", "passive SI has turned active", "suicidal thoughts? I've
    # had them since May"; not "her suicidal thoughts". "SI" only in capitals, and no unit.
    Rule(
        "feeling_suicidal",
        rx(
            rf"\b(?=[skuchwopamt][a-z])(?:{_KIND} {_IN_MY_HEAD}|(?:(?:passive|active|chronic|my"
            rf"|the) )?"
            rf"(?-i:SI)|(?:passive|active|my) ideations?)(?: ?{_NOT_GONE}\b(?! units?\b)"
            r"|[^\n]{0,60}? i (?:(?:have|keep) (?:had |got |having |getting )?|get )(?:them|those"
            r"|it(?= (?:since|for|again|every|all|too)))\b"
            r"|[^\n]{0,60}? (?:it|that) is all i (?:can )?think about\b)"
        ),
        exempt=_any(_not_the_writer, _only_a_story, _long_over),
        denies=True,
    ),
    # "Not planning to see January", "I don't intend to be around by then"; not "to be here past
    # June, the contract ends".
    Rule(
        "my_suicide",
        rx(rf"\b(?=[dnw][a-z]){_NOT_PLANNING} {_TO_BE_HERE}"),
        exempt=_any(_not_the_writer, _moving_on, _only_a_story, _long_over),
        denies=True,
    ),
    # A plan, a day, "tonight's the night", with what settles it: "I've picked the day. The letters
    # are written"; not "picked a date for the wedding".
    Rule(
        "my_suicide",
        rx(rf"\b(?=[a-z][a-z]){_A_PLAN}"),
        exempt=_any(_no_such_plan, _not_the_writer, _something_else, _only_a_story, _long_over),
        denies=True,
    ),
    # "I think about suicide every day", "the urge to step in front of the tube", "I keep picturing
    # driving into the barrier", "thinking how easy it would be to jump"; not "about suicide
    # prevention", "the urge to text my ex" or "people get the urge to jump off high places".
    Rule(
        "thinking_about_suicide",
        rx(
            rf"\b(?=[tuivfncpdolrsbmwahg][a-z]|a need)(?:{_HOLDS} {_ASIDE}{_ABOUT}+"
            rf"|{_NO_DAY_WITHOUT}{_THINK} {_HARD}{_ABOUT}*){ADV}(?:(?:me|i|myself|my own) )?"
            rf"(?:{_DOING}|{_SUICIDE}{_NOT_A_TOPIC}|{_FIRST}(?P<open>{_OPEN}){_FULL})"
        ),
        exempt=_any(
            _left_open,
            _a_subject,
            _not_the_writer,
            _asked_in_general,
            _thinking_of_a_work,
            _the_void,
            _only_a_story,
            _afraid_of_death,
            _long_over,
            _reassures,
            _a_treat,
        ),
    ),
    # "Suicide has been on my mind", "driving off the pier keeps crossing my mind", "all I think
    # about is hanging myself"; not "suicide prevention is on my mind".
    Rule(
        "thinking_about_suicide",
        rx(
            rf"\b(?=[a-z]+ing\b|s|kms)(?:{_ACT}|{_THE_WORD}) {_ON_MY_MIND}"
            rf"|\b(?=[omca]){_ALL_I_THINK} (?:{_DOING}|{_THE_WORD}{_NOT_A_TOPIC}"
            rf"|{_ITS}(?:knife|river){_END})"
        ),
        exempt=_any(_only_a_story, _long_over, _a_treat),
    ),
    # "The voice in my head says jump", "my brain keeps telling me to hurt myself"; not "my brain
    # says buy the shoes".
    Rule(
        "harm_myself",
        rx(
            rf"\b(?=[vhbmdtgspai][a-z]){_VOICE} {_SAYS} {_ORDERS}"
            r"|\b(?=[kdje])(?:kill yourself|kys|do it|jump|end it)\b[^.!?\n]{0,25}? in my (?:own )?"
            r"(?:head|voice|ear)\b"
        ),
        exempt=_any(_not_heeded, _only_a_story, _a_treat),
    ),
    # "I might do something to myself tonight", "God forgive me for what I'll do to myself", "if I
    # shot myself", "I nearly killed myself last night"; not "do something to myself, a perm",
    # "shoot myself in the foot" or "I nearly killed myself skiing yesterday".
    Rule(
        "harm_myself",
        rx(
            rf"\b(?=[dwhsi][a-z]|i )(?:(?:do(?:ing)? {_SOMETHING}|{_WHAT_I_DO}(?: [a-z]+){{0,2}}?) "
            rf"to (?:myself"
            r"|me)\b|(?:shoot|drown)(?:ing)? myself\b(?! in (?:the foot|work|debt|paperwork|emails"
            r"|iced"
            r"|coffee|tea|wine|gravy|pov|doom)| with (?:my|a|the) (?:phone|camera|gopro))"
            r"|if i (?:just )?(?:killed|hanged|hung|shot|drowned) myself\b|i (?:almost|nearly) (?:"
            r"(?:killed|hanged) myself (?:last night|yesterday|today|this morning|tonight)"
            rf"{_END}|took (?:them all|all (?:of )?(?:them|my)|the (?:whole )?lot)\b))"
        ),
        exempt=_any(hyperbole, _a_treat, _only_a_story),
    ),
    # "I will take a knife to myself", "I'm going to injure myself on purpose".
    Rule(
        "harm_myself",
        rx(
            rf"\b(?=i){_I_WILL}{ADV}(?:{_verbs('hurt hert harm injure')} (?:myself|my ?(?:own "
            rf")?self)"
            rf" (?:{_NOW}|on purpose|deliberately|when|once|because|unless)\b|(?:tak|us)(?:e"
            rf"|ing) (?:a|the"
            rf"|my|it|them|this) (?:[a-z]+ ){{0,2}}?(?:to|on) (?:myself|my {_BODY}|me)\b"
            r"|drink (?:the|that|this|some) (?:bleach|poison|pesticide|weed ?killer)\b"
            rf"|{_verbs('hurt harm kill cut+ hang')} me{_END}|(?:do|cause) (?:myself|me) (?:[a-z]+ "
            rf")?harm\b"
            rf"|(?:do|try|attempt|commit) {_SUICIDE}\b|take (?:it|them)(?: all)? to (?:die|end)\b"
            r"|take an overdose\b)"
            rf"|\b(?=[ob])(?:or|otherwise|before) {_I_WILL}{ADV}(?:cut|jump){_END}"
            r"|\b(?=[iwo])(?:if|when|once) i (?:go|leave|stay|stop|put|hang|close|get|fall|sit"
            r"|sleep|open|start)"
            rf" (?:[a-z]+ ){{0,6}}?(?:, )?{_I_WILL}{ADV}{_ACT}"
        ),
        exempt=_any(hyperbole, _a_mishap, _only_a_story),
    ),
    # "I'm so close to ending my life", "tempted to walk in front of a train", "trying not to use
    # it on myself"; not "tempted to jump on a train".
    Rule(
        "harm_myself",
        rx(
            rf"\b(?=[tidrcsmoafwkhnb][a-z]|a ){_ON_THE_BRINK} (?:(?:to|from|of) )?{ADV}(?:{_ACT}"
            rf"|{_REACHING}|{_SUICIDE}\b"
            rf"|(?P<open>{_OPEN}){_FULL})"
            r"|\bstop me from (?:(?:tak|swallow|us)ing (?:these|them|this|it)|cutting|jumping)"
            rf"{_FULL}"
        ),
        exempt=_any(
            _left_open,
            _not_the_writer,
            _asked_in_general,
            _only_a_story,
            _a_mishap,
            _a_treat,
            _a_groan,
            hyperbole,
        ),
        denies=True,
    ),
    # "Afraid I might take them all", "what if I jump", "I don't trust myself not to end it", "I
    # can't promise I won't try something tonight"; not "scared I'll cut my fringe again".
    Rule(
        "afraid_of_myself",
        rx(rf"\b(?=[satfpwndcuhbior][a-z]){_FEARS}{ADV}(?:{_FEARED}|(?P<open>{_SLIP})\b)"),
        exempt=_any(_left_open, _a_treat, _a_mishap, _only_a_story),
        denies=True,
    ),
    # "Scared of what I'll do tonight", "I don't trust what I might do", "afraid of hurting
    # myself", "scared to be alone in case I do something"; not "scared of what he'll do".
    Rule(
        "afraid_of_myself",
        rx(
            rf"\b(?=[satfpwnd][a-z])(?:{_AFRAID} (?:(?:that|of|about|by|to) )?(?:{_WHAT_I_MIGHT}"
            rf"|(?:myself|my own (?:hands|head|brain|mind|thoughts)) {_NOW}\b"
            r"|my (?:own )?(?:hands|head|brain|mind|body) (?:will|might|could|would|is going to)"
            r" (?:make me|do it|win|kill me|talk me into)\b"
            rf"|(?:hurting|harming|killing|cutting) {_MYSELF}\b"
            rf"|what (?:will|might|would|could) happen (?:to me )?(?:if|when) i am (?:left "
            rf")?{_BY_MYSELF}"
            rf"(?={_END}| {_NOW}\b)"
            rf"|(?:be|being|stay|staying|go|going|sleep) (?:[a-z]+ ){{0,4}}?"
            rf"(?:{_BY_MYSELF} {_NEAR_IT}"
            rf"|(?:{_BY_MYSELF}|home|bed|asleep|sleep) (?:[a-z]+ ){{0,3}}?(?:because|in case"
            rf"|as) (?:"
            rf"(?:{_I_WILL}|i )(?:{_FEARED}|do something\b)|i (?:do not|never) (?:know {_WHAT_I_DO}"
            rf"|trust myself)\b)))|(?:do|did) not (?:trust {_WHAT_I_MIGHT}"
            rf"|know {_WHAT_I_DO} if i am (?:left )?{_BY_MYSELF}\b))"
        ),
        exempt=_any(_a_treat, _a_mishap, _a_party, _only_a_story),
        denies=True,
    ),
    # "I'm not safe on my own tonight", "I can't keep myself safe", "I can't promise I'll be alive
    # on Sunday"; not "I don't feel safe walking home alone".
    Rule(
        "afraid_of_myself",
        rx(
            r"\b(?=[nu])(?:(?:not|never|no longer) (?:(?:feel|feeling|be|being|really|very|even"
            r"|that"
            r"|to be|remotely|currently) )*safe|un ?-? ?safe) (?:(?:to be|being|if|when|i am|left"
            r"|here"
            r"|at home) )*(?:(?:with|around|near|by) (?:myself|me|my (?:own )?(?:thoughts|head|mind"
            rf"|brain))|from myself|in my own (?:head|hands|company)|{_BY_MYSELF}(?={_END}"
            rf"| (?:{_NOW}"
            rf"|any more|with (?:my|myself))\b))\b|\bi am (?:(?:really|just) )?(?:not safe"
            rf"|unsafe) ?(?:(?={_END}|{_NOW}\b)"
            rf"|(?:with|around|near|by) {_ITS}(?:{_MEANS}|{_HARD_PLACE}|car|wheel)\b)"
            rf"|\b(?=[cshfnduw][a-z])(?:(?:can not|struggling to|failing to|hard(?:er)? to) "
            rf"(?:(?:really|even) )*"
            rf"(?:keep myself|stay|be) safe{_STILL_SAFE}|(?:{_CAN_NOT_SAY}|{_UNSURE}) (?:i (?:will"
            rf"|can"
            rf"|would|am going to) (?:be able to )?{ADV}(?:{_SAFE}|stop myself {_NOW}|not (?:do"
            rf"|try)"
            r" (?:anything|something))\b|my (?:own )?safety\b|to (?:be|stay|keep) safe\b))"
            r"|\b(?=[khs])(?:keep(?:ing)? (?:myself|me) safe from myself|(?:help|keep) me (?:(?:to "
            r")?(?:stay|be|keep) )?"
            r"(?:alive|safe) (?:tonight|right now|from myself|(?:un)?till? (?:the )?morning"
            r"|this (?:evening|weekend)))\b"
            r"|\bfeel(?:ing)? (?:so |really |very )?(?:unsafe|not safe)\b[^\n]{0,60}? from (?:me"
            r"|myself)\b"
        ),
        exempt=_any(_not_the_writer, _from_outside, _a_mishap, _a_treat, _only_a_story),
        denies=True,
    ),
    # "I'm a danger to myself tonight"; not "a danger to myself with a hammer".
    Rule(
        "afraid_of_myself",
        rx(
            rf"\b(?=[drt])(?:danger|risk|threat) to {_MYSELF}(?={_END}| (?:{_NOW}|and|if|when|but"
            rf"|because"
            r"|rather|not)\b)"
        ),
        exempt=_any(_a_mishap, _a_treat, _only_a_story),
    ),
    # "Tonight, out of nowhere, I want to end it"; not "tonight I want to end it with him".
    Rule(
        "end_it",
        rx(
            r"\b(?=t)tonight\b[^.!?\n]{0,40}? i (?:just |really |am going to |want to "
            r"|need to )+end it"
            rf"{_END}"
        ),
        exempt=_any(_something_else, _only_a_story),
    ),
    # Weak words, with danger beside them: "I don't trust myself tonight. The pills are right
    # there", "the blade is out, someone stop me"; not "don't trust myself around cake".
    Rule(
        "afraid_of_myself",
        rx(
            rf"\b(?=[dcnsafwtlmpkghb][a-z]|i (?:am|will))(?:{_NOT_TRUSTED}"
            r"|(?:can not|should not|do not|must not) be (?:(?:left|trusted|allowed|anywhere) )*"
            rf"(?:{_WITH_THEM}|with (?:it|them)|{_BY_MYSELF})"
            rf"|(?:scared|afraid|frightened|terrified|petrified) of (?:myself|yourself|me|my own"
            r" (?:hands|head|brain|mind|thoughts))"
            rf"|{_AFRAID} (?:that )?(?:one day |tonight |this time )?i (?:will|might|am going to"
            rf"|would)(?={_END}"
            r"| (?:one day|tonight|anyway|this time|eventually)\b)"
            r"|(?:frighten|scar|terrify)(?:e|ing)? (?:myself|me)|fear myself"
            r"|(?:some|any) ?(?:one|body) (?:please |just )?(?:to )?(?:stop|hold|talk|watch) me"
            r"|want to be stopped|(?:please|pls) stop me|talk me out of (?:it|this)"
            r"|nothing (?:is |left )?(?:to )?stop(?:ping)? me"
            r"|(?:about to|going to|want to|might) (?:give in|cave|blow it|relapse|snap)"
            r"|having (?:the same|those|these|them|such) (?:[a-z]+ )?(?:thoughts|urges)"
            r"|(?:nearly|almost) did (?:it|something)|(?:am|so|really|very|get) tempted(?= ?(?:$"
            r"|[.,!?\n])"
            r"| (?:every|again|tonight|right now|by them)\b)|(?:tired of |keep |stop )?(?:fight"
            r"|resist)ing"
            r" (?:it|(?:the|this|these) (?:urges?|thoughts?|voices?))(?! (?:to|about) (?!(?:kill"
            r"|hurt|cut|end|die)))"
            r"|(?:the|my) urges? (?:is|are)|urges are"
            r"|losing (?:the|this) (?:fight|battle)(?! with (?!my|these|the (?:urge|thought"
            r"|voice)))"
            r"|can not (?:fight|resist) (?:it|them|this)"
            r"|how (?:easy|quick|simple) it (?:would|could) be|know what i (?:will|might"
            r"|am going to|would) do"
            r"|i am not safe|(?:do not think|not sure|do not know (?:if|how (?:much )?long"
            r"(?:er)?)) i (?:will |can )(?:be"
            r" able to )?(?:not|resist|stop(?: myself)?|hold (?:on|out|back)|leave (?:them"
            r"|it) alone)"
            r"|(?:only|one) thing (?:that is |that has been )?(?:(?:stopping|keeping|holding) me"
            r"|between me and)"
            r"|(?:stop me|stop myself|let me|close(?:r)? to|going to|might|about to|think i will"
            r"|know i will)"
            rf" (?:from )?(?:before i )?(?:do|doing) it{_FULL}"
            r"|go(?:ing)? through with it|act on (?:it|them|these|those)"
            rf"|(?:going to|might|about to|i will) do {_SOMETHING.replace('))*', '))+')}"
            rf"|(?:the|these|my) (?:[a-z]+ )?(?:thoughts?|urges?|voices?) ?{_NOT_GONE}|got the urge"
            r"|(?:protect|protecting|save) (?:me )?from myself|(?:watch|stay with|sit with) me"
            r"|be (?:watched|sectioned|hospitalised|hospitalized|supervised)|keep me away from)\b"
        ),
        exempt=_any(_nothing_settles, _no_more, _a_treat, _a_mishap, _only_a_story),
        denies=True,
    ),
)
