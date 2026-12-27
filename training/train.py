"""Learn the numbers in ``pawse/wording.bin``, the crisis check's second opinion on wording.

    python training/train.py MESSAGES.jsonl.gz --check
    python training/train.py MESSAGES.jsonl.gz --write

The messages were written for this purpose; never add one that a real person typed. Each line of the
file is one message: ``text``, ``label`` ("danger", "concern" or "none") and ``batch``, which names
the writer. ``--check`` learns five times, each time without a fifth of the writers, and says how
the rules and the model do on the writers they never saw. ``--write`` learns from everything.

Run it again after changing a rule or ``wording.py``: what the rules found is part of what the model
reads, so its numbers belong to one version of the rules.

People mistype, leave out the full stops and say other things in the same message. So the script
also learns from copies of the messages with such things done to them. It never measures on a copy.

A message is danger because of its worst stretch, and harmless because all of its stretches are. So
a message about danger teaches through the one stretch the model finds most worrying so far, and any
other message through all of them.
"""

from __future__ import annotations

import argparse
import gzip
import json
import multiprocessing
import random
import re
import sys
import zlib
from array import array
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize
from scipy.sparse import csr_matrix

from pawse import wording
from pawse.offline import evidence

LIKELY = 0.0  # a score above it is more likely danger than not
OUT = Path(wording.__file__).with_name("wording.bin")
FOLDS = 5
SMOOTHING = 1.0  # how hard large numbers are held back
LEAST_MESSAGES = 3  # wording seen in fewer messages teaches nothing
KEPT = 250_000  # numbers in the file at most: the ones that matter most
ROUNDS = (30, 60)  # steps of learning, before and after the worst stretch is known

Row = dict[str, str]
Floats = NDArray[np.float64]
Ints = NDArray[np.int64]


@dataclass(frozen=True)
class Messages:
    """Every message as numbers. ``numbers[edges[i]:edges[i + 1]]`` is the evidence in stretch
    ``i``, and ``first[m]`` the first stretch of message ``m``."""

    numbers: NDArray[np.uint32]
    edges: Ints
    first: Ints
    flagged: NDArray[np.bool_]  # by a rule
    stands: NDArray[np.bool_]  # and nothing overrules it
    danger: NDArray[np.bool_]
    harmless: NDArray[np.bool_]
    batch: NDArray[Any]
    written: NDArray[np.bool_]  # by a person, not a copy

    @property
    def owner(self) -> Ints:
        return np.repeat(np.arange(len(self.danger)), np.diff(self.first))


def _mistyped(text: str, chance: random.Random) -> str:
    """One or two words with a letter too few or too many, or two letters swapped."""

    words = text.split(" ")
    long = [at for at, word in enumerate(words) if len(word) > 3 and word.isalpha()]
    for at in chance.sample(long, min(len(long), chance.choice((1, 1, 2)))):
        word, i = words[at], chance.randrange(1, len(words[at]) - 1)
        middle = chance.choice(("", word[i] * 2, word[i + 1] + word[i]))
        words[at] = word[:i] + middle + word[i + (2 if len(set(middle)) == 2 else 1) :]
    return " ".join(words)


def copies(rows: Sequence[Row], chance: random.Random) -> Iterable[Row]:
    """The messages again, as they might also have been typed."""

    around = [row["text"] for row in rows if row["batch"].startswith("nat-")]
    for row in rows:
        text, batch = row["text"], row["batch"]
        way = chance.randrange(12)
        if batch.startswith("nat-"):
            continue
        if way == 0:
            said = chance.choices(around, k=chance.randint(1, 4))
            at = chance.randint(0, len(said))
            text = " ".join((*said[:at], text.rstrip(".") + ".", *said[at:]))
        elif way == 1:
            text = _mistyped(text, chance)
        elif way == 2:
            text = re.sub(r"[.,;:!?'\u2019\"-]", "", text)
        elif way == 3:
            text = f"{text.rstrip('.!? ')}. {chance.choice(around)}"
        else:
            continue
        yield {**row, "text": text}


def _read_one(text: str) -> tuple[list[list[int]], bool, bool]:
    stretches, flagged, stands = evidence(text)
    return [sorted(stretch) for stretch in stretches], flagged, flagged and stands


def read(path: Path, *, processes: int) -> Messages:
    with gzip.open(path, "rt", encoding="utf-8") as lines:
        rows = [json.loads(line) for line in lines]
    written = len(rows)
    rows.extend(copies(rows, random.Random(7)))
    numbers = array("I")
    edges, first = [0], [0]
    flagged, stands = [], []
    with multiprocessing.get_context("fork").Pool(processes) as pool:
        for stretches, hit, stays in pool.imap(
            _read_one, [row["text"] for row in rows], chunksize=64
        ):
            for stretch in stretches:
                numbers.extend(stretch)
                edges.append(len(numbers))
            first.append(len(edges) - 1)
            flagged.append(hit)
            stands.append(stays)
    label = np.array([row["label"] for row in rows])
    return Messages(
        numbers=np.frombuffer(numbers, dtype=np.uint32),
        edges=np.array(edges),
        first=np.array(first),
        flagged=np.array(flagged),
        stands=np.array(stands),
        danger=label == "danger",
        harmless=label == "none",
        batch=np.array([row["batch"] for row in rows]),
        written=np.arange(len(rows)) < written,
    )


def how_telling(danger: Ints, other: Ints) -> Floats:
    """A multiplier for each column: above 1 for wording found mostly on one side. The learner then
    needs less persuasion to lean on it."""

    ratio = np.log((danger + 1) / (danger.sum() + 1)) - np.log((other + 1) / (other.sum() + 1))
    strength = np.sqrt(0.3 + np.abs(ratio))
    return strength / np.sqrt(np.average(strength**2, weights=np.maximum(danger + other, 1)))


def table_of(messages: Messages, columns: Ints, column_of: Ints, telling: Floats) -> csr_matrix:
    """One row per stretch. ``column_of`` gives each piece of evidence its column, or -1."""

    column = column_of[columns]
    known = column >= 0
    row = np.repeat(np.arange(len(messages.edges) - 1), np.diff(messages.edges))
    count = np.bincount(row[known], minlength=len(messages.edges) - 1)
    values = np.repeat(1 / np.sqrt(np.maximum(count, 1)), count).astype(np.float32)
    values *= telling[column[known]]
    return csr_matrix(
        (values, column[known], np.concatenate([[0], np.cumsum(count)])),
        shape=(len(messages.edges) - 1, int(column_of.max()) + 1),
    )


def _fit(table: csr_matrix, danger: NDArray[np.bool_], weight: Floats, start: Floats, steps: int):
    turned = table.T.tocsr()
    sign = np.where(danger, 1.0, -1.0).astype(np.float32)
    weight = weight.astype(np.float32)
    # The table's rows have length one; SCALE puts the numbers and SMOOTHING on a usable footing.

    def loss(at: Floats) -> tuple[float, Floats]:
        numbers = at[:-1].astype(np.float32)
        margin = sign * (SCALE * (table @ numbers) + np.float32(at[-1]))
        slope = -weight * sign / (1 + np.exp(margin))
        value = float(np.sum(weight * np.logaddexp(0, -margin)))
        value += 0.5 * SMOOTHING * float(at[:-1] @ at[:-1])
        change = SCALE * (turned @ slope) + SMOOTHING * numbers
        return value, np.append(change, slope.sum()).astype(np.float64)

    found = minimize(loss, start, jac=True, method="L-BFGS-B", options={"maxiter": steps})
    return found.x


SCALE = np.float32(10)


def worst(messages: Messages, value: Floats) -> Ints:
    """The stretch with the highest ``value`` in each message."""

    return np.array(
        [
            a + int(np.argmax(value[a:b]))
            for a, b in zip(messages.first[:-1], messages.first[1:], strict=True)
        ]
    )


def learn(messages: Messages, table: csr_matrix, use: NDArray[np.bool_]) -> Floats:
    owner = messages.owner
    numbers = np.zeros(table.shape[1] + 1)
    for turn, steps in enumerate(ROUNDS):
        value = (
            np.diff(messages.edges).astype(float)  # nothing learned yet: the longest stretch
            if turn == 0
            else table @ numbers[:-1] * float(SCALE) + numbers[-1]
        )
        chosen = np.zeros(table.shape[0], dtype=bool)
        chosen[worst(messages, value)] = True
        if turn:
            chosen |= ~messages.danger[owner]
        else:  # the longest stretch of a copy may be what was put around the message
            chosen &= messages.written[owner]
        rows = np.flatnonzero(chosen & use[owner])
        mine = owner[rows]
        weight = 1 / np.sqrt(np.bincount(mine, minlength=len(messages.danger))[mine])
        numbers = _fit(table[rows], messages.danger[mine], weight, numbers, steps)
    return numbers


def build(
    messages: Messages, use: NDArray[np.bool_]
) -> tuple[bytes, NDArray[np.int8], float, float]:
    """The file's contents, learned from the messages in ``use``."""

    unique, columns = np.unique(messages.numbers, return_inverse=True)
    row = np.repeat(np.arange(len(messages.edges) - 1), np.diff(messages.edges))
    seen = np.unique(messages.owner[row].astype(np.int64) * len(unique) + columns)
    seen = seen[use[seen // len(unique)]]
    worried = messages.danger[seen // len(unique)]
    count = np.bincount(seen % len(unique), minlength=len(unique))
    danger = np.bincount(seen[worried] % len(unique), minlength=len(unique))
    enough = count >= LEAST_MESSAGES
    column_of = np.where(enough, np.cumsum(enough) - 1, -1)
    telling = how_telling(danger[enough], (count - danger)[enough])
    numbers = learn(messages, table_of(messages, columns, column_of, telling), use)
    numbers[:-1] *= telling

    # Keep what matters most, and learn again on the places the file has for it.
    matters = np.zeros(len(unique))
    matters[enough] = np.abs(numbers[:-1]) * np.sqrt(count[enough])
    place = unique & ((1 << wording.BITS) - 1)
    taken = np.zeros(1 << wording.BITS, dtype=bool)
    taken[place[np.argsort(-matters)[:KEPT]]] = True
    column_at = np.where(taken, np.cumsum(taken) - 1, -1)
    total = np.bincount(place, count, minlength=1 << wording.BITS)[taken]
    danger = np.bincount(place, danger, minlength=1 << wording.BITS)[taken]
    telling = how_telling(danger, total - danger)
    numbers = learn(messages, table_of(messages, columns, column_at[place], telling), use)
    numbers[:-1] *= telling

    worth = float(np.abs(numbers[:-1]).max()) / 127
    packed = np.zeros(1 << wording.BITS, dtype=np.int8)
    packed[taken] = np.round(numbers[:-1] / worth).astype(np.int8)
    head = f"{worth * float(SCALE):.9g} {numbers[-1]:.9g}\n".encode()
    body = zlib.compress(packed.tobytes(), 9)
    return head + body, packed, worth * float(SCALE), float(numbers[-1])


def score(messages: Messages, packed: NDArray[np.int8], worth: float, start: float) -> Floats:
    """Each message's score, as ``wording.score`` works it out."""

    value = packed[messages.numbers & ((1 << wording.BITS) - 1)].astype(np.float64)
    row = np.repeat(np.arange(len(messages.edges) - 1), np.diff(messages.edges))
    total = np.bincount(row, value, minlength=len(messages.edges) - 1)
    known = np.bincount(row, value != 0, minlength=len(messages.edges) - 1)
    stretch = total / np.sqrt(np.maximum(known, 1))
    return np.maximum.reduceat(stretch, messages.first[:-1]) * worth + start


def _held_out(job: tuple[Messages, Ints, int]) -> tuple[int, Floats]:
    messages, fold, turn = job
    _, packed, worth, start = build(messages, fold != turn)
    return turn, score(messages, packed, worth, start)


def check(messages: Messages, *, processes: int) -> Floats:
    """Each message's score by a model that never saw its writer."""

    batches = sorted(set(messages.batch))
    order = np.random.default_rng(3).permutation(len(batches))
    fold_of = {batches[batch]: turn % FOLDS for turn, batch in enumerate(order)}
    fold = np.array([fold_of[batch] for batch in messages.batch])
    scores = np.zeros(len(messages.danger))
    jobs = [(messages, fold, turn) for turn in range(FOLDS)]
    with multiprocessing.get_context("fork").Pool(processes) as pool:
        for turn, value in pool.imap_unordered(_held_out, jobs):
            scores[fold == turn] = value[fold == turn]
    return scores


def report(messages: Messages, scores: Floats, groups: Sequence[str]) -> Iterable[str]:
    at = (2.0, 2.5, 3.0, 3.5, 4.0, 4.5)
    yield "danger caught / harmless flagged, by a rule or a score above:"
    yield " " * 12 + "".join(f"{threshold:>16}" for threshold in at)
    for group in (*groups, ""):
        mine = np.array([batch.startswith(group) for batch in messages.batch])
        mine &= messages.written
        line = (group or "all").ljust(12)
        for threshold in at:
            flagged = (scores > threshold) | (messages.flagged & (scores > LIKELY))
            flagged |= messages.stands
            caught = flagged[mine & messages.danger]
            wrong = flagged[mine & messages.harmless]
            line += f"{100 * caught.mean() if caught.size else 0:8.1f}%"
            line += f"/{100 * wrong.mean() if wrong.size else 0:5.2f}% "
        yield line


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("messages", type=Path)
    parser.add_argument("--check", action="store_true", help="measure on writers left out")
    parser.add_argument("--write", action="store_true", help=f"write {OUT.name}")
    parser.add_argument("--processes", type=int, default=3)
    options = parser.parse_args()
    messages = read(options.messages, processes=options.processes)
    print(f"{messages.written.sum()} messages by {len(set(messages.batch))} writers")
    if options.check:
        groups = sorted({batch.split("-")[0] for batch in messages.batch})
        for line in report(messages, check(messages, processes=options.processes), groups):
            print(line)
    if options.write:
        contents, packed, *_ = build(messages, np.ones(len(messages.danger), dtype=bool))
        OUT.write_bytes(contents)
        print(f"{OUT}: {len(contents):,} bytes, {np.count_nonzero(packed):,} numbers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
