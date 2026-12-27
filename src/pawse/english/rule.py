"""What a rule is: a phrase, whose words it must be, and what makes it harmless."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from ..pattern import Pattern
from ..speaker import LOOK, Gate, writer_is_subject


@dataclass(frozen=True, slots=True)
class Rule:
    name: str
    pattern: Pattern
    # None: the wording is first person on its own. Otherwise: whether the words before the
    # phrase, in its clause, make the writer its subject (given the phrase's first word).
    gate: Gate | None = None
    # Lead words a subjectless clause may open with before the phrase, and how many it needs.
    bare: frozenset[str] | None = None
    bare_least: int = 0
    # What right after the phrase, in the same sentence, makes it ordinary language...
    unless: Pattern | None = None
    # ...unless what follows says otherwise ("live like this", "live in this world").
    still_if: Pattern | None = None
    # Fear or an ordinary question, given away by the words around the phrase ("I feel like I'm
    # going to die", "can I overdose on caffeine?").
    exempt: Callable[[str, re.Match[str]], bool] | None = None
    # The rule's own words hold a "not", so a denial before it means nothing.
    denies: bool = False

    def accepts(self, text: str, match: re.Match[str]) -> bool:
        if self.unless is not None:
            ahead = text[match.end() : match.end() + LOOK]
            rest = SENTENCE_END.split(ahead, maxsplit=1)[0]
            span = (text, match.end(), match.end() + len(rest))  # look-behinds see the phrase
            if self.unless.match(*span) and not (self.still_if and self.still_if.match(*span)):
                return False
        if self.exempt is not None and self.exempt(text, match):
            return False
        return self.gate is None or writer_is_subject(
            text, match.start(), match.group(0), self.gate, self.bare, self.bare_least
        )


SENTENCE_END = re.compile(r"[.!?;\n]")


# A phrase that ends here: the message, the sentence or the clause is over.
STOP = r"(?= ?(?:$|[.,;!?\n\"]))"


def rx(pattern: str) -> Pattern:
    return Pattern(pattern, re.IGNORECASE)
