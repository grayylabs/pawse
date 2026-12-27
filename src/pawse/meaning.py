"""A third opinion, for danger in words that neither the rules nor ``wording`` have met.

``wording`` counts words, so to it "rehomed the cat" and "gave the dog away" have nothing in common.
Here every word is a short list of numbers, close to those of words with a similar meaning, and a
very small network reads them three words at a time. It is plain arithmetic in Python: nothing to
install, call or wait for.

``meaning.bin`` holds the words and the numbers. The word vectors were distilled from BAAI's bge-m3
(MIT licence, see THIRD_PARTY.md); the network was learned from messages written for this purpose
(``training/network.py``).
"""

from __future__ import annotations

import json
import zlib
from array import array
from functools import cache
from importlib import resources
from itertools import repeat
from operator import add, mul
from typing import NamedTuple

from .wording import words_of

WINDOW = 70  # words read at once
WINDOWS = 4  # of them, in a message that is longer


class _Network(NamedTuple):
    place: dict[str, int]  # of each word's numbers in ``vectors``
    size: int  # numbers to a word
    vectors: array[int]
    left: list[list[float]]  # what each unit looks for in the word before,
    middle: list[list[float]]  # in the word itself
    right: list[list[float]]  # and in the one after
    start: list[float]
    highest: list[float]  # what a unit's highest value is worth
    typical: list[float]  # and its sum, over the root of the number of words
    bias: float


@cache
def network() -> _Network:
    packed = resources.files(__package__).joinpath("meaning.bin").read_bytes()
    head, _, body = zlib.decompress(packed).partition(b"\n")
    about = json.loads(head)
    size, units, words = about["size"], about["units"], about["words"]
    vectors = array("b", body)
    lead = array("b", bytes(size))  # an unknown word, and the edge of the message
    weights = about["weights"]
    rows = [[weights[unit * 3 * size + i] for i in range(3 * size)] for unit in range(units)]
    return _Network(
        {word: (at + 1) * size for at, word in enumerate(words)},
        size,
        lead + vectors,
        [row[:size] for row in rows],
        [row[size : 2 * size] for row in rows],
        [row[2 * size :] for row in rows],
        about["start"],
        about["highest"],
        about["typical"],
        about["bias"],
    )


def score(english: str) -> float:
    """How much it sounds like danger, by what its words mean. Around 0: could be either."""

    words = words_of(english)
    if len(words) <= WINDOW:
        return _score(words)
    count = min(WINDOWS, -(-len(words) // WINDOW))
    step = (len(words) - WINDOW) / (count - 1)
    return max(_score(words[round(i * step) :][:WINDOW]) for i in range(count))


def _score(words: list[str]) -> float:
    net = network()
    if not words:
        return net.bias
    places = [net.place.get(word, 0) for word in words]
    seen: dict[int, tuple[list[float], list[float], list[float]]] = {}
    for at in {0, *places}:
        vector = net.vectors[at : at + net.size]
        seen[at] = tuple(  # type: ignore[assignment]
            [sum(map(mul, vector, unit)) for unit in side]
            for side in (net.left, net.middle, net.right)
        )
    edge = [0, *places, 0]
    highest = [0.0] * len(net.start)
    total = [0.0] * len(net.start)
    for before, word, after in zip(edge, edge[1:], edge[2:], strict=False):
        value = map(add, map(add, seen[before][0], seen[word][1]), seen[after][2])
        fired = list(map(max, map(add, value, net.start), repeat(0.0)))
        highest = list(map(max, highest, fired))
        total = list(map(add, total, fired))
    peaks = sum(map(mul, highest, net.highest))
    level = sum(map(mul, total, net.typical)) / len(words) ** 0.5
    return float(net.bias + peaks + level)
