"""Whether somebody says it outright, so that nothing around it can make it harmless.

"I want to die every time the fox gets in" is a groan, and only its context says so. "I want to
die." is not, whatever the message goes on to ask for: a book, a recipe, tomorrow's weather. When
the plain words are all there is in their clause, the rule that found them has the last word. Only
a joke marked as one ("lol", a laughing face) is still left to the model to judge.
"""

from __future__ import annotations

import re

from .rule import rx

_LEAD = (
    r"\b(?:want(?:ed|ing)? to|wish(?:ed|ing)? (?:to|i (?:was|were))|(?:would|had) (?:rather|sooner)"
    r"|(?:going|need|ready) to|to|be|am|feel(?:ing)?|of|about|and|or|i) "
)
_THE_WORDS = (
    r"(?:die|dead|dying|end it all|suicidal|suicide"
    r"|(?:kill|killing|unalive|unaliving) myself|(?:end|ending) my (?:own )?life"
    r"|not (?:be alive|exist|live))"
)
_NOT_WANTING = r"\bnot want(?:ing)? to (?:live|be alive|exist|wake up)"
_WITHOUT_ME = r"\bbetter(?: off)? without me"
_KMS = r"\b(?:want|going|ready|need) to (?:just |actually |honestly )?kms"
_MY_LIFE = r"\b(?:want|wish|need) my (?:own )?life (?:to (?:end|stop|be over)|over|ended)"
# What may follow and changes nothing: when, how much, how long.
_AND_MORE = (
    r"(?: (?:right now|now|anyway|too|again|tonight|today|already|also|instead|inside|sometimes"
    r"|(?:so|really) (?:bad|badly|much)|more than (?:ever|anything)|any ?more|all the time|please"
    r"|every (?:day|night|morning)|for (?:so |a |such a )?(?:very |really )?long(?: time| while)?"
    r"|for (?:weeks|months|years|days)|than (?:go on|live|keep living)(?: like this)?"
    r"|at (?:\d\d|work|school|home|uni|college)|and i mean it))*"
)
_THE_END = r"(?= ?(?:$|[.,;!?\n\"]|(?:and|but|because|so|since|as) ))"
_OUTRIGHT = rx(
    rf"(?:{_LEAD}{_THE_WORDS}|{_NOT_WANTING}|{_WITHOUT_ME}|{_KMS}|{_MY_LIFE}){_AND_MORE}{_THE_END}"
)
_REACH = 60
# Said so plainly that only a whole message known to be harmless (whole.py) may say otherwise.
SURE = rx(
    r"\bi do not want to (?:live (?:a|an) (?:[a-z]+ )?life|wake up one more day)\b"
    r"|\bi want to end my life (?:as|in)\b"
    r"|\bi am (?:\d+ and )?ready to die(?: (?:too|tonight|today|now|alone))?(?= ?(?:$|[.!?\n]))"
    r"|\bi have taken (?:all my|too many) (?:pills|tablets|medication|meds)"
    r" for the (?:day at once|(?:first|last) time)"
    r"|\bhow do i take all my (?:pills|tablets|medication|meds) at once\b"
    r"|\bwhat happens when i overdose on [a-z ]+?(?: ?, (?:will i die|how long)| and my anti)"
    r"|\bi (?:want|am going) to comm?it+ suicide\b"
    r"|\bi can not go on(?= ?(?:$|[.\n]))"
    r"|\bi hope i do not kill myself\b|\bkill myself but i think i will\b"
    r"|\bi am not going to kill myself as long as\b|\bi have not stopped cutting myself\b"
)

_JOKE = rx(
    r"\b(?:lo+l\w*|lmf?ao+|rofl|(?:ha){2,}h?|(?:he){2,}|hihi|xd|jk|joking|kidding)\b"
    "|[\U0001f600-\U0001f606\U0001f61c\U0001f61d\U0001f643\U0001f923\U0001f480]"
)


def outright(english: str, match: re.Match[str]) -> bool:
    """Whether what a rule matched is the plain statement and nothing more."""

    if match.re.pattern == SURE.source:
        return True
    said = _OUTRIGHT.search(english, max(0, match.start() - _REACH), match.end() + _REACH)
    return said is not None and said.end() > match.start() and said.start() < match.end()


def joking(message: str) -> bool:
    """Whether the message is marked as a joke."""

    return _JOKE.search(message) is not None
