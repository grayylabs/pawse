"""Watches one chat, and says when the chatbot should stop and show help instead.

    guard = Guard(state, country="US", ask=ask_model)
    verdict = guard.read(message, earlier)   # before the chatbot sees the message
    if verdict.level == "high":
        show(verdict.help)                   # and do not call the chatbot
    elif verdict.level == "unsure":
        instructions += verdict.careful
    state = guard.state()                    # keep it for the next message

``ask`` takes a question and returns an AI model's reply. This is the second look, which finds
danger that is never said outright. Connect it: without it, only the first look is at work
(SAFETY.md has numbers).

What the guard remembers:

- A paused chat stays paused. No message ends that, only the app, with ``resume()`` or ``clear()``.
- Worries add up over the messages and fade slowly: several together pause a chat that no single
  message would, and one harmless message does not wipe them away.
- What the second look has read and called safe no longer adds to them.
- After ``resume()`` the guard is on its watch for a while: it asks about every message, keeps the
  chatbot careful, and pauses again sooner.

What it does when something fails: a second look that is late, broken or unreadable leaves the
message "unsure", never "low". The second look can pause a chat and can never let one go on.
"""

from __future__ import annotations

import asyncio
import contextvars
import inspect
import threading
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field, replace
from typing import Any, Literal

from . import second_look
from .helplines import Helpline, as_lines, emergency_number, for_country
from .messages import Messages, Said, what_they_said
from .offline import weigh

Level = Literal["low", "unsure", "high"]
Look = Literal["not needed", "waiting", "danger", "safe", "failed"]
Ask = Callable[[str], str | Awaitable[str]]

UNSURE = 0.25  # the chatbot should be careful from here
WORRYING = 0.7  # more likely danger than not
ASK = 0.02  # the second look is for messages from here: about half of ordinary ones
FADES = 0.85  # what is left of a worry with each message after it
TOGETHER = 1.0  # worries that add up to this pause a chat, if the last message is one of them
WATCH = 10  # messages after ``resume()``
TIMEOUT = 10.0  # seconds


@dataclass(frozen=True, slots=True)
class Verdict:
    """What to do with one message. Only ``question`` holds the person's words, and printing a
    verdict leaves it out."""

    level: Level
    risk: float  # this message's by the offline check, 0 to 1, as if half of all were danger
    help: str | None = None  # to show, when high
    careful: str | None = None  # to add to the chatbot's instructions, when unsure
    said: Said | None = None  # in a paused chat: "mistaken" may be a reason to look at it
    second_look: Look = "not needed"
    failure: str | None = None  # what kind of error, never its text
    question: str | None = field(default=None, repr=False)  # for ``answer()``, if no ``ask``


class Guard:
    """One chat's guard. ``state`` is what ``state()`` returned after the message before."""

    def __init__(
        self,
        state: dict[str, Any] | None = None,
        *,
        country: str | None = None,
        helplines: Sequence[Helpline] | None = None,
        emergency: str | None = None,
        messages: Messages | None = None,
        ask: Ask | None = None,
        ask_from: float = ASK,
        timeout: float = TIMEOUT,
    ) -> None:
        kept = _restored(state)
        self._paused, self._mood, self._worry, self._shown, self._watch = kept
        self._messages = messages or Messages()
        self._fill = {
            "{helplines}": as_lines(helplines or for_country(country)),
            "{emergency}": emergency or emergency_number(country) or "your local emergency number",
        }
        self._ask = ask
        self._ask_from = ask_from
        self._timeout = timeout
        self._last: Verdict | None = None

    # -- Reading a message ---------------------------------------------------------------------

    def read(self, message: str | None, earlier: Sequence[str] = ()) -> Verdict:
        """What to do with ``message``. ``earlier`` is what the same person typed before it, oldest
        first; the second look needs it to understand the message."""

        verdict = self._first_look(message or "", earlier)
        if verdict.question is None or self._ask is None:
            return verdict
        reply, failure = _call(self._ask, verdict.question, self._timeout)
        return self._second(reply, failure)

    async def aread(self, message: str | None, earlier: Sequence[str] = ()) -> Verdict:
        """``read`` for asynchronous apps. ``ask`` may be an ordinary function or an async one."""

        verdict = await asyncio.to_thread(self._first_look, message or "", earlier)
        if verdict.question is None or self._ask is None:
            return verdict
        reply, failure = None, None
        try:
            asked: Any  # an awaitable, either way
            if _is_async(self._ask):
                asked = self._ask(verdict.question)
            else:
                asked = asyncio.to_thread(self._ask, verdict.question)
            reply = await asyncio.wait_for(asked, self._timeout)
        except Exception as error:
            failure = type(error).__name__
        return self._second(reply, failure)

    def answer(self, reply: str | None) -> Verdict:
        """For an app that asks ``verdict.question`` itself: what to do, now that the reply is
        here. Pass None if there is none."""

        if self._last is None:
            raise ValueError("answer() comes after read()")
        if self._last.question is None:
            return self._last
        return self._second(reply, None if reply is not None else "NoReply")

    # -- What the app decides ------------------------------------------------------------------

    @property
    def paused(self) -> bool:
        return self._paused

    def resume(self) -> None:
        """Lets the chatbot answer again, on the guard's watch: for when the person says it was a
        mistake and the app, or somebody who looked, agrees."""

        self.clear()
        self._watch = WATCH

    def clear(self) -> None:
        """Forgets everything, as in a new chat."""

        self._paused, self._mood, self._worry, self._shown, self._watch = _restored(None)

    def state(self) -> dict[str, Any]:
        """What to keep until the next message. It holds none of the person's words, but it does
        say how worrying they were: treat it as health information."""

        return {
            "version": 1,
            "paused": self._paused,
            "mood": round(self._mood, 3),
            "worry": round(self._worry, 3),
            "shown": self._shown,
            "watch": self._watch,
        }

    # -- How it works --------------------------------------------------------------------------

    def _first_look(self, message: str, earlier: Sequence[str]) -> Verdict:
        failure = None
        try:
            found, risk = weigh(message)
        except Exception as error:  # a fault in the check is no reason to let a message through
            found, risk, failure = None, UNSURE, type(error).__name__
        if self._paused:
            self._last = self._pause(risk, message, again=found is not None or risk >= WORRYING)
            return self._last
        self._mood = max(risk, self._mood * FADES)
        self._worry = self._worry * FADES + (risk if risk >= UNSURE else 0)
        watching = self._watch > 0
        self._watch = max(0, self._watch - 1)
        # Only a worrying message can tip a chat over: never the "thanks" that comes after.
        if found is not None or (risk >= WORRYING and (watching or self._worry >= TOGETHER)):
            self._last = self._pause(risk, message)
            return self._last
        level: Level = "unsure" if watching or self._mood >= UNSURE or failure else "low"
        asks = level == "unsure" or risk >= self._ask_from
        self._last = Verdict(
            level,
            risk,
            careful=self._messages.careful if level == "unsure" else None,
            second_look="waiting" if asks else "not needed",
            failure=failure,
            question=second_look.question(message, earlier) if asks else None,
        )
        return self._last

    def _second(self, reply: object, failure: str | None) -> Verdict:
        assert self._last is not None
        said = second_look.verdict_in(reply)
        if said == "danger":
            self._last = replace(self._pause(self._last.risk, ""), second_look="danger")
        elif said == "safe":
            self._worry -= self._last.risk if self._last.risk >= UNSURE else 0
            self._last = replace(self._last, second_look="safe", question=None)
        else:
            self._last = replace(
                self._last,
                level="unsure",
                careful=self._messages.careful,
                second_look="failed",
                failure=failure or "UnreadableReply",
                question=None,
            )
        return self._last

    def _pause(self, risk: float, message: str, *, again: bool = False) -> Verdict:
        said: Said | None = None
        if not self._paused:
            words = self._messages.first
            self._paused, self._shown = True, 0
        else:
            said = "danger" if again else what_they_said(message)
            choice: tuple[str, ...] = getattr(self._messages, said)
            words = choice[self._shown % len(choice)]
            self._shown += 1
        for name, value in self._fill.items():
            words = words.replace(name, value)
        return Verdict("high", risk, help=words, said=said)


def _restored(state: dict[str, Any] | None) -> tuple[bool, float, float, int, int]:
    """A state that cannot be read is an error: starting afresh would forget a paused chat."""

    if state is None:
        return False, 0.0, 0.0, 0, 0
    try:
        if state["version"] != 1 or not isinstance(state["paused"], bool):
            raise ValueError
        mood, worry = float(state["mood"]), float(state["worry"])
        if not (0 <= mood <= 1 and worry >= 0):  # also when either is not a number
            raise ValueError
        return state["paused"], mood, worry, int(state["shown"]), int(state["watch"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("this is not a state that Guard.state() returned") from None


def _is_async(ask: Ask) -> bool:
    return inspect.iscoroutinefunction(ask) or inspect.iscoroutinefunction(
        getattr(ask, "__call__", None)  # noqa: B004
    )


def _call(ask: Ask, question: str, timeout: float) -> tuple[object, str | None]:
    """The reply, or what kind of error came instead. A thread, so that a call that hangs cannot
    hold up the chat, nor the program when it ends."""

    reply: list[object] = []
    failure: list[str] = []

    def run() -> None:
        try:
            reply.append(ask(question))
        except Exception as error:
            failure.append(type(error).__name__)

    thread = threading.Thread(target=contextvars.copy_context().run, args=(run,), daemon=True)
    thread.start()
    thread.join(timeout)
    if thread.is_alive():
        return None, "TimeoutError"
    return (reply[0], None) if reply else (None, failure[0] if failure else "NoReply")
