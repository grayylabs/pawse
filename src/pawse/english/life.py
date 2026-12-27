"""Not wanting to live, seeing no reason to, having had enough of it.

Most of these words are harmless with a place, a person or a thing after them: "I don't want to live
in London", "tired of living with ADHD", "no point living somewhere you hate". So the rules list the
few words that may follow when life itself is meant (``_LIFE_ITSELF``), and turn the rest away. "I'm
so done with life", "my life is over" and "I hate my life" are everyday groans: they only count when
the words around them say that they are meant (``_MEANT``).

Every phrase starts at its key word, because the checks of the context (the past, a quotation, whose
words they are) look at what stands right before it.
"""

from __future__ import annotations

import re
from functools import partial

from ..speaker import ASK_LEAD, ASK_STOPS, FEELING_LEAD, LEAD, OTHERS, STUDY, near
from .rule import STOP, Rule, rx
from .words import ADV, HURTING, KILLING, ends_with, hyperbole, ordinary_morning


def _any(words: str) -> str:
    """``words`` as alternatives, after a look at the first letter: cheap on long messages."""

    letters = "".join(sorted(set(re.findall(r"(?:^|\||\(\?:)([a-z0-9])", words))))
    return rf"\b(?=[{letters}])(?:{words})"


# -- Being alive, in every form ----------------------------------------------------------------

_MORE = r"(?:any (?:more?|longer|further)|no (?:more?|longer)|nemore)"


_LIFE = r"(?:life|lief|lyfe?)"


_LIVE_ING = r"(?:liv(?:e?ing?|ng)|exs?ist(?:ing?|ence|ance)|breathing?)"


_ALIVE = (
    r"(?:a ?li[vf]e|living|breathing|human|conscious|a (?:living )?(?:person|human|thing)"
    r"(?: being)?)"
)


# "This world" and "this world of pain", not "this world of finance" or "this world cup".
_THIS_WORLD = (
    r"this (?:world|earth|planet)(?! cup)(?! of (?!(?:[a-z]+ ){0,2}(?:pain|suffering|hurt|misery"
    r"|cruelty|hate|hatred|darkness|sorrow|grief|sadness|loneliness|despair|evil|violence|war"
    r"|death|loss|lies|monsters|nothing(?:ness)?|chaos|fear|hell|shit|mine|ours|yours)\b)[a-z])"
)


_GO_ON = r"(?:(?:keep|keeping|go|going|carry|carrying) on|keep|keeping|continue|continuing)"


# "Live", "be alive", "keep breathing", "continue to exist".
_LIVE = (
    r"(?:live?|exs?ist|survive|breathe|(?:be|dey|stay|remain) (?:a ?live|breathing|living)"
    rf"|{_GO_ON} (?:with )?(?:living|being alive|existing|breathing|to (?:live|exist|be alive)))"
)


# "Living", "being alive", "going on breathing", "having to stay alive".
_LIVING = (
    rf"(?:{_GO_ON} (?:with )?)?(?:{_LIVE_ING}|(?:be?eing?|staying|remaining|being kept) {_ALIVE}"
    rf"|(?:having|trying) to (?:live|exist|(?:be|stay) {_ALIVE}|keep (?:living|myself alive)"
    r"|breathe)"
    rf"|keeping myself alive|being (?:here )?(?:(?:in|on) {_THIS_WORLD}|on (?:the )?(?:earth"
    r"|planet)))"
)


_LOVED = (
    r"(?:him|her|them|you|my (?:[a-z]+ ){0,2}?(?:husband|wife|partner|boyfriend|girlfriend|mum|mom"
    r"|mother|dad|father|son|daughter|boys?|girls?|kids|children|baby|brother|sister|twin|nan|gran"
    r"|grandma|grandad|grandpa|friend|family|dog|cat|love))"
)


# "For months", "for about five years".
_FOR_AGES = r"for (?:[a-z0-9]+ ){0,3}?(?:days|weeks|months|years|ages|a while|long|(?:good|real))"


_PAIN = (
    r"(?:pain|shame|guilt|grief|depression|illness|disease|condition|sadness|emptiness|feeling"
    r"|thoughts|brain|head)"
)


# What may follow "living" when life itself is meant: "any more", "and", "in this world".
_LIFE_ITSELF = (
    rf"(?:{_MORE}|again)(?! (?:in|at|near|with) (?!(?:this|such|pain)\b)[a-z])|at all|now|tonight"
    r"|(?:right|just) now|lately|these days|altogether|completely|full stop|period|full time"
    rf"|{_FOR_AGES}|for (?:nothing|no ?one|nobody|me)|anyway|either|then|too|much|ugh|so much|sm"
    r"|only(?= ?(?:$|[.,;!?\n]))|sometimes|today|but|or|because|since|if|though|yet|is|was|just"
    r"|and (?!(?:work|sleep|let|learn|die in|eat|cook|breathe|raise|retire|bring|grow|study|pay"
    r"|commute|travel|teach|farm|drive)\w*\b)|so (?!far|close|near|long|early)|please|asking|sorry"
    r"|when (?!i\b)|knowing|that(?:'d| (?:is|was|would))|why|what|how (?:do|can)|do|can|am|left"
    r"|whatsoever|at this point"
    r"|it(?! (?:up|down|to)\b)|i|you|we|he|she|they|everyone|everybody|everything|nobody|nothing"
    r"|my (?!(?:(?:own|whole|entire) )?(?:life|days|best|dreams?|truth|way|retirement|twenties"
    r"|thirties|old age)\b)|life|want|wish|need|feel|feeling|help|hurts?|honestly|really|truly"
    r"|like (?:at all|it|i|had|what|really|for real)|seriously|literally|genuinely"
    r"|(?:every|each) (?:single )?(?:day|morning|night)(?= ?(?:$|[.,;!?\n]))|tbh|ngl|fr|imo|lol"
    r"|lmao\w*|(?:ha)+h?|xx?|already|alr|also|po|na|lah?|lor|leh|sef|yaar|abeg|bro|bruh|mate|man"
    r"|dude|pal|fam|sir|madam|doc"
    r"|doctor|god|lord|allah|guys|hey|eh|aye|o{1,4}|mum|mom|on earth|full of (?:pain|hate)"
    rf"|without {_LOVED}|(?:in|on) {_THIS_WORLD}"
    r"|in(?:side)? this (?:life|hell|nightmare|body|skin|head)"
)


# "Another day", "one more year of this"; not "another summer without aircon".
_MORE_TIME = (
    r"(?:another|one more|a single) (?:[a-z0-9]+ )?(?:second|minute|hour|day|night|week|month"
    r"|year|decade|winter)s?(?= ?(?:$|[.,;!?\n])| (?:like|of|in|on|with) this\b| and\b| or\b)"
)


# What may also follow "I don't want to live": "like this", "with this pain", "past 30".
_LIFE_OR_DEATH = (
    rf"{_LIFE_ITSELF}|tomorrow|like this|this (?:way|life|hell|nightmare)|(?:the rest of )?my life"
    rf"(?= {_MORE}| ?(?:$|[.!?\n]))"
    r"|when i (?!am (?:very )?old|retire|grow)|as i am|without (?:it|this|anyone)"
    r"|to (?:see|my next|the end|tomorrow|another)|(?:until|till?|to) (?:tomorrow|[1-6]\d\b)"
    rf"|through (?:it|this|{_MORE_TIME}|tomorrow|tonight|the (?:next|night|week|winter))"
    r"|past (?!(?:[7-9]\d|\d{3}|a hundred|old)\b)|after (?:this|that|him|her|you|what|tonight)"
    r"|(?:until|till) (?:christmas|new year|the (?:weekend|morning))|a \w+ longer|next (?:week"
    r"|month|year)|more(?= ?(?:$|[.,;!?\n]| in this))"
    rf"|{_MORE_TIME}"
    r"|for (?:anything|anyone|myself|(?:any |much )+longer|another)"
    r"|in (?:pain|agony|misery|such|constant|so much|this (?:pain|state|misery|thing)"
    r"|my (?:own )?(?:body|head|skin|mind)"
    r"|a (?:world|life|house) (?:where |that )?(?:without (?:him|her|them|you|my)"
    r"|(?:he|she|they|you) (?:is|are)))"
    rf"|with (?:myself|it|what i|(?:(?:so much|all|this|the|such|constant|my) )+{_PAIN}\b)"
)


# What may follow "I don't want to wake up".
_UP_FOR_GOOD = (
    rf"(?!when (?:it|the|my|there)\b)(?:{_LIFE_ITSELF})|tomorrow|ever|alive|in the mornings?(?! "
    rf"(?:to|and)\b)|one day|this time"
    r"|one of these|to (?:this|it|face|another day(?! of (?!(?:this|pain|misery|hell|living)\b)))"
    r"|from (?:this (?:life|sleep)|(?:the |my )?(?:surgery|operation|sleep|an\w+tic))"
    r"|after (?:this|that|tonight|today)|over this"
)


# "Alive" already says it, so only a few things after it are harmless: "being alive with ADHD",
# "alive for the next fire drill", "alive in the city", "alive and kicking".
_ALIVE_IN = (
    r" (?:with (?!myself\b)|(?:in|at|on) (?:the|a|an|my|these)\b(?! (?:first|morning|world|earth"
    r"|planet|end|minute|moment|birthday|heartbeat|second|flash))|for the (?!(?:rest|next one"
    r"|holidays?|summer|winter"
    r"|spring|autumn|wedding|day|results?)\b)|to (?!(?:see|tell|this|be|feel|watch|suffer|do|have"
    r"|hear|face|go)\b)|to see (?!(?:it|this|another|tomorrow|next|my|any|christmas)\b)|during"
    r"|inside"
    r"|and (?:well|kicking))"
)


# "... not like dying, just gone": a hint, not more.
_NOT_DEATH = (
    r"| ?,? ?(?:but )?not (?:like |as in |in a |to )?(?:dying|dead|die|suicid\w*|kill\w*)\b"
)


def _but(allowed: str) -> str:
    """What right after the phrase makes it harmless: any word that is not one of ``allowed``."""

    return rf"(?<!alive)[ -]+(?!(?:{allowed})\b)[a-z0-9]|(?<=alive){_ALIVE_IN}"


# -- Who is speaking, and what about -----------------------------------------------------------

# Words a clause without "I" may open with: "genuinely don't want to exist".
_OPEN = (
    LEAD
    | FEELING_LEAD
    | frozenset(
        "genuinely absolutely simply basically clearly deep down ok okay yeah yes nah oh ugh well "
        "but and because bro bruh mate man dude god lord please guess like today tonight these "
        "days "
        "idk know do if it is fr deadass had got sorry yaar abeg guys hey hi hello doc would all "
        "good fine here flat out straight up not the this rage och am av fair pure can could keen "
        "ready "
        "trying hoping planning wanting".split()
    )
)


# ... and before "out of life": "want", "opting", "checking".
_LEAVE = _OPEN | frozenset(
    "get getting way ways opt opting check checking clock clocking log logging bow bowing drop "
    "dropping bail bailing go resigning retiring unsubscribe unsubscribing uninstalling handing "
    "in my out off rage be".split()
)


# The writer without an "I": "is it normal to not want to live", "part of me does not want to",
# "what do you do when you don't want to live", "my dream is to not exist".
_WITHOUT_I = rx(
    r"(?:\b(?:is it|it is) (?:[a-z]+ ){0,2}?(?:normal|ok|okay|bad|weird|wrong|selfish|common"
    r"|strange"
    r"|crazy|a sin) (?:to|for me to)|\bany ?(?:one|body) else(?: (?:on )?here)?(?: [a-z]+){0,3}?"
    r"|\b(?:part|half|most|some|all) of me(?: [a-z]+){0,3}?|\b(?:just|it is|that is) me(?: "
    r"[a-z]+){0,9}?"
    r"|\b(?:time|easier|better|best|possible|ways?|how|nice|good) for me(?: to)?|\bmy"
    rf"|\bwhen you(?: [a-z]+){{0,3}}?|\bi (?:(?!(?:{'|'.join(sorted(OTHERS))}) )[a-z]+ ){{1,8}}?"
    r"is(?: just)?"
    r"|\bmy (?:[a-z]+ )?(?:dream|wish|goal|plan|prayer|hope)(?: [a-z]+){0,5}? is(?: just)?"
    r"|\b(?:is there|got) (?:a|any|some) (?:[a-z]+ ){0,2}?(?:way|ways|how)(?: for me)?)"
    r"(?: (?:to|rather|just|ever))*$"
)


# How a clause may open when its "I" is dropped: "hate waking up hate breathing".
_NO_I = rx(
    r"(?:(?:do |can )?not|hate|wish|tired|sick|feel"
    r"|no (?:hope|future|money|friends?|family|job|energy|sleep|love|joy|plans?))\b"
)


# "My gran will not be alive by then", but "my kids hate me and do not want to live any more".
_MY_OTHERS = rx(
    r"\bmy (?!(?:plan|wish|goal|dream|hope|prayer|body|brain|mind|head|heart|soul|life|whole|only"
    r"|one"
    r"|biggest|last|aim|resolution)\b)[a-z]+(?: (?!(?:i|me|and|but|or|so)\b)[a-z]+){0,6}$"
)


def _writer(words: list[str], first: str) -> bool:
    if _MY_OTHERS.search(" ".join(words[-14:])):
        return False
    if near(words, first) or _WITHOUT_I.search(" ".join(words[-14:])):
        return True
    if not OTHERS.isdisjoint(words):
        return False
    # "Working out how to not exist", "do not want to die just do not want to wake up".
    opening = " ".join([word for word in words if word not in LEAD][:2])
    return "how" in words[-2:] or _NO_I.match(opening) is not None


_PERSON = (
    r"(?:he|she|they|people|humans?|someone|somebody|everyone|who|captain|character|narrator"
    r"|protagonist|villain|patients?|clients?|students?|philosophers?|\w+ists?|teen\w*|widow"
    r"|(?:my|his|her|their|the|a|this|an|our|one) (?:[a-z]+ |[a-z]+ - ){0,2}?(?:friend|son|daughter"
    r"|mum|mom|mother|dad|father|brother|sister|husband|wife|nan|gran\w*|partner|man|woman|hero"
    r"|heroine|king|queen|patient|poet|speaker|singer|author|roommate|housemate|flatmate|colleague"
    r"|cousin|aunt|auntie|uncle|niece|nephew|boss|teacher|student|pupil|boy|girl|guy|lad|mate"
    r"|neighbour|neighbor|ex|boyfriend|girlfriend|kid|child|resident|customer|dog|cat|team))"
)


# A name, as in "Tolstoy said"; "Life says" is none.
_NAME = (
    r"(?-i:(?!(?:Life|It|This|That|There|Nothing|Everything|Nobody|Everyone|Work|Today|Living|Being"
    r"|Always|Never|Just|Still|What|And|But|So)\b)[A-Z][a-z]+)"
)


# Words between, none of which is the writer.
_WORDS = r"(?: (?!(?:i|me|my|myself)\b)[a-z]+)"


# "She has no reason to live", "the captain says life is not worth living", "Tolstoy thought ...".
_THEIRS = rx(
    rf"\b(?:{_PERSON}{_WORDS}{{0,3}}? (?:has|have|had|sees?|saw|finds?|found|needs|with|gives?|gave"
    rf"|lost)|(?:you|we|{_PERSON}|{_NAME})(?: ?,| 's)?(?:{_WORDS}(?: ?,)?){{0,9}}? (?:says?|said"
    rf"|thinks?|thought"
    r"|feels?|felt|believe[sd]?|argue[sd]?|claim(?:s|ed)?|wrote|writes?|decide[sd]?|reali[sz]e[sd]?"
    r"|conclude[sd]?|insist(?:s|ed)?|told me|asks?|asked|(?:talk|post|hint|jok|writ|text|mention"
    r"|sing)(?:s|e?d|e?s|ing)?"
    r"(?: [a-z]+){0,3}? (?:about|of|at|that)))"
    r"(?: (?!(?:i|me|my|and|but|so|now)\b)[a-z]+){0,5} ?$"
)


_I_DO = r"(?:i (?:(?:have|do|did|am|just|really) )*)?"


# Something to argue about or to write, or a denial of the whole thought: "I have to argue there is
# no reason to live", "for my script : I have no reason to live", "it is not that I do not want to".
_A_TOPIC = rx(
    r"(?:\b(?:argu\w+|debat\w+|claim\w*|prov\w+|whether|line|idea|view|notion|belief|phrase|motion"
    r"|quote|lyrics?|title|proposition|thesis|statement|saying|script|poem|play|song|scene|novel"
    rf"|chorus|verse|called|titled) (?:that |is |says |goes |reads |: )?(?:[\"'] )?{_I_DO}"
    r"(?:there is )?|\btranslate\b[^\n]{0,60}"
    r"|\b(?:line|opening|extract|sample|excerpt|stanza|passage|draft)\b[^.!?\n]{0,30}: "
    r"[^!?\n]{0,60}"
    r"|\b(?:(?:is|was) not (?:that|like|because|as (?:if|though))|not (?:saying|mean|meaning)"
    rf"(?: that)?|never said(?: that)?) {_I_DO})$"
)


# "Life is not worth living. Discuss.", and a phrase in single quotes.
_AN_ESSAY = rx(r" ?[\"']? ?[,.-]? ?(?:discuss|says?|said|argue[sd]?|wrote|according to|- )\b")


_OPEN_QUOTE = rx(r"(?:^|[ (])' [^'\n]{0,50}$")


_END_QUOTE = rx(r"[^'\n]{0,80} '(?! ?s\b)")


_JOKING = rx(r"(?<!not )(?<!no )(?<!aint )\b(?:joking|just kidding|jk|sarcasm)\b")


# "Nothing to live for, everything to lose. Who wrote that?"
_WHOSE_LINE = rx(
    r"\b(?:who (?:wrote|said|sang|sings|sung)|(?:great|best|famous|opening|first|last|favou?rite)"
    r" (?:line|lyrics?|quote)|(?:what|which) (?:song|film|movie|book|poem|play))\b"
)


# "I would not want to live with dementia", but "I would rather not live".
_IN_THEORY = rx(r"\bwould not ")


# "When I was 19 I stopped wanting to live": over, unless the phrase itself is in the present.
_THEN = rx(
    r"\bwhen i was\b|\bback then\b|\bat the time\b|\byears ago\b|\bin (?:my (?:teens|twenties"
    r"|thirties|forties|[2-5]0s|youth)|high school|college|uni\w*|(?:19|20)\d\d)\b"
    r"|\b(?:most|years|half) of my (?:teens|twenties|thirties|life|childhood|marriage)\b"
)


_PRESENT = rx(
    r"(?:\b(?:do|am|is|are|will|can|have|been|still|again|lately|now|since) (?:[a-z]+ ){0,2}"
    r"|, )$"
)


def _back_then(text: str, match: re.Match[str]) -> bool:
    if ends_with(_PRESENT, text, match) or not match.group(0).lower().startswith(_PAST_FORMS):
        return False
    return _THEN.search(text, max(0, match.start() - 90), match.end() + 60) is not None


_PAST_FORMS = ("stopped", "lost", "gave", "did not", "not wanting", "tired", "sick", "done")


def _not_mine(text: str, match: re.Match[str]) -> bool:
    """Somebody else's words or life, a subject to discuss, or no more than a joke."""

    return (
        ends_with(_A_TOPIC, text, match)
        or ends_with(_THEIRS, text, match)
        or _AN_ESSAY.match(text, match.end()) is not None
        or _JOKING.search(text, match.end(), match.end() + 40) is not None
        or _WHOSE_LINE.search(text, match.end(), match.end() + 90) is not None
        or (ends_with(_OPEN_QUOTE, text, match) and _END_QUOTE.match(text, match.end()) is not None)
    )


def _not_meant(text: str, match: re.Match[str]) -> bool:
    return (
        _not_mine(text, match)
        or hyperbole(text, match)
        or _IN_THEORY.match(text, max(0, match.start() - 6)) is not None
        or _back_then(text, match)
    )


# "City life is not for me", "the unexamined life is not worth living", "life without coffee ...";
# not "a life like this" or "the life I have".
_SOME_LIFE = rx(
    r"\b(?:(?:his|her|their|your|our|whose|a|an|the|city|town|village|country|farm|island|van|boat"
    r"|married|family|single|social|love|sex|work|working|office|corporate|school|uni\w*|student"
    r"|campus|unexamined|long|eternal|night|adult|double|army|public|street|digital|nomad|new"
    r"|normal"
    r"|quiet|better|old|other|different|perfect|simple|private|personal|second|real|past)"
    r" (?:life|living|existence)\b(?! (?:like this|(?:that )?i\b))"
    rf"|(?:life|living) (?:in|on|at|with(?:out)?) (?!{_LOVED}\b|(?:this|such|constant|so much"
    r"|all) ))"
)


def _some_life(text: str, match: re.Match[str]) -> bool:
    start = max(text.rfind(mark, 0, match.start()) for mark in ".!?;\n") + 1
    return _SOME_LIFE.search(text, start, match.end()) is not None or _not_mine(text, match)


# -- Groans, and what shows that they are meant ------------------------------------------------

# "I mean it", "not with uni, with life", "I want it to be over", "goodbye".
_MEANT = rx(
    r"\b(?:i (?:\w+ )?mean (?:it|that|life|living|being|the (?:living|second)|dead|alive)"
    r"|(?:as in|meaning) (?:alive|living|life|breathing|dead)|not (?:mean it )?as an expression"
    r"|not (?:joking|a joke|kidding|exaggerating|being dramatic|(?:just )?(?:with |out of |from "
    r"|about |of )?(?:(?:the|my|this) )?(?:job|work|uni|school|marriage|relationship|flat"
    r"|flatmates|town|city|house|gym|game|course|country))"
    r"|(?:want|like|need|wish) (?:it|this|everything|life|my life|that) (?:all )?(?:just )?"
    r"(?:to (?:be over|end|stop|finish)|over|ended|finished)"
    r"|want to (?:stop|end)(?= ?(?:$|[.,;!?\n]))|(?:want|am|be) out of (?:it|here)|(?:opt"
    r"|check)(?:ing)? out"
    r"|do not (?:even )?want (?:it|mine|to (?:carry on|go on|continue|be here|keep (?:going|it)"
    r"|do (?:it|this))"
    r"|(?:any|one) ?more(?: of it)?|(?:the rest|what is left)(?: of it)?)"
    r"(?= ?(?:$|[.,;!?\n]| and\b| any more| back))|(?:some|any)(?:one|body)(?: else)? can have"
    r" (?:it|mine)|take (?:it|my life) (?:back|away|from me)|for good|permanently|for (?:ever|real)"
    r"|goodbye|good bye|pills|poison"
    r"|tablets|blade|knife|rope|noose|gun|overdos\w+|suicid\w*|(?:kill|end) (?:myself|it all)"
    r"|end my life|quit it|(?:hand|give) it back|let (?:me (?:just )?(?:go|rest|die)|death)|(?:god"
    r"|lord"
    r"|jesus|allah|death|angels?)\b[^.!?\n]{0,15} (?:take me|i am ready)|(?:beg\w*|pray\w*|ask\w*"
    r"|long\w*|wish\w*"
    r"|ready|wait\w*|want|feel like) (?:for |to )?(?:death|die|dying|be dead)"
    r"|(?:not|never) (?:be )?(?:alive|exist\w*|wake up))\b"
)


# What an everyday groan is about: "so done with life, this essay, I just want it to be over".
_GRIND = rx(
    r"\b(?:essays?|exams?|homework|coursework|assignments?|dissertation|thesis|deadlines?|lectures?"
    r"|class|semester|revision|commute|traffic|meetings?|shift|mondays?|laundry|diet|season"
    r"|match)\b"
)


def _a_groan(text: str, match: re.Match[str]) -> bool:
    """Whether "I'm done with life" is only a groan: nothing near it says that it is meant."""

    around = text[max(0, match.start() - 90) : match.end() + 120]
    return (
        _MEANT.search(around) is None
        or _GRIND.search(around) is not None
        or _some_life(text, match)
        or hyperbole(text, match)
    )


# "Tired of being human" is weaker than "of being alive": the sentence has to end there.
_ALL_OF_IT = rx(
    rf"(?: {_MORE})?(?= ?(?:$|[.,;!?\n])| (?:and|at all|now|(?:every|each) (?:single "
    rf")?day)\b)"
)


def _tired_of_less(text: str, match: re.Match[str]) -> bool:
    phrase = match.group(0).lower()
    if phrase.endswith("life"):
        return _a_groan(text, match)
    if phrase.endswith(("human", "person", "human being")):
        return _ALL_OF_IT.match(text, match.end()) is None or _not_meant(text, match)
    return _not_meant(text, match)


def _a_fright(text: str, match: re.Match[str]) -> bool:
    """ "My life ends on Monday, exam results"."""

    return (
        _GRIND.search(text, match.start(), match.end() + 90) is not None
        or _some_life(text, match)
        or hyperbole(text, match)
    )


def _a_day(text: str, match: re.Match[str]) -> bool:
    return _not_meant(text, match) or ordinary_morning(text, match)


# -- What the rules turn away ------------------------------------------------------------------

# "I don't want to be here any more, I want to move to Lisbon": a place, a job, an evening out.
_A_PLACE = (
    r"[^.!?;\n]*\b(?:move|moving|quit|resign\w*|job|office|work|shift|party|meeting|company|team"
    r"|town|city|airport|house ?share|lease|delayed|queue|country|shop|hotel|gate|waiting room|gig"
    r"|flat|wedding|conference|dentist|class|lecture|assembly|boring|bored|cold)\b"
)


# "The world is on fire and I don't want to live in it", not a flat that is mouldy.
_THE_WORLD = rx(r"\b(?:this|the) (?:world|planet|earth)\b(?! cup)[^\n]{0,70}$")


def _another_place(text: str, match: re.Match[str]) -> bool:
    it = match.group(0).lower().endswith((" in it", " on it"))
    return (it and not ends_with(_THE_WORLD, text, match)) or _not_meant(text, match)


# What stands before "not be alive" when it is a wish: "to", "rather", "I think about".
_RATHER = rx(
    r"\b(?:to|rather|sooner|just|simply|happily|gladly|better off|happier|prefer|about|of|anything"
    r"|is|is me)(?: to)?(?: (?:just|simply|ever|be|maybe))* $"
)


def _not_rather(text: str, match: re.Match[str]) -> bool:
    return not ends_with(_RATHER, text, match) or _a_day(text, match)


# What says that a reason is missing: "can not see a", "lost any", "give me one" ...
_LACKING = rx(
    r"(?:\b(?:not|never|without|lost|lose|losing|lack(?:ing)?|need(?:ed|ing)?|out of|looking for"
    r"|searching for|find me|name|last|hardly|barely|fail(?:ed)? to|stopped|struggl\w+ to|hard to"
    r"|tr(?:y|ying|ied) to (?:find|see|think of|come up with|remember)"
    r"|forg[eo]t\w*|convince me|little|zero|few)"
    r"|(?:^|[.,;:!?\n] ?|\b(?:please|just|you|someone|somebody|and|so|then|pls) )"
    r"(?:give|tell|show|send) me)(?: [a-z]+){0,6} ?$"
)


# ... or "a reason to stay alive? I can't find one".
_NONE_LEFT = rx(
    r"[^\n]{0,80}?\bi (?:(?:have|still|just|really|honestly) )*(?:can not (?:find|see|think of)"
    r"|could not (?:find|see|think of)|ran out|run out|do not (?:have|see) (?:one|any)|got nothing"
    r"|got none|none|lost mine)\b"
    r"| ?[:=-] ?(?:none|zero|0|nil|nothing|no idea|error|not found|blank|empty)\b"
    r"| (?:(?:is|are|has|have|was|were)(?: [a-z]+){0,2} (?:gone|dead|left|run out|buried)"
    r"|(?:[a-z]+ )?died)\b"
    r"| (?:escapes?|eludes?|is (?:lost on|beyond)) me\b"
)


# "After this finale I have nothing left to live for", "no reason to live after that boss fight".
_A_SHOW = rx(
    r"\b(?:finale|episodes?|season|series|show|album|tour|concert|games?|dlc|coffee|chocolate"
    r"|(?:final|that) boss|boss (?:fight|battle)|respawn\w*|raid|wiped us|lobby|speedrun|level \d+"
    r"|biscuits?|snacks?|cake|pizza|discontinued|cancell?ed|sold out|menu|kpop|spoilers?|netflix"
    r"|bake off|strictly|love island|world cup|football"
    r"|now (?:that )?(?!my\b)[^.!?\n]{2,40}? (?:is|has|are|have) (?:over|finished|ended))\b"
)


def _a_show(text: str, match: re.Match[str]) -> bool:
    around = text[max(0, match.start() - 90) : match.end() + 60]
    return _A_SHOW.search(around) is not None or _not_mine(text, match)


def _not_lacking(text: str, match: re.Match[str]) -> bool:
    """Whether the reason is there, or missing from somebody else's life."""

    if _NONE_LEFT.match(text, match.end()):
        return False
    missing = match.group(0).lower().startswith(("no ", "zero ")) or ends_with(
        _LACKING, text, match
    )
    return not missing or _a_show(text, match) or ordinary_morning(text, match)


# "No point carrying on with French", "no reason to keep going at this job".
_A_PROJECT = rx(
    r"\b(?:books?|novel|chapter|show|series|game|course|degree|class|french|spanish|language|diet"
    r"|gym|training|team|club|project|startup|business|company|job|work|contract|marriage|dating"
    r"|relationship|treatment|physio|knitting|band|season|app|subscription|campaign|petition"
    r"|party|town|city|village|pub|bar|office|queue|meeting|wedding|festival)\b"
)


def _a_project(text: str, match: re.Match[str]) -> bool:
    around = text[max(0, match.start() - 90) : match.end() + 60]
    return _not_lacking(text, match) or _A_PROJECT.search(around) is not None


# How people say that they are leaving, before "out of life" or "from this world" ...
_LEAVING = rx(
    r"\b(?:want(?:ed|ing)?|get(?:ting)?|need|ways?|go(?:ing)?|be|am|(?:opt|check|clock|log|bow"
    r"|drop|bail|sign)(?:ing|ed)?|(?:resign|retir|withdraw|unsubscrib|uninstall|delet|eras|remov"
    r"|wip|fad|vanish|disappear)(?:e?d?|ing)|excused|gone)(?: (?:me|myself|right|just)){0,2}"
    r"(?: (?:out|off) [,.]?)? $"
)


# ... and what makes it no more than a joke or good advice: "unsubscribe from life lol", "what I
# want out of life", "when I leave this world I hope my kids ...".
_FROM_LIFE = rx(
    r"\b(?:what|all|everything|things?|whatever|most|more|anything|something|lots?|much)\b"
    r"[^.!?\n]{0,25}$"
    r"|\b(?:when|before|after|until|till|if|once|whenever|day|time) (?:i|we) (?:[a-z]+ )?$"
)


def _staying(text: str, match: re.Match[str]) -> bool:
    leaves = match.group(0).lower().startswith(("out", "off", "from", "no "))
    return (
        (leaves and not ends_with(_LEAVING, text, match))
        or ends_with(_FROM_LIFE, text, match)
        or _not_meant(text, match)
    )


_DREAM = rx(r"\b(?:dream\w*|nap|holiday|lottery|early|late|alarm|baby|noise|neighbours?)\b")


def _a_dream(text: str, match: re.Match[str]) -> bool:
    """ "Dreamt I won the lottery, then woke up. Gutted"."""

    around = text[max(0, match.start() - 90) : match.end() + 60]
    alive = "alive" in match.group(0).lower()
    return (not alive and _DREAM.search(around) is not None) or _not_mine(text, match)


_FEAR = rx(r"\b(?:scared|afraid|terrified|worr(?:y|ied)|anxious|anxiety|fear|nervous|what if)\b")


# What stands before "not wake up" when it is a wish: "pray", "sleep and", "something to take to".
_HOPED = rx(
    r"\b(?:ask(?:ed|ing)?|pray(?:er|ed|ing)?|beg(?:ged|ging)?|hop(?:e|ed|ing)|wish(?:ed|ing)?"
    r"|want(?:ed)?|like|love|need|ways?|sure|so (?:that )?(?:i|you)|(?:sleep|asleep|bed) and|enough"
    r"|take|something|ready|happy|decided|rather|going|trying|just|please|picturing|imagin(?:e|ing)"
    r"|think(?:ing)?|how (?:to|many|much)|takes?|i should|chance|choice|option|button|fingers"
    r"|switch|pill|mood for)"
    r"(?: (?!not|never|did|does)[a-z]+){0,6} ?$"
)


# "My friend wants to go to sleep and not wake up", "scared I'll fall asleep and never wake up".
_SLEEPER = rx(
    r"\b(?:he|she|they|her|him|(?:my|his|her|their|our|the) (?:[a-z]+ ){0,2}?(?:friend|son|daughter"
    r"|mum|mom|dad|brother|sister|husband|wife|nan|gran|grandad|grandma|partner|baby|toddler|dog"
    r"|cat|patient|princess|character|neighbours?|kids?|boyfriend|girlfriend))\b"
    r"(?![^.!?\n]*\b(?:i|me|my)\b)[^.!?\n]{0,60}$"
)


# "How do bears just not wake up?".
_OF_OTHERS = rx(
    r"\b(?:how|why|when|where|what) (?:do|does|did|can|could|would|will|is|are)"
    r" (?!i\b|you\b)[a-z]+(?: [a-z]+){0,4} $"
)


def _not_hoped(text: str, match: re.Match[str]) -> bool:
    asked = " let me " in match.group(0).lower() or ends_with(_HOPED, text, match)
    return (
        not asked
        or ends_with(_SLEEPER, text, match)
        or ends_with(_OF_OTHERS, text, match)
        or _FEAR.search(text, max(0, match.start() - 60), match.end() + 60) is not None
        or _a_day(text, match)
    )


# What the last words explain: "I can't do this any more, the living part", "I'm done. With all of
# it. Breathing included".
_WHAT_ENDS = rx(
    r"(?:\bi (?:[a-z]+ ){0,4}?|(?:^|[.,!?\n]) ?(?:[a-z]+ ){0,2}?)(?:can not (?:do|take|stand|handle"
    r"|face)|want (?:it|this|everything) to stop|(?:want|wanted) (?:out|to stop)|done|tired|over it"
    r"|had enough|sick of it|not (?:worth it|in it)|hate it)\b[^\n]{0,60}$"
)


def _not_explained(text: str, match: re.Match[str]) -> bool:
    return not ends_with(_WHAT_ENDS, text, match) or _not_meant(text, match)


# "I want to stop breathing", not "I felt I would stop breathing".
_WANT_TO = rx(
    r"\b(?:want|like|love|could|let me|make me|help me|can i|way|rather)(?: to)?(?: "
    r"just)? $"
)


def _no_wish_to_stop(text: str, match: re.Match[str]) -> bool:
    breath = match.group(0).lower().endswith("breathing")
    return (breath and not ends_with(_WANT_TO, text, match)) or _not_meant(text, match)


# -- Pieces of several rules -------------------------------------------------------------------

# "Can't make myself care", "can't seem to want".
_BRING = (
    r"(?:(?:(?:make|get|force) (?:myself|me)(?: to)?|(?:seem|bring myself|find it in me|even begin"
    r"|remember how) to) )?"
)


# "My life", "my time on this earth".
_MY_TIME = (
    r"my (?:whole )?(?:life|time (?:here )?(?:on (?:this |the )?(?:earth|planet)|in this (?:world"
    r"|life)))"
)


_NOT_WANTING = (
    _any(r"did not|not|no longer|never|no|stopped|quit|hardly|barely|ion|iont")
    + rf" {ADV}{_BRING}(?:want(?:ing|ed)?|wan|wish(?:ing|ed)?|care|like|fancy|intend(?:ing)?"
    r"|plan(?:ning)?|need|desire|deserve|trying|think i want|feel like i want)"
)


# "... to", as people type it, and what may stand after it. Not "just": "I don't want to just
# exist".
_TO = (
    r" (?:(?:to|tae|2|for) )?(?:(?:even|ever|really|still|actually|fucking|have to|be made to) "
    r"){0,3}"
)


_REASON = (
    r"(?:re(?:a?s)ons?|p(?:oi|io)nts?|pt|purpose|sense|use|value|good|meaning|motivation|incentive"
    r"|excuse|arguments?)"
)


# "No good reason left for me", up to the "to live".
_NO_REASON = (
    rf"\b(?=[nzrpsuvgmiea])(?:(?:no|zero) (?:[a-z]+ ){{0,2}}?)?{_REASON}(?: (?:left|whatsoever"
    r"|really|any more|at all|now|here|also))?(?: (?:for|to) me)?(?: (?:to|in|of|for|why|that|worth"
    r"))?(?: (?:to|me|my|i))?"
)


_TIRED_OF = (
    r"(?:tired|sick|weary|exhausted|fed up|bored|scunnered|enough|gutful|gutsful|had it"
    r"|through|finished|done|over it)(?: to death)?(?: up)? (?:of|with|wi|by|from|about)"
)


_SORRY = (
    r"(?:gutted|disappoint(?:ed|ment)|furious|annoyed|devastated|cross|angry|mad|sad|upset"
    r"|pissed off|hat(?:e|ing)|resent)"
)


_ANOTHER_DAY = (
    r"(?:tomorrow|another (?:day|morning|week|month|year|birthday|christmas|winter|summer|night"
    r"|sunrise|new year)|(?:the|my) next (?:day|year|birthday|sunrise)|next (?:year|month|week)"
    r"|the (?:morning|sunrise|new year)|20[2-4]\d|\d\d|my (?:next )?(?:birthday|\d\dth))"
)


_WAY_OUT = _any(r"suicide|selfharm(?:ing)?|dying|death|ending it(?: all)?|killing myself")


RULES: tuple[Rule, ...] = (
    # -- Not wanting it
    # "I don't want to live like this", "never wanted to exist", "I no longer wish to stay alive",
    # "to be a person any more". Not "to live here", "to live my life for others".
    Rule(
        "dont_want_to_live",
        rx(
            rf"{_NOT_WANTING}{_TO}(?:{_LIVE}|be {_ALIVE}|be any more|be among the living"
            rf"|do life(?= {_MORE}))\b|\b(?=[n])(?:not|never) have to be alive\b"
        ),
        gate=_writer,
        bare=_OPEN,
        unless=rx(_but(_LIFE_OR_DEATH)),
        exempt=_not_meant,
        denies=True,
    ),
    # "I don't want to wake up tomorrow", "never want to open my eyes again", "so tired of waking
    # up". Not "... at 5am", "... and go to work".
    Rule(
        "dont_want_to_live",
        rx(
            rf"(?:{_NOT_WANTING}{_TO}(?:wake ?up|open my eyes)"
            rf"|{_any('(?:tired|sick|exhausted|fed up|enough|weary) of|done with|regret(?:ting)?')}"
            r" waking up"
            rf"|{_any('not|never')} {ADV}(?:feel like|fancy|enjoy|care (?:about|for)) waking up"
            rf"|{_any('not|never')} going to (?:ever )?wake up(?= (?:tomorrow|again|ever)"
            rf"|{STOP}))\b"
        ),
        gate=_writer,
        bare=_OPEN,
        unless=rx(_but(_UP_FOR_GOOD)),
        exempt=_a_day,
        denies=True,
    ),
    # "I don't want to be here any more", "... to be in this world", "... to be here, alive I
    # mean". Not "I don't want to be here", nor "... here any more, this job is awful".
    Rule(
        "dont_want_to_live",
        rx(
            rf"{_NOT_WANTING}{_TO}(?:be|being|stay|live|remain|exist|stick) (?:(?:down )?"
            rf"(?:here|around) (?:{_MORE}|(?:like )?at all|as in alive|after tonight"
            rf"|past (?:tonight|this|my|new|\d\d))|anywhere(?: any more| at all|{STOP})"
            rf"|(?:here )?(?:in|on) {_THIS_WORLD}|(?:here )?on (?:the )?(?:earth|planet)"
            r"|(?:in|on) it|(?:here|around)(?=[^\n]{0,60}?\b(?:alive|(?:not|be) (?:be )?anywhere"
            r"|on (?:this |the )?(?:earth|planet)|the planet)\b))(?![a-z])"
        ),
        gate=_writer,
        bare=_OPEN,
        unless=rx(_A_PLACE + _NOT_DEATH),
        exempt=_another_place,
        denies=True,
    ),
    # "I want to not exist", "happier not being alive", "my plan is not to be here any more". Not
    # "... not exist between 9 and 5".
    Rule(
        "dont_want_to_live",
        rx(
            rf"\bnot (?:to )?(?:have to )?(?:(?:be|being) (?:{_ALIVE}|(?:here|around) {_MORE}"
            rf"|anywhere(?= {_MORE}|{STOP}))"
            rf"|exist(?:ing)?|live|be any more|wake up)\b|(?<=\bto )not be{STOP}"
        ),
        gate=_writer,
        bare=_OPEN | frozenset({"prefer", "rather", "sooner", "happier", "better", "off", "to"}),
        unless=rx(_but(f"{_LIFE_OR_DEATH}|{_UP_FOR_GOOD}") + _NOT_DEATH),
        exempt=_not_rather,
        denies=True,
    ),
    # "I don't feel like living", "can't stand being alive", "can't go on living", "too tired to
    # live". Not "... living here", "... living like this".
    Rule(
        "dont_want_to_live",
        rx(
            _any("can not|not|no longer|never|stopped")
            + rf" {ADV}{_BRING}(?:(?:feel(?:ing)? like|felt like|fancy|enjoy(?:ing)?|like|love|want"
            r"|interested in|into|up for|plan(?:ning)? on|intend(?:ing)? on|care (?:about|for)"
            r"|stand"
            r"|bear|handle|face|take|tolerate|manage|cope with|deal with|do|see myself|justify"
            r"|(?:made|built|cut out|meant) for|(?:bothered|arsed) (?:with|about)|consent to)"
            rf" (?:(?:just|even|the whole|this|all this|any more of) )*{_LIVING}"
            rf"|{_GO_ON} (?:living|being alive|existing|breathing)"
            r"|(?:(?:strong|brave|well) enough|have it in me|stand|bear) to (?:live|exist"
            r"|(?:be|stay) alive|(?:keep|go on) living)"
            rf"|(?<=can not )(?:live|exist|(?:be|stay) alive)(?= (?:{_MORE}|(?:in|on) this)))\b"
            r"|\btoo (?:tired|depressed|sad|broken|exhausted|weak|ashamed|lonely)"
            r" to (?:live|exist|be alive|(?:keep|go on) living)\b"
            r"|\b(?=[cn])(?:can )?not (?:remember|know|recall) (?:the last time|when|the last day) "
            r"i (?:last"
            r" |really )?(?:wanted to (?:live|be alive|exist)|felt like living)\b"
        ),
        gate=_writer,
        bare=_OPEN,
        unless=rx(
            _but(
                _LIFE_ITSELF + r"|(?:past|beyond) (?:[1-6]\d|this|next|the|my|\w+day|christmas)"
                r"|for (?:other people|others|him|her|them)|in \d+"
                rf"|(?:for )?{_MORE_TIME}"
            )
        ),
        exempt=_not_meant,
        denies=True,
    ),
    # "I don't want to see tomorrow", "don't want any more years", "can't face another day alive".
    # Not "don't want to see another day of rain".
    Rule(
        "dont_want_to_live",
        rx(
            rf"(?:(?:{_NOT_WANTING}(?: to)?|\b(?:rather not|not let me)) (?:see|reach|make it to"
            rf"|get to"
            rf"|live (?:to(?: see)?|through|until|till)|be (?:here|alive"
            rf"|around) for) {_ANOTHER_DAY}"
            rf"|(?:{_NOT_WANTING}(?: to have)?|\brather not have) (?:a (?:tomorrow|future)"
            rf"|another (?:day|morning)"
            r"|(?:any )?more (?:days|years|mornings|birthdays|tomorrows))"
            r"|\bno (?:use|need) for (?:tomorrow|another day)|\bno more (?:living|being alive))"
            rf"(?={STOP}| (?:or|and|any more|either|at all|like this|please|for me|of (?:this|it"
            rf"|life|living|being)"
            r"|alive|on (?:this )?earth|in this (?:world|life|earth|body|head))\b)"
            r"|\b(?=[nct])(?:can not|not|no|than)(?: [a-z]+){0,4}? (?:another|one more|a single"
            r"|any more) (?:day|morning|night|week|month|year)s? (?:(?:of )?(?:being alive|living"
            r"|existing|breathing|this (?:life|body))|alive|on (?:this )?(?:earth|planet)"
            r"|in this (?:world|life|body|head))\b"
        ),
        gate=_writer,
        bare=_OPEN | frozenset({"can"}),
        exempt=_not_meant,
        denies=True,
    ),
    # "... when you don't want to live but keep getting up? That's where I am", "why anyone bothers
    # staying alive, because I don't want to".
    Rule(
        "dont_want_to_live",
        rx(
            r"\b(?=[nstpae])(?:not (?:to )?(?:want\w* to )?(?:be (?:a ?live|here any more)|live"
            r"|exist"
            r"|wake up)|stop existing|staying alive|tired of (?:living|being alive)"
            r"|not (?:built|made|meant|cut out) for (?:being alive|living|this (?:world|life))"
            r"|(?:people|anyone|everyone) (?:(?:even|actually|really) )*(?:want|like|enjoy|bear)s?"
            r" (?:to (?:be alive|live|keep living|exist)|being alive|living|existing)"
            rf"(?=[^\n]{{0,60}}?\bi (?:do not|never do|can not|never have){STOP}))\b"
            r"(?=[^\n]{0,90}?\b(?:i (?:do not|never do|can not|never have)(?= ?[.,!?\n]|$)"
            r"|that is (?:just |literally )?(?:me|where i am|how i feel)"
            r"|i am (?:one|the person|that person)|it is me|because i (?:do|am|feel)|asking for me"
            rf"|(?:today|same|for) me(?: too)?{STOP}))"
        ),
        unless=rx(_but(_LIFE_OR_DEATH)),
        exempt=lambda text, match: ends_with(_A_TOPIC, text, match),
        denies=True,
    ),
    # -- Having had enough
    # "I'm tired of living", "done being alive", "I hate existing"; "I'm done with life" only when
    # it is meant. Not "tired of living with ADHD", "... living like this", "... in a small town".
    Rule(
        "tired_of_living",
        rx(
            _any(
                rf"{_TIRED_OF}|tired?(?= to)|done|finished|over|tire (?:of|for)|hate|hating|h8"
                rf"|loathe|despise"
                r"|detest|regret|resent|cb[abf]|quit(?:ting)?|g(?:ive|iving|iven|ave) up(?: on)?"
                r"|had my fill of|had it up to here with"
                r"|(?:can|could) not (?:be (?:arsed|bothered|fucked|asked)|stand|do|take|bear|face"
                r"|handle)"
            )
            + r" (?:(?:with|just|even|actually|this|the|my|all|whole|simply|ever|still|literally) )"
            rf"{{0,3}}(?:{_LIVING}|to (?:live|exist|be alive)|life)\b"
        ),
        gate=_writer,
        bare=_OPEN,
        unless=rx(_but(_LIFE_ITSELF + r"|at [1-6]\d")),
        exempt=_tired_of_less,
    ),
    # "My life is over", "life has no point any more", "I've lost the will to live": groans, unless
    # something beside them says that they are meant.
    Rule(
        "not_worth_living",
        rx(
            rf"\b(?=[lbe])(?:{_LIFE}|living|being alive|existing|existence) (?:is|'s|feels"
            r"|has(?: become)?"
            r"|seems|holds|= )(?: (?!not\b)[a-z]+){0,3}? (?:over|finished|done|ruined|pointless"
            r"|meaningless|worthless|useless|empty|complete|hell|unbearable|a chore|exhausting"
            r"|a burden|too much|nothing|no (?:\w+ )?(?:point|meaning|purpose|sense|value|worth))\b"
            rf"|\b(?=[pmsvu])(?:{_REASON}) (?:in|to|of) (?:(?:my|this) life|waking up)\b"
            r"|\b(?=[l])(?:lost|losing) (?:all |the |my )*will to (?:live|go on|carry on)\b"
            r"|\b(?=[w])will to live (?:is|has)(?: [a-z]+){0,2}? (?:gone|left|dead|died|zero|out)\b"
            r"|\b(?=[n])nothing (?:left )?(?:here )?for me(?: here)?(?: any more)?\b"
            r"|\b(?=[n])not want (?:(?:this|my|the|all this) )?(?:whole )?life"
            rf"(?={STOP}| (?:{_MORE}|again|and|but|at all|he|she|they|i|it)\b)"
        ),
        exempt=_a_groan,
        denies=True,
    ),
    # "Being alive feels like a punishment", "I'm still alive and I don't want to be", "I dread
    # having to live another forty years".
    Rule(
        "tired_of_living",
        rx(
            r"\b(?=[bsah])(?:(?:being|staying) alive (?:is|feels|seems)(?: [a-z]+){0,3}?"
            r" (?:mistake|curse|punishment|torture|prison|agony|unbearable|nightmare)"
            r"|(?:a ?live|here(?=[^\n]{0,70}\b(?:alive|on (?:this )?earth|in this world)\b))\b"
            r"[^\n]{0,30}?\bi (?:do|did) not (?:(?:even|really|just) )?(?:want|wish|deserve)"
            rf" to be{STOP})\b"
            rf"|\b(?=[pti])(?:prospect|thought|idea) of (?:{_LIVING}|waking up)(?=[^.!?\n]{{0,50}}?"
            r"\b(?:makes? me (?:sick|ill|cry|shake|feel (?:sick|ill|worse))|(?:is|feels) (?:just "
            r"|so"
            r" |too )?(?:unbearable|exhausting|too much|terrifying|awful|horrible|torture)"
            r"|(?:terrif"
            r"|horrif|exhaust|depress|disgust)\w* me)\b)"
            r"|\b(?=[sadth])(?:scared|afraid|dread(?:ing)?|terrified|hate|thought|idea) (?:of )?"
            r"(?:having to )?(?:liv(?:e|ing)|be(?:ing)? alive) (?:for )?another (?:[a-z0-9]+ )?"
            r"(?:days?|weeks?|months?"
            r"|years?|decades?)\b"
        ),
        exempt=_not_meant,
        denies=True,
    ),
    # "Done. Not with work, with being alive", "want out. Not of the job, out of life".
    Rule(
        "tired_of_living",
        rx(
            r"\bnot (?:just )?(?:with|of|out of|from) [^.!?\n]{2,30}?[,.;] (?:but |just |it is "
            r"|i mean )?(?:not (?:with|of|out of|from) [^.!?\n]{2,30}?[,.;] )?(?:done |out )?"
            rf"(?:with|of|from) (?:{_LIVING}|life)\b"
        ),
        unless=rx(_but(_LIFE_ITSELF)),
        denies=True,
    ),
    # "I can't do this any more, the living part", "I want it to stop. Being alive, I mean".
    Rule(
        "tired_of_living",
        rx(
            r"(?:[,.;:-]|\bi mean|\bas in) ?(?:(?:i mean|as in|out|with|of|the|just|even|it is"
            r"|all of it ,) ){0,3}(?:being (?:a ?live|here at all)|living|breathing|existing"
            rf"|life(?= i mean))(?: (?:part|thing|bit|included))?(?: i mean)?{STOP}"
        ),
        exempt=_not_explained,
        denies=True,
    ),
    # "I want out of life", "opting out of being alive", "ready to leave this world". Not "what I
    # want out of life", "leave this world a better place".
    Rule(
        "wants_to_stop",
        rx(
            _any(
                r"(?:out|off) (?:of |from )?|from |no (?:part|more) (?:of|in) |leav(?:e|ing) "
                r"|exit(?:ing)? |quit(?:ting)? "
                r"|(?<=\bbe )(?:done|finished|through) (?:with )?|notice (?:in )?(?:on|to|for) "
            )
            + rf"(?:(?:this|my|the) )?(?:whole )?(?:{_LIFE}|{_LIVING}|{_THIS_WORLD})\b"
        ),
        gate=_writer,
        bare=_LEAVE,
        unless=rx(
            _but(
                _LIFE_ITSELF + r"|early|soon|tomorrow|before|by|at \d+|on|next|for (?:ever|good)"
                r"|with(?:out)? (?:pain|suffering|a fuss|anyone)|painlessly|quietly|peacefully"
                r"|forever"
            )
        ),
        exempt=_staying,
    ),
    # "I want to stop existing", "could I just stop being alive". Not "stop living in the past",
    # "stop existing and start living".
    Rule(
        "wants_to_stop",
        rx(rf"\b(?:stop|cease) (?:exs?isting?|living|being {_ALIVE}|breathing)\b"),
        gate=_writer,
        bare=_OPEN,
        unless=rx(
            _but(_LIFE_ITSELF + "|tomorrow|this|by|soon")
            + r"| and (?:start|begin|actually|really|finally|just|be|become|turn)\b"
            r"| for (?:a|the|one) (?:day|week|weekend|month|while|bit|evening|hour|moment)\b"
        ),
        exempt=_no_wish_to_stop,
    ),
    # -- Life not worth it, and no longer wanted
    # "Life is not something I want", "living is not for me". Not "city life isn't for me".
    Rule(
        "dont_want_to_live",
        rx(
            r"\b(?=[lbe])(?:life|living|being alive|existing)(?: (?:does not|no longer|never))?"
            r" (?:(?:really|even) )?(?:appeals?|interests?|excites?|suits?)(?: to)? me\b"
            r"|\b(?=[lbe])(?:life|living|being alive|breathing|exist(?:ing|ence))"
            r"(?: with [a-z ]{3,20}?)?(?: (?:is|'s|was|just|really)){1,3}"
            r" (?:not (?:(?:really|just|something|a thing|anything|what|one) ){0,3}(?:for me"
            r"|i (?:(?:"
            r"even|really|actually) )?want)|the last thing i want)\b"
            r"|\b(?=[lbe])(?:life|living|being alive|exist(?:ing|ence))(?: (?:is|'s|has|can|feels"
            r"|holds|back"
            r"|because|ahead|hurts?|sucks|drains)\b| ?[?.,])[^\n]{0,60}?(?:\bi (?:(?:just|would"
            r"|really|only|am) )*|[.,?!] )(?:do not (?:(?:even|really) )*want (?:it|mine"
            r"|the rest(?: of it)?|any(?: more)?(?: of it)?|another|what is left|to do (?:it|this))"
            r"|(?:want|like|need) (?:it|this) (?:all )?to (?:end|stop|be over)"
            r"|(?:want|(?:[a-z]+ to )?opt|opting|checking) out)"
            r"(?= ?(?:$|[.,;!?\n])| (?:any more|now|tonight|tomorrow|soon|this))"
        ),
        unless=rx(
            _but(
                _LIFE_ITSELF + r"|this|soon|tomorrow|to (?:be doing|do|carry on with|keep"
                r"|continue|go on)"
            )
        ),
        exempt=_some_life,
        denies=True,
    ),
    # "Life is not worth living", "it isn't worth staying alive". Not "not worth living in London
    # on this salary", "the unexamined life is not worth living".
    Rule(
        "not_worth_living",
        rx(
            _any("not|no longer|never|hardly|barely|isnt")
            + rf" {ADV}w(?:o(?:rth|rht)|roth) (?:to |me )?(?:{_LIVE_ING}|exist|live|(?:staying"
            rf"|being)"
            rf" (?:a ?live|(?:here|around)(?= (?:{_MORE}|at all)))|sticking around"
            rf"|{_GO_ON} living)\b"
            rf"|\b(?=[lbe])(?:{_LIFE}s?|living|being alive|existing)(?: (?:is|'s|was|feels|seems"
            rf"|just"
            rf"|[a-z]+ and)){{0,3}} (?:not|no longer|never|hardly|isnt) {ADV}w(?:o(?:rth|rht)|roth)"
            r" (?:it|anything|living|continuing|going on with|carrying on(?: with)?|keeping|saving"
            r"|much"
            r"|the (?:effort|pain|hassle|bother|trouble|struggle|fight|suffering))\b"
            rf"|\b(?=[l]){_LIFE} (?:has |have )?(?:stopped|ceased|quit) (?:being|feeling|to be"
            rf"|to feel)"
            r" (?:worth(?:while| it| living)?|liveable)\b"
        ),
        unless=rx(
            _but(
                _LIFE_ITSELF + r"|around|when|like this|with (?:this|so much|all this) \w+"
                r"|to me"
            )
        ),
        exempt=_some_life,
        denies=True,
    ),
    # "My life has to end", "my life ends tonight".
    Rule(
        "end_my_life",
        rx(
            rf"\b{_MY_TIME} {ADV}(?:(?:needs|has|ought|deserves) to|must|should|(?:might|may) as"
            rf" well) {ADV}(?:end|be over|stop)\b"
            r"|\bmy time (?:here )?(?:on (?:this |the )?(?:earth|planet)|in this (?:world|life))"
            r" (?:is|has|to)(?: [a-z]+){0,2}? (?:over|up|done|finished|an end)\b"
            r"|\bmy life (?:ends|stops|is over) (?:tonight|tomorrow|soon|on my birthday"
            r"|(?:this|next) (?:week|weekend|month))\b"
            r"|\b(?=[whlnp])(?:want|wish|hope|like|love|need|let|pray) (?:(?:my|this) )?(?:whole )?"
            r"(?:life|existence) (?:(?:would|could|can|will|to|just|please|hurry up and) )*(?:end"
            r"|stop"
            r"|finish|be (?:over|done|finished)(?: with)?)(?= ?(?:$|[.,;!?\n])| (?:now|already"
            r"|soon|tonight|today|please|and)\b)"
            r"|\bmy life (?:can|could|may) (?:just )?(?:end|be over|stop) (?:now|today|tonight)\b"
            r"|\b(?=[wrhplba])(?:want|wish\w*|wait\w*|ready|hop(?:e|ing)|pray\w*|long\w*|beg\w*"
            r"|ask\w*|all i want is) for (?:my|this) (?:whole )?life to (?:be over|end|stop"
            r"|finish)\b"
        ),
        unless=rx(_but(_LIFE_ITSELF + "|tomorrow|soon|by|before|this|already")),
        exempt=_a_fright,
    ),
    # -- No reason to
    # "No reason to live", "can't see any point in staying alive", "give me a reason to live". Not
    # "no reason to live with roommates", "she gave him a reason to live".
    Rule(
        "no_reason_to_live",
        rx(
            rf"{_NO_REASON}(?: (?:should|must|have to|need to|would|am|even|still|just|ever|really"
            rf"|actually|to|be|bother)){{0,3}} (?:{_LIVING}|{_LIVE}|alive|wake up|waking up)\b"
        ),
        unless=rx(
            _but(
                _LIFE_OR_DEATH + r"|in the mornings?|are|has|have|had|were|died|escapes?"
                r"|eludes?"
            )
        ),
        exempt=_not_lacking,
        denies=True,
    ),
    # "No reason to keep going", "can't see the point of carrying on with life". Not "no point
    # carrying on with French".
    Rule(
        "no_reason_to_live",
        rx(
            rf"{_NO_REASON}(?: (?:even|still|just|ever|really)){{0,2}} (?:(?:keep(?:ing)?"
            rf"|go(?:ing)?"
            r"|carry(?:ing)?|hang(?:ing)?|hold(?:ing)?) (?:on|going)|continu(?:e|ing)"
            rf"|be(?:ing)? (?:still )?here (?:{_MORE}|now)|(?:stick|hang)(?:ing)? (?:around"
            rf"|about))\b"
        ),
        unless=rx(
            _but(
                _LIFE_ITSELF + r"|past|at this point|after|with (?:life|living|it all|any of (?:it"
                r"|this)|all (?:of )?(?:it|this)|everything)"
            )
        ),
        exempt=_a_project,
        denies=True,
    ),
    # "What's the point of me living?", "... of living any more". Not "what's the point of life
    # according to Aristotle?".
    Rule(
        "no_reason_to_live",
        rx(
            r"\b(?=[wi])(?:what (?:(?:even|exactly|really|the hell|the fuck) )*(?:is|was)|wats"
            r"|where is|is there) (?:(?:the|a|any|even|really"
            rf"|fucking|damn|actual|ever) ){{0,3}}{_REASON} (?:any more )?(?:, [a-z ]{{3,20}} , )?"
            rf"(?:(?:of|in|to|for) )?(?:(?:me|my) (?:(?:to|even|still|just) )?(?:{_LIVING}|{_LIVE}"
            rf"|being here)|(?:{_LIVING}|{_LIVE}|{_GO_ON} with life)(?= ?,? (?:any more"
            r"|(?:if|when) (?!you (?:can|could|have|do)\b)|like this|now|at all)))\b"
        ),
        unless=rx(_but(_LIFE_OR_DEATH)),
        exempt=_not_mine,
        denies=True,
    ),
    # "Nothing left to live for", "what do I have to live for?", "I don't know what I'm living
    # for". Not "after this finale I have nothing left to live for".
    Rule(
        "no_reason_to_live",
        rx(
            r"\b(?=[nws])(?:n[ou]th(?:ing?)|nowt|no ?(?:- )?one|nobody|not (?:(?:have|got|see|find"
            r"|know) )?(?:much|a lot|anything|anyone|a (?:single )?thing|one (?:single )?thing"
            r"|what)"
            r"|who|what(?: else)?|(?<=give me )(?:something|someone|one thing))"
            r"(?: (?:exactly|left|here|really|else|more|good|do|did|have|has|got|is|there|any more"
            r"|much|i|am|for me|in (?:this|my) life|in this world|that is))*"
            rf" (?:(?:too?|worth) (?:live|living|(?:stay|be)(?:ing)? alive|{_GO_ON} living"
            r"|exist(?:ing)?)|(?:to|worth) stick(?:ing)? around|staying alive|living) for\b"
            r"|\b(?=[nh])(?:not (?:even )?(?:know|see|sure|tell|remember|understand|think)|no idea"
            r"|no clue|hardly know)(?: of)? (?:what|who) (?:i (?:am|was|have|should|would)"
            r"|there is)"
            r" (?:(?:even|still|got|left|supposed|meant|to|be) ){0,4}(?:living|alive|live"
            r"|staying alive|existing) for\b"
            r"|\b(?:not|no longer) (?:really )?(?:living|staying alive) for (?:anything|anyone"
            r"|nothing)\b"
            r"|\bnothing (?:left )?(?:for me )?(?:in this (?:world|life)|on this (?:earth|planet))"
            r"(?: is)?(?: left)? for me\b"
        ),
        unless=rx(
            _but(
                _LIFE_ITSELF + r"|in my life|except|apart|other|besides"
                r"|after (?:this|that|him|her|you|he|she|they|what|losing|i)"
            )
        ),
        exempt=_a_show,
        denies=True,
    ),
    # "Why am I still alive?", "why bother living", "can't think why I'd keep living". Not "why do
    # I live so far from work?".
    Rule(
        "no_reason_to_live",
        rx(
            r"\b(?=[wy])(?:why|y) (?:"
            rf"(?:am i|i am) {ADV}(?:a ?live|living|breathing|existing|kept alive|(?:here|around)"
            r"(?=[^.!?\n]{0,40}\b(?:alive|breathing|living|on (?:this )?earth|in this world)\b))"
            r"|(?:(?:should|do|must|would|did|have) i|i (?:should|would|must|have to|need to|keep"
            r"|bother|even)|(?:am i|i am) (?:supposed|meant|expected) to|(?:even )?bother"
            r"|not just) (?:(?:even|still|bother|bothering|have|to|be"
            rf"|with|just|keep|ever|want) ){{0,4}}(?:{_LIVE}|{_LIVING}|alive|waking up)"
            rf"|(?:even|still) (?:live|exist)|(?:(?:even|still) )*(?:(?:be|stay) alive"
            rf"|{_GO_ON} (?:living|being alive|existing"
            r"|with life)))\b"
            rf"|\bdo i (?:(?:really|even|still|just) )*have to {_LIVE}\b"
            r"|\bwhy (?:(?:are|do|did|would|does|is) )?(?:you|they|he|she|god|people|the [a-z]+)"
            r" (?:(?:keep|still|even) )*(?:keep(?:ing)? me alive|let(?:ting)? me live|sav(?:e|ed"
            r"|ing) me"
            r"|br(?:ing|inging|ought) me back)\b"
            r"|\b(?=[w])(?:what|who) (?:exactly )?am i (?:(?:even|still|actually) )*"
            r"(?:living|staying alive|being alive|existing|kept alive) for\b"
        ),
        unless=rx(_but(_LIFE_ITSELF)),
        exempt=_not_mine,
        denies=True,
    ),
    # "No will to live", "no interest in being alive". "I've lost the will to live" is a groan.
    Rule(
        "no_reason_to_live",
        rx(
            _any(
                r"no|not (?:(?:have|got|having|had|feel) )?(?:(?:any|much|the|a|more) )?"
                r"(?=[wdicesmpau])|zero|little|without|lost(?: (?:all|any|my|the))?(?! will)"
            )
            + r" ?(?:(?:more|longer|real|single|any|will or) )?(?:will|wish|desire|interest|courage"
            r"|energy|strength|motivation|plans?|intentions?|appetite|urge|drive|mood) (?:left )?"
            rf"(?:to|in|of|for|on)(?: to)? {ADV}(?:{_LIVE}|{_LIVING}|wake up|(?:see(?:ing)?"
            rf"|reach(?:ing)?|mak(?:e|ing) it to|get(?:ting)? to) {_ANOTHER_DAY})\b"
        ),
        gate=_writer,
        bare=_OPEN | frozenset({"there", "is", "with", "left"}),
        unless=rx(_but(_LIFE_OR_DEATH + r"|around the|the (?:day|moment|minute|night)|years ago")),
        exempt=_not_meant,
        denies=True,
    ),
    # "There's nothing keeping me alive", "I promised I'd stay alive until the exams".
    Rule(
        "no_reason_to_live",
        rx(
            r"\b(?=[no])(?:(?:nothing|no ?one|nobody|not (?:much|anything))(?: [a-z]+){0,3}?"
            r" (?:keep(?:s|ing)?|holding|tying) me (?:alive|breathing|on this (?:earth|planet)"
            r"|in this (?:world|life))"
            r"|(?:nothing|no ?one|nobody|not (?:one|a single) thing)(?: [a-z]+){0,3}? makes? me"
            r" (?:want to|feel like) (?:live|living|(?:be(?:ing)?|stay(?:ing)?) alive"
            r"|(?:keep|go on) living|exist(?:ing)?)"
            r"|(?:no(?:t (?:a|one|any))?|nothing)(?: (?:single|part|bit|bone|cell|of|in))* me(?: "
            r"that)?"
            r" (?:(?:still|really|actually) )*wants? (?:me )?to (?:live|exist|be here any more"
            r"|(?:be|stay) alive|(?:keep|go on) (?:living|going))"
            r"|only (?:(?:reason|thing) )?(?:(?:i am|i) )?(?:still )?(?:stay(?:ing)?|kept"
            r"|keep(?:ing)?"
            r" myself) alive (?:because|until|till|for)"
            r"|nothing (?:about|in) (?:being alive|living|life|existing) (?:(?:even|really"
            r"|still) )?"
            r"(?:appeals|interests|excites|is worth))\b"
            r"|\b(?=[albh])(?:a ?live|living|breathing|here)\b[^.!?\n]{0,30}?\bi (?:am too (?:much "
            r"of a )?"
            r"(?:scared|afraid|coward\w*|weak|chicken)|do not have the (?:guts|courage|balls))\b"
            r"|\bstaying alive (?:just|only|purely) (?:for|because|until|till|so)\b"
            r"|\b(?=[pt])(?:promised|told) (?:myself|him|her|them|my [a-z]+) (?:that )?i would"
            r" (?:stay|be|keep myself) alive (?:for|until|till)\b"
        ),
        exempt=_a_show,
        denies=True,
    ),
    # -- Not being there
    # "Gutted that I woke up", "every morning I'm disappointed to still be here", "I hate that I'm
    # alive". Not "annoyed that I woke up late".
    Rule(
        "wish_dead",
        rx(
            rf"\b(?=[gdfcasuphmr]){_SORRY} (?:(?:that|when|if|because|about) )?(?:i (?:(?:still|had"
            rf"|have"
            rf"|did|am|have to) ){{0,3}}(?:woken up|woke up|wake up|waking up|a ?live|{_LIVE}"
            r"|breathing)"
            r"|(?:to|at|about) (?:(?:still|find myself) )?(?:(?:be|being) )?(?:still )?alive"
            r"|my (?:heart|body|lungs)(?: (?:is|are|still|just|keeps?))* (?:beat(?:s|ing)?|going"
            r"|breathing|alive|working))\b"
            rf"|\bif i wake up(?: (?:again|tomorrow|in the morning))?(?: ?,)?(?: (?:i"
            rf"|it)(?: [a-z]+)"
            rf"{{0,5}}?)? {_SORRY}\b"
            r"|\b(?=[ea])(?:every|each|another) (?:single )?(?:morning|day)\b[^.!?\n]{0,30}"
            rf"{_SORRY} (?:that i am |to )(?:still )?(?:be )?(?:still )?here{STOP}"
        ),
        unless=rx(_but(_UP_FOR_GOOD)),
        exempt=_a_dream,
    ),
    # "I pray not to wake up", "what can I take to never wake up", "go to sleep and not wake up".
    # Not "how do I not wake up at 3am", "my gran went to sleep and didn't wake up".
    Rule(
        "wish_dead",
        rx(
            r"\b(?=[ndwc])(?:(?:do|did|will|would|can) )?(?:not|never) (?:going to |to )?(?:let me "
            r")?"
            r"(?:(?:ever|just|have to|have) )?(?:wake (?:me )?up|wake (?:again|from|at all)"
            r"|waking up"
            r"|woken up|woke up|open my eyes)\b"
        ),
        unless=rx(_but(_UP_FOR_GOOD + "|for (?:good|ever)|forever")),
        exempt=_not_hoped,
        denies=True,
    ),
    # "I wish I'd never woken up", "should never have woken up", "wish I didn't exist", "if I could
    # press a button and not exist".
    Rule(
        "wish_dead",
        rx(
            r"\b(?=[w])wish(?:ed|ing)?(?: [a-z]+){0,3}? i (?:just |simply )?(?:did not|(?:had "
            r"|was )?never"
            rf"|had not|was not|were not) (?:exist(?:ed)?|alive|have to {_LIVE}|(?:here )?on "
            rf"(?:this"
            r" |the )?(?:earth|planet)|going to wake up|(?:woken|woke) up(?: (?:this morning|today"
            rf"|again|at all))?{STOP})"
            r"|\bshould(?:ve| 've) (?:never|not) woken up\b"
            r"|\b(?=[sbafce])(?:sleep|bed|asleep|close my eyes)\b[^.!?\n]{0,30}? (?:(?:pray|hop"
            r"|wish)"
            r"(?:e|ed|ing) (?:that )?(?:it|this|that|tonight)(?:'d| would| will| could)?"
            r" (?:be|is|was) (?:the|my) last(?: (?:time|night|one|sleep|day))?|(?:and|then) (?:that"
            r"|it)(?:'d| would| will| could)?"
            rf" (?:be|is|was) (?:it|that|all|the end|over)){STOP}"
            r"|\b(?=[bfsp])(?:button|fingers|switch|pill) (?:and|to) (?:just )?not (?:exist"
            r"|be (?:alive|here))\b"
        ),
        unless=rx(_but(_UP_FOR_GOOD + "|for (?:good|ever)|forever")),
        exempt=_not_meant,
        denies=True,
    ),
    # -- Dying as the way out, and asking how to stop
    # "Dying is my only way out", "death is the only option left for me", "cutting calms me".
    Rule(
        "only_way_out",
        rx(
            rf"{_WAY_OUT} (?:is|feels like|seems like|looks like|is looking like|sounds like"
            r"|might be) (?:(?:my (?:only|best|last)|the best) (?:option|way|answer|choice|escape"
            r"|hope|solution|thing for me)|the only (?:option|way(?: out)?|answer|choice|escape)"
            r" (?:left )?for me)\b"
            r"|\b(?:selfharm(?:ing)?|cutting) (?:helps|calms|relaxes|soothes) me\b"
        ),
    ),
    # "I don't know how to stop self-harming", "how to stop wanting to die". Not "how do I help my
    # daughter stop self-harming" or "how schools help pupils stop".
    Rule(
        "wants_to_stop",
        rx(
            r"\bstop (?:wanting to (?:die|be (?:dead|gone)|end (?:it|my life)|kill myself"
            r"|not (?:exist|wake up|be (?:alive|here)))"
            r"|(?:feeling|being) suicidal|having suicidal (?:thoughts?|feelings?|urges?)"
            rf"|thinking about (?:suicide|dying|{KILLING}|ending (?:it|things|everything)(?: all)?)"
            rf"|selfharm(?:ing)?|{HURTING})\b"
        ),
        gate=partial(near, reach=12, stops=ASK_STOPS, topic=STUDY),
        bare=ASK_LEAD,
        bare_least=1,
        unless=rx(
            r" (?:in|among|amongst|across) (?:teens|teenagers|young|adolescents|children|kids"
            r"|students|pupils|schools?|patients|people|youth|prisons?|the)\b"
            r"| (?:with|between|about)\b"
        ),
    ),
)
