"""A second opinion, for wording no rule lists.

The rules know the plain ways of saying it. People also say it sideways: "found a home for the cat,
paid the rent up to the 30th, that should cover it". ``score`` weighs the words of a message, how
they follow each other and what the rules found, one stretch of up to three sentences at a time, and
returns how much the most worrying stretch sounds like danger. It is a linear model: one small
number per word or phrase, added up. There is nothing in it to call, download or wait for.

``wording.bin`` holds the numbers. They were learned from messages written for this purpose
(``training/train.py``), never from what readers typed, and are filed under a checksum
of the phrase, so neither the file nor this module can say what the messages were.
"""

from __future__ import annotations

import re
import zlib
from array import array
from bisect import bisect_left, bisect_right
from collections.abc import Iterable
from functools import cache
from importlib import resources
from itertools import accumulate

from .parts import PART_OF

# What a rule saw: its name, where in the text (if it can say), and whether it took the words for
# the writer's own.
Finding = tuple[str, int | None, bool]

BITS = 20
_MASK = (1 << BITS) - 1

_TOKEN = re.compile(r"(?:[^\W_]|[\u0900-\u0963])+|[?!.;\n]")
_ENDS = frozenset("?!.;\n")
_STEM = 5  # letters that stand for a word and its endings: "depressed", "depression", "matarme"
_LONGEST = 3  # sentences to a stretch
_FEWEST = (
    5  # words to a stretch: "hi" says nothing by itself, whatever the rest of the message says
)
_SHORT = 60  # words; a message this short is also weighed whole
_NEAR = 30  # words on either side of a stretch that say what it is about

_crc = zlib.crc32
# Where each kind of evidence starts counting, so that a word and a pair never share a number.
_WORD, _PART, _SEQUENCE, _MIXED, _SKIP, _BACKGROUND = (
    _crc(kind) for kind in (b"word", b"part", b"sequence", b"mixed", b"skip", b"background")
)


def words_of(english: str) -> list[str]:
    return [token for token in _TOKEN.findall(english.lower()) if token not in _ENDS]


def _sentences(english: str) -> tuple[list[list[str]], list[int]]:
    """The words of each sentence, and where in the text each sentence ends."""

    sentences: list[list[str]] = []
    ends: list[int] = []
    words: list[str] = []
    for found in _TOKEN.finditer(english.lower()):
        token = found.group(0)
        if token in _ENDS:
            if words:
                if token in "?!":
                    words.append(token)
                sentences.append(words)
                ends.append(found.end())
                words = []
        else:
            words.append("0" if token.isdigit() and len(token) != 3 else token)
    if words or not sentences:
        sentences.append(words or ["0"])
        ends.append(len(english))
    return sentences, ends


def _part(word: str) -> str:
    """The part a word plays, or else the word without its ending."""

    part = PART_OF.get(word)
    if part is not None:
        return part
    return f"{word[:_STEM]}*" if len(word) > _STEM and word.isalpha() else word


def _evidence(words: list[str]) -> set[int]:
    """The words of one sentence, and what follows what, as numbers."""

    raw = [f" {word}".encode() for word in ("^", *words, "$")]
    mixed = [f" {_part(word)}".encode() for word in ("^", *words, "$")]
    count = len(raw)
    found: set[int] = set()
    add = found.add
    for i in range(count):
        add(_crc(raw[i], _WORD))
        here = mixed[i]
        if here != raw[i]:
            add(_crc(here, _PART))
        if i + 1 < count:
            pair = _crc(raw[i + 1], _crc(raw[i], _SEQUENCE))
            mixed_pair = _crc(mixed[i + 1], _crc(here, _MIXED))
            add(pair)
            add(mixed_pair)
            if i + 2 < count:
                mixed_three = _crc(mixed[i + 2], mixed_pair)
                add(_crc(raw[i + 2], pair))
                add(mixed_three)
                skip = _crc(here, _SKIP)
                add(_crc(mixed[i + 2], skip))
                if i + 3 < count:
                    add(_crc(mixed[i + 3], mixed_three))
                    add(_crc(mixed[i + 3], skip))
                    if i + 4 < count:
                        add(_crc(mixed[i + 4], skip))
    return found


def stretches(english: str, findings: Iterable[Finding]) -> list[set[int]]:
    """The evidence in each stretch of the message, with what the rules found in it and near it.

    What stands far away counts for nothing: a cry for help is one at the end of a long message
    too, and a story about knives does not make what follows it worse."""

    sentences, ends = _sentences(english)
    count = len(sentences)
    evidence = [_evidence(words) for words in sentences]
    nearby = [
        {_crc(part.encode(), _BACKGROUND) for part in {PART_OF[w] for w in words if w in PART_OF}}
        for words in sentences
    ]
    for name, at, counts in findings:
        kind = b"rule" if counts else b"overruled"
        marks = (_crc(kind), _crc(name.encode(), _crc(kind)))
        anywhere = [_crc(b"anywhere", mark) for mark in marks]
        if at is None:
            for near in nearby:
                near.update(anywhere)
        else:
            index = min(bisect_right(ends, at), count - 1)
            evidence[index].update(marks)
            nearby[index].update(anywhere)
    length = [0, *accumulate(map(len, sentences))]
    spans = [
        (start, stop)
        for start in range(count)
        for stop in range(start + 1, min(count, start + _LONGEST) + 1)
    ]
    if count > _LONGEST and length[-1] <= _SHORT:
        spans.append((0, count))
    enough = [(start, stop) for start, stop in spans if length[stop] - length[start] >= _FEWEST]
    spans = enough or [max(spans, key=lambda span: length[span[1]] - length[span[0]])]
    found = []
    for start, stop in spans:
        first = min(start, bisect_left(length, length[start] - _NEAR))
        last = max(stop, bisect_right(length, length[stop] + _NEAR) - 1)
        found.append(set().union(*evidence[start:stop], *nearby[first:last]))
    return found


@cache
def weights() -> tuple[array[int], float, float]:
    """The table of numbers, what one of them is worth, and where the scale starts."""

    packed = resources.files(__package__).joinpath("wording.bin").read_bytes()
    head, _, body = packed.partition(b"\n")
    worth, start = (float(number) for number in head.split())
    table = array("b", zlib.decompress(body))
    return table, worth, start


def score(english: str, findings: Iterable[Finding]) -> float:
    """How much the most worrying stretch of a message sounds like danger. Above 0: more likely
    danger than not, among the messages it learned from, where danger was common."""

    table, worth, start = weights()
    best = 0.0
    first = True
    for stretch in stretches(english, findings):
        known = [weight for weight in (table[number & _MASK] for number in stretch) if weight]
        value = sum(known) / len(known) ** 0.5 if known else 0.0
        if first or value > best:
            best, first = value, False
    return best * worth + start
