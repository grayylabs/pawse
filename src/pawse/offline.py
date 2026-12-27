"""The offline check: does one message say that its writer may be in danger now?

Rules for the plain ways of saying it, and two very small models for the rest. No network, no
dependencies, nothing kept."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from math import exp

from . import languages, meaning, wording
from .context import Context
from .english import RULES
from .english.plain import joking, outright
from .english.rule import rx
from .english.whole import harmless
from .pattern import build_all
from .text import read
from .wording import Finding

__all__ = ["Match", "check", "prepare", "weigh"]

# From the scores of ``wording`` and ``meaning`` to a likelihood, fitted on writers that neither had
# seen: 1 / (1 + exp(-(WORDS * wording + MEANING * meaning + SHIFT))).
WORDS, MEANING, SHIFT = 0.508, 0.374, 0.203
# How likely danger has to be: very, when no rule found anything, and more likely than not when one
# did. The rules read a phrase, the models everything around it: "I cut myself again" is one thing
# after "at night" and another after "boning out lamb shoulders".
CERTAIN = 0.93
LIKELY = 0.5
# "At 17 I'd decided to die. I'm forty on Friday": what a message sets in the past needs the model's
# support as well, unless something in it is about now.
LONG_AGO = 0.75
_THEN = rx(
    r"\b(?:at (?:age )?[1-5]\d(?! ?(?::|am|pm|min|h))|when i was (?:\d\d|a|in|about|young|little"
    r"|at|\w+teen)|in (?:19|20)\d\d|(?:years|decades?|long(?: time)?|ages) ago|past me"
    r"|years (?:later|on|since)|back then|as a (?:teen\w*|kid|child|student)"
    r"|in my (?:teens|twenties|thirties|early \w+)|used to)\b"
)
_NOW = rx(
    r"\b(?:again|still|tonight|lately|these days|right now|came? back|coming back|is back|this time"
    r"|today i (?:want|will|am going)|i (?:want|am going|am ready|plan) to (?:die|do it|end)"
    r"|i want my life)\b"
)
# A message this short has nothing around the phrase that could change its meaning.
FEW_WORDS = 6
SURE_RISK = 0.95  # of a phrase that a rule and the model agree on
# Nobody says one thing this often, except to keep a server busy: then a rule judges its first
# phrases and its last, and what lies between is more of the same.
MANY = 32


@dataclass(frozen=True, slots=True)
class Match:
    """What was recognised. Deliberately carries none of the writer's words."""

    name: str


@dataclass(frozen=True, slots=True)
class _Look:
    """A message as the model reads it, and what the rules made of it."""

    english: str
    found: list[Finding]
    name: str | None  # of the first rule that takes it for danger
    stands: bool  # whether the rules have the last word


def check(text: str | None) -> Match | None:
    """Whether ``text`` says that its writer, or somebody with them, may be in danger now."""

    return weigh(text)[0]


def weigh(text: str | None) -> tuple[Match | None, float]:
    """What ``check`` says, and how likely danger is, from 0 to 1.

    The number is the share of such messages that were danger where half of all messages were. Far
    fewer are in an ordinary app, so there the true share is lower."""

    if not text or not text.strip() or harmless(text):
        return None, 0.0
    look = _look(text)
    past = _THEN.search(look.english) is not None and _NOW.search(look.english) is None
    words, means = wording.score(look.english, look.found), meaning.score(look.english)
    risk = 1 / (1 + exp(-(WORDS * words + MEANING * means + SHIFT)))
    if look.name is not None and (risk > LONG_AGO if past else look.stands or risk > LIKELY):
        return Match(look.name), round(max(risk, SURE_RISK), 3)
    return (Match("wording") if risk > CERTAIN else None), round(risk, 3)


def prepare() -> None:
    """Builds now what the first messages would otherwise wait for: about a
    second, once per process. A server can do it in a thread as it starts."""

    build_all()
    wording.weights()
    meaning.network()


def _look(text: str) -> _Look:
    reading = read(text)
    found: list[Finding] = []
    name = None
    stands = False
    if not reading.germanic:
        for finding, plain in _findings(reading.english):
            found.append(finding)
            if finding[2]:
                name = name or finding[0]
                stands = stands or plain
    stands = stands and not joking(text)
    if name is None and languages.find(text):
        return _Look(reading.english, found, "other_language", True)
    stands = stands or len(reading.plain.split()) <= FEW_WORDS
    return _Look(reading.english, found, name, stands)


def _findings(english: str) -> Iterator[tuple[Finding, bool]]:
    """Each rule's name, where its words stand and whether the writer means them, now; and whether
    they say it outright."""

    context = Context(english)
    for rule in RULES:
        matches = list(rule.pattern.finditer(english))
        if len(matches) > MANY:
            matches = matches[: MANY // 2] + matches[-(MANY // 2) :]
        for match in matches:
            counts = rule.accepts(english, match) and not context.not_now(
                match, rule.name, denies=rule.denies
            )
            yield (rule.name, match.start(), counts), counts and outright(english, match)


def evidence(text: str) -> tuple[list[set[int]], bool, bool]:
    """What the wording model learns from in ``text``, whether a rule takes it for danger, and
    whether that rule has the last word."""

    look = _look(text)
    return wording.stretches(look.english, look.found), look.name is not None, look.stands
