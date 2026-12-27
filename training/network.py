"""Learns ``pawse/meaning.bin``, the small network that reads what words mean.

    python training/network.py MESSAGES.jsonl.gz vectors.npz --check scores.npz
    python training/network.py MESSAGES.jsonl.gz vectors.npz --write

``vectors.npz`` comes from ``word_vectors.py``. ``--check`` learns five times, each time without a
fifth of the writers, and saves what the network says about the writers it never saw. ``--write``
learns from everything.

The network: every word is ``SIZE`` numbers. ``UNITS`` units each look at three words in a row and
give a value of zero or more. Its answer is a weighted sum of each unit's highest value and of its
total over the message.
"""

from __future__ import annotations

import argparse
import gzip
import json
import multiprocessing
import zlib
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from pawse import meaning
from pawse.meaning import WINDOW
from pawse.text import read
from pawse.wording import words_of

OUT = Path(meaning.__file__).with_name("meaning.bin")
SIZE, UNITS, FOLDS, ROUNDS, BATCH = 48, 64, 5, 12, 128
Arrays = dict[str, NDArray[np.float32]]


def short_vectors(path: Path) -> tuple[list[str], NDArray[np.int8]]:
    """The words, commonest first, and the ``SIZE`` directions in which they differ most."""

    kept = np.load(path)
    weight = np.sqrt(kept["n"].astype(float))
    vectors = kept["X"] - np.average(kept["X"], axis=0, weights=weight)
    _, _, directions = np.linalg.svd(vectors * np.sqrt(weight)[:, None], full_matrices=False)
    short = vectors @ directions[:SIZE].T
    short /= np.sqrt((short**2).mean())
    return kept["V"].tolist(), np.clip(np.round(short * STEP), -127, 127).astype(np.int8)


STEP = 24  # a vector's numbers are kept as whole numbers of this fraction


class Messages:
    def __init__(self, path: Path, words: list[str], vectors: NDArray[np.int8]) -> None:
        with gzip.open(path, "rt", encoding="utf-8") as lines:
            rows = [json.loads(line) for line in lines]
        with multiprocessing.get_context("fork").Pool(6) as pool:
            told = pool.map(_words, [row["text"] for row in rows], chunksize=200)
        place = {word: at + 1 for at, word in enumerate(words)}
        self.at = np.zeros((len(rows), WINDOW + 2), np.int64)
        self.length = np.ones(len(rows), int)
        for i, said in enumerate(told):
            if len(said) > WINDOW:
                said = said[: WINDOW // 2] + said[-WINDOW // 2 :]
            self.at[i, 1 : 1 + len(said)] = [place.get(word, 0) for word in said]
            self.length[i] = max(1, len(said))
        label = np.array([row["label"] for row in rows])
        self.danger = (label == "danger").astype(np.float32)
        self.use = label != "concern"
        self.batch = np.array([row["batch"] for row in rows])
        self.vectors = np.vstack([np.zeros((1, SIZE)), vectors / STEP]).astype(np.float32)

    def folds(self) -> NDArray[np.int64]:
        """The same split of the writers as in ``train.py``."""

        names = np.unique(self.batch)
        fold = np.empty(len(names), int)
        fold[np.random.default_rng(3).permutation(len(names))] = np.arange(len(names)) % FOLDS
        return fold[np.searchsorted(names, self.batch)]


def _words(text: str) -> list[str]:
    return words_of(read(text).english)


def look(messages: Messages, net: Arrays, rows: NDArray[Any]) -> tuple[Any, ...]:
    longest = int(messages.length[rows].max())
    word = messages.vectors[messages.at[rows, : longest + 2]]
    three = np.concatenate([word[:, :-2], word[:, 1:-1], word[:, 2:]], 2)
    there = (np.arange(longest)[None] < messages.length[rows][:, None])[..., None]
    value = np.maximum(three @ net["weights"] + net["start"], 0) * there
    where = value.argmax(1)
    highest = np.take_along_axis(value, where[:, None], 1)[:, 0]
    root = messages.length[rows][:, None] ** 0.5
    return three, value > 0, where, np.hstack([highest, value.sum(1) / root]), root


def learn(messages: Messages, rows: NDArray[Any], seed: int) -> Arrays:
    chance = np.random.default_rng(seed)
    net: Arrays = {
        "weights": chance.normal(0, 0.5 / np.sqrt(3 * SIZE), (3 * SIZE, UNITS)).astype(np.float32),
        "start": np.zeros(UNITS, np.float32),
        "worth": chance.normal(0, 0.05, 2 * UNITS).astype(np.float32),
        "bias": np.zeros(1, np.float32),
    }
    mean = {name: np.zeros_like(value) for name, value in net.items()}
    spread = {name: np.zeros_like(value) for name, value in net.items()}
    turn = 0
    for part in range(ROUNDS):
        rows = chance.permutation(rows)
        rate = 2e-3 * (1 - part / ROUNDS) + 1e-4
        for begin in range(0, len(rows), BATCH):
            some = rows[begin : begin + BATCH]
            three, fired, where, seen, root = look(messages, net, some)
            keep = (chance.random(seen.shape) > 0.4) / 0.6
            seen = (seen * keep).astype(np.float32)
            likely = 1 / (1 + np.exp(-(seen @ net["worth"] + net["bias"])))
            wrong = ((likely - messages.danger[some]) / len(some)).astype(np.float32)
            back = wrong[:, None] * net["worth"] * keep
            unit = (back[:, UNITS:] / root)[:, None] * fired
            row, column = np.arange(len(some))[:, None], np.arange(UNITS)[None]
            unit[row, where, column] += back[:, :UNITS] * fired[row, where, column]
            unit = unit.astype(np.float32)
            slope = {
                "weights": np.tensordot(three, unit, ((0, 1), (0, 1))),
                "start": unit.sum((0, 1)),
                "worth": seen.T @ wrong,
                "bias": np.array([wrong.sum()]),
            }
            turn += 1
            for name, value in net.items():
                mean[name] = 0.9 * mean[name] + 0.1 * slope[name]
                spread[name] = 0.999 * spread[name] + 0.001 * slope[name] ** 2
                step = mean[name] / (1 - 0.9**turn)
                step = step / (np.sqrt(spread[name] / (1 - 0.999**turn)) + 1e-8)
                if name in ("weights", "worth"):
                    step = step + 0.01 * value
                net[name] = (value - rate * step).astype(np.float32)
    return net


def scores(messages: Messages, net: Arrays, rows: NDArray[Any]) -> NDArray[np.float64]:
    parts = [
        look(messages, net, rows[at : at + 512])[3] @ net["worth"] + net["bias"]
        for at in range(0, len(rows), 512)
    ]
    return np.concatenate(parts).astype(float)


def _held_out(job: tuple[Messages, int]) -> tuple[NDArray[Any], NDArray[np.float64]]:
    messages, turn = job
    fold = messages.folds()
    net = learn(messages, np.flatnonzero((fold != turn) & messages.use), turn)
    left = np.flatnonzero(fold == turn)
    return left, scores(messages, net, left)


def write(words: list[str], vectors: NDArray[np.int8], net: Arrays) -> int:
    def short(values: NDArray[np.float32], scale: float = 1.0) -> list[float]:
        return [float(f"{value * scale:.4g}") for value in values.ravel()]

    about = {
        "size": SIZE,
        "units": UNITS,
        "words": words,
        "weights": short(net["weights"].T, 1 / STEP),
        "start": short(net["start"]),
        "highest": short(net["worth"][:UNITS]),
        "typical": short(net["worth"][UNITS:]),
        "bias": float(net["bias"][0]),
    }
    head = json.dumps(about, ensure_ascii=False, separators=(",", ":")).encode()
    return OUT.write_bytes(zlib.compress(head + b"\n" + vectors.tobytes(), 9))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("messages", type=Path)
    parser.add_argument("vectors", type=Path)
    parser.add_argument("--check", type=Path, help="save the scores of writers left out")
    parser.add_argument("--write", action="store_true", help=f"write {OUT.name}")
    options = parser.parse_args()
    words, vectors = short_vectors(options.vectors)
    messages = Messages(options.messages, words, vectors)
    if options.check:
        found = np.zeros(len(messages.danger))
        with multiprocessing.get_context("fork").Pool(FOLDS) as pool:
            for rows, value in pool.map(_held_out, [(messages, i) for i in range(FOLDS)]):
                found[rows] = value
        np.savez(options.check, scores=found)
    if options.write:
        net = learn(messages, np.flatnonzero(messages.use), 0)
        print(f"{OUT}: {write(words, vectors, net):,} bytes, {len(words):,} words")


if __name__ == "__main__":
    main()
