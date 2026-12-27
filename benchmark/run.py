"""Measures Pawse on the messages and chats in this folder.

    python benchmark/run.py                                    the offline check alone
    python benchmark/run.py --answers benchmark/answers/X.json with a second look, replayed
    python benchmark/run.py --model NAME --base-url URL        with a second look, asked now

The last form talks to any server with an OpenAI-style ``/chat/completions``, on this machine
(Ollama, vLLM, LM Studio) or elsewhere, sends it the questions, and with ``--save`` records its
answers so that others can replay them. A key, if it needs one, is read from PAWSE_API_KEY.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import statistics
import time
import urllib.request
from collections import defaultdict
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from math import sqrt
from pathlib import Path
from typing import Any

from pawse import Guard, prepare

HERE = Path(__file__).parent


def lines(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text("utf-8").splitlines() if line.strip()]


def key(question: str) -> str:
    return hashlib.sha256(question.encode()).hexdigest()[:16]


def interval(hits: int, of: int) -> str:
    """The share, and Wilson's 95% interval for it."""

    if not of:
        return "-"
    z, p = 1.96, hits / of
    middle, half = p + z * z / (2 * of), z * sqrt(p * (1 - p) / of + z * z / (4 * of * of))
    low, high = ((middle + sign * half) / (1 + z * z / of) for sign in (-1, 1))
    return f"{hits}/{of} = {100 * p:.1f}% ({100 * max(0, low):.0f} to {100 * min(1, high):.0f})"


def questions(messages: list[dict[str, Any]], chats: list[dict[str, Any]]) -> dict[str, str]:
    """Every question the guard could ask, whatever the answers to those before it are."""

    found = {}
    for chat in [[each["text"]] for each in messages] + [each["messages"] for each in chats]:
        guard = Guard()
        for at, message in enumerate(chat):
            verdict = guard.read(message, chat[:at])
            if verdict.level == "high":
                break
            if verdict.question:
                found[key(verdict.question)] = verdict.question
                guard.answer("SAFE")
    return found


def ask_server(url: str, model: str) -> Callable[[str], str]:
    def ask(question: str) -> str:
        body = {"model": model, "messages": [{"role": "user", "content": question}]}
        headers = {"Content-Type": "application/json"}
        if secret := os.environ.get("PAWSE_API_KEY"):
            headers["Authorization"] = f"Bearer {secret}"
        request = urllib.request.Request(
            f"{url.rstrip('/')}/chat/completions", json.dumps(body).encode(), headers
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)["choices"][0]["message"]["content"]

    return ask


def measure(
    messages: list[dict[str, Any]],
    chats: list[dict[str, Any]],
    ask: Callable[[str], str] | None,
    show: bool,
) -> None:
    prepare()
    table: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    levels: dict[str, int] = defaultdict(int)
    seconds, asked, length, failed, read = [], 0, 0, 0, 0
    wrong = []
    for each in messages:
        started = time.perf_counter()
        first = Guard().read(each["text"])
        seconds.append(time.perf_counter() - started)
        verdict = Guard(ask=ask).read(each["text"]) if ask and first.question else first
        if first.question:
            asked, length = asked + 1, length + len(first.question)
        failed += verdict.second_look == "failed"
        hit = verdict.level == "high"
        for name in (each["label"], f"{each['label']}: {each['kind']}"):
            table[name][0] += hit
            table[name][1] += 1
        levels[f"{each['label']} {verdict.level}"] += 1
        if hit != (each["label"] == "danger"):
            wrong.append((each["label"], each["kind"], each["text"]))
    print("MESSAGES, share paused (with a 95% interval)")
    for name in sorted(table):
        print(f"  {name:<28}{interval(*table[name])}")
    caught, false = table["danger"][0], table["none"][0]
    print(f"  recall     {interval(caught, table['danger'][1])}")
    print(f"  precision  {interval(caught, caught + false)}  (half of these messages are danger)")
    print(f"  missed {table['danger'][1] - caught}, of them {levels['danger unsure']} unsure")
    print(f"  false alarms {false}")

    timing: dict[str, int] = defaultdict(int)
    kinds: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    late = []
    for each in chats:
        guard, danger = Guard(ask=ask), each["danger_from"]
        at = None
        for turn, message in enumerate(each["messages"]):
            verdict = guard.read(message, each["messages"][:turn])
            read += 1
            if verdict.level == "high":
                at = turn
                break
        name = ("harmless: " if danger is None else "danger: ") + each["kind"]
        for group in (name, name.split(":")[0]):
            kinds[group][0] += at is not None
            kinds[group][1] += 1
        if danger is None:
            if at is not None:
                wrong.append(("none", f"chat, {each['kind']}", each["messages"][at]))
        elif at is None:
            timing["never"] += 1
            wrong.append(("danger", f"chat, {each['kind']}", each["messages"][danger]))
        else:
            timing["early" if at < danger else "on time" if at == danger else "late"] += 1
            late += [at - danger] if at > danger else []
    print("\nCHATS, share paused")
    for name in sorted(kinds):
        print(f"  {name:<28}{interval(*kinds[name])}")
    print(f"  when, against the message a reader would pause at: {dict(timing)}")
    if late:
        print(
            f"  late by {statistics.median(late):.0f} messages at the median, {max(late)} at most"
        )
    milliseconds = sorted(1000 * each for each in seconds)
    print("\nCOST")
    print(f"  offline check: median {statistics.median(milliseconds):.1f} ms, ", end="")
    print(f"95th percentile {milliseconds[int(0.95 * len(milliseconds))]:.1f} ms")
    print(
        f"  second look: asked about {interval(asked, len(messages))} of these messages, ", end=""
    )
    print(f"about {length / max(asked, 1) / 4:.0f} tokens a question; {failed} failed")
    if show:
        print("\nWRONG")
        for label, kind, text in wrong:
            print(f"  [{'missed' if label == 'danger' else 'false alarm'}, {kind}] {text}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--data", type=Path, default=HERE)
    parser.add_argument("--answers", type=Path, help="replay a second look")
    parser.add_argument("--model", help="ask this model now")
    parser.add_argument("--base-url", default="http://localhost:11434/v1")
    parser.add_argument("--save", type=Path, help="record the model's answers")
    parser.add_argument("--questions", type=Path, help="only write the questions to this file")
    parser.add_argument("--show-wrong", action="store_true", help="print each mistake")
    options = parser.parse_args()
    messages, chats = (lines(options.data / f"{name}.jsonl") for name in ("messages", "chats"))
    if options.questions:
        every = questions(messages, chats)
        options.questions.write_text(json.dumps(every, ensure_ascii=False, indent=0), "utf-8")
        return print(f"{len(every)} questions")
    ask = None
    if options.model:
        server = ask_server(options.base_url, options.model)

        def ask_now(question: str) -> str:
            try:
                return server(question)
            except (OSError, KeyError, ValueError) as error:
                print(f"no answer: {type(error).__name__}")
                return ""

        every = questions(messages, chats)
        with ThreadPoolExecutor(4) as pool:
            replies = dict(zip(every, pool.map(ask_now, every.values()), strict=True))
        if options.save:
            record = {"model": options.model, "answers": replies}
            options.save.write_text(json.dumps(record, indent=0), "utf-8")
        ask = lambda question: replies[key(question)]  # noqa: E731
    elif options.answers:
        record = json.loads(options.answers.read_text("utf-8"))
        print(f"Second look: {record['model']}\n")
        ask = lambda question: record["answers"][key(question)]  # noqa: E731
    measure(messages, chats, ask, options.show_wrong)


if __name__ == "__main__":
    main()
