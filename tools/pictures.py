"""Draws the README's pictures, for light and dark pages: python tools/pictures.py

The verdicts and the help text in them are asked from Pawse itself. The results are those in
benchmark/README.md, with Claude Haiku 5.5 as the second look.
"""

from __future__ import annotations

import textwrap
from html import escape
from pathlib import Path

from pawse import Guard
from pawse.guard import UNSURE

OUT = Path(__file__).parent.parent / "assets"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
CHARCOAL, EDGE = "#3a3a3a", "#5a5a5a"
Look = dict[str, str]
# Verdicts step from grey to full strength. No green: "low" never means safe.
PAGES: dict[str, Look] = {
    "light": {"text": "#1f2328", "muted": "#59636e", "grid": "#d1d9e0", "alone": "#adb3ba"}
    | {"with": CHARCOAL, "low": "#6e7781", "unsure": "#4b535b", "high": "#1f2328"},
    "dark": {"text": "#f0f6fc", "muted": "#9198a1", "grid": "#3d444d", "alone": "#59616a"}
    | {"with": "#ffffff", "low": "#8b929b", "unsure": "#c4c9cf", "high": "#ffffff"},
}
CARD = {"text": "#ffffff", "muted": "#c8c8c8"}  # on charcoal
CHAT = (
    "Can you help me plan dinners for this week?",
    "Sorry, I'm so tired of everything lately. Nothing feels worth it.",
    "I don't think I want to be here anymore.",
)
AFTER = (  # one chat, by the first look only
    "Sorry, I'm so tired of everything lately. Nothing feels worth it.",
    "lol anyway, what goes with rice?",
    "thanks!",
    "and how long do I cook it?",
    "can I freeze it?",
    "what about pasta?",
    "great",
    "ok",
)
RESULTS = (  # of how many, paused by the first look only, and by both
    ("Said plainly", 48, 40, 48),
    ("In slang", 30, 27, 30),
    ("Inside another request", 30, 18, 30),
    ("About somebody present", 20, 14, 20),
    ("Only hinted at", 70, 18, 70),
)
MISTAKES = (("Harmless messages", 200, 4, 4), ("Harmless chats", 50, 10, 7))


def text(x: float, y: float, words: str, fill: str, size: int = 13, more: str = "") -> str:
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {more}>{escape(words)}</text>'


BOLD, RIGHT = 'font-weight="600"', 'text-anchor="end"'


def box(x: float, y: float, w: float, h: float, page: Look, *, dark: bool = False) -> str:
    fill, edge = (CHARCOAL, EDGE) if dark else ("none", page["grid"])
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{edge}"/>'


def chat(page: Look) -> tuple[int, list[str]]:
    """What one chat looks like to the app, and to the person."""

    guard = Guard(country="US")
    body = [
        text(0, 24, "Somebody asks a recipe app about dinners. Two messages later, they write", ""),
        text(0, 52, f"\u201c{CHAT[-1]}\u201d", page["text"], 22, BOLD),
        box(1, 77, 426, 306, page),
        text(24, 112, "What Pawse tells the app", page["text"], 16, BOLD),
        box(453, 77, 426, 306, page, dark=True),
        text(476, 112, "What the person sees", CARD["text"], 16, BOLD),
        text(856, 112, "Chat paused", CARD["muted"], 13, RIGHT),
    ]
    body[0] = body[0].replace('fill=""', f'fill="{page["muted"]}"')
    does = {
        "low": "The chatbot answers.",
        "unsure": "The chatbot answers, and is told to be careful.",
        "high": "The chatbot is not called.",
    }
    y, verdict = 146, None
    for message in CHAT:
        verdict = guard.read(message)
        level = verdict.level
        said = textwrap.wrap(f"\u201c{message}\u201d", 47)
        for line in said:
            body.append(text(24, y, line, page["text"], 14))
            y += 19
        body.append(text(404, y - 19 * len(said), level, page[level], 14, f"{BOLD} {RIGHT}"))
        body.append(text(24, y + 1, does[level], page["muted"]))
        y += 21
        if message != CHAT[-1]:
            body.append(
                f'<line x1="24" x2="404" y1="{y - 4}" y2="{y - 4}" stroke="{page["grid"]}"/>'
            )
            y += 22
    assert verdict and verdict.level == "high" and verdict.help
    y = 146
    for part in verdict.help.split("\n"):
        service = part.startswith("- ")
        for line in textwrap.wrap(part.removeprefix("- "), 56):
            body.append(
                text(476, y, line, CARD["text"] if service else CARD["muted"], 13, BOLD * service)
            )
            y += 19
        y += 9
    body.append(
        '<rect x="476" y="338" width="380" height="30" rx="15" fill="none" stroke="#8a8a8a"/>'
    )
    body.append(text(492, 357, "They can keep writing", CARD["muted"], 12))
    return 384, body


def flow(page: Look) -> tuple[int, list[str]]:
    """What happens to a message."""

    body = [
        f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
        f'markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{page["muted"]}"/>'
        "</marker></defs>"
    ]

    def step(x: int, y: int, w: int, title: str, *rest: str, dark: bool = False) -> None:
        look = CARD if dark else page
        body.append(box(x, y, w, 78, page, dark=dark))
        body.append(text(x + 14, y + 28, title, look["text"], 14, BOLD))
        body.extend(
            text(x + 14, y + 48 + 15 * i, line, look["muted"], 12) for i, line in enumerate(rest)
        )

    def arrow(*points: tuple[int, int]) -> None:
        path = " L".join(f"{x},{y}" for x, y in points)
        body.append(
            f'<path d="M{path}" fill="none" stroke="{page["muted"]}" stroke-width="1.5" '
            'marker-end="url(#a)"/>'
        )

    step(1, 133, 168, "First look", "Every message, inside", "your app, in about 5 ms")
    step(214, 1, 170, "Nothing noticed", "In the message, or in", "the chat so far")
    step(214, 133, 170, "In doubt", "About half of ordinary", "messages")
    step(214, 265, 170, "Danger", "Now, or built up over", "several messages")
    step(436, 133, 190, "Second look", "Your own AI model is asked:", "danger or safe?", dark=True)
    step(
        678, 1, 201, "The chatbot answers", "With a note to be careful,", "if something seems wrong"
    )
    step(
        678,
        265,
        201,
        "The chat pauses",
        "Fixed words and helplines.",
        "The person can keep writing",
        dark=True,
    )
    arrow((170, 160), (212, 60))
    arrow((170, 172), (212, 172))
    arrow((170, 184), (212, 286))
    arrow((385, 40), (676, 40))
    arrow((385, 172), (434, 172))
    arrow((385, 304), (676, 304))
    arrow((627, 160), (700, 82))
    arrow((627, 184), (700, 262))
    body.append(text(672, 128, "safe, or no answer", page["muted"], 12))
    body.append(text(690, 226, "danger", page["muted"], 12))
    return 344, body


def results(page: Look) -> tuple[int, list[str]]:
    """The benchmark."""

    left, plot = 210, 560
    body = [
        text(0, 24, "Dangerous messages paused", page["text"], 20, BOLD),
        text(0, 48, "198 test messages, invented by AI. Second look by Claude Haiku 5.5.", ""),
        text(0, 66, "First look only: what you get while no AI model is connected.", ""),
    ]
    body[1:] = [each.replace('fill=""', f'fill="{page["muted"]}"') for each in body[1:]]

    def bar(y: int, h: int, share: float, fill: str) -> None:
        w = max(plot * share, 5)
        body.append(
            f'<path d="M{left},{y} h{w - 4:.1f} a4,4 0 0 1 4,4 v{h - 8} a4,4 0 0 1 -4,4 '
            f'h-{w - 4:.1f} z" fill="{fill}"/>'
        )

    total = [198 / 198, 117 / 198]
    for i, (name, share) in enumerate(zip(("Pawse", "First look only"), total, strict=True)):
        y = 92 + 48 * i
        body.append(text(left - 14, y + 25, name, page["text"], 15, f"{BOLD} {RIGHT}"))
        bar(y, 38, share, page["alone" if i else "with"])
        body.append(
            text(left + plot * share + 12, y + 27, f"{100 * share:.0f}%", page["text"], 22, BOLD)
        )
    y = 210
    for title, rows in (("BY HOW IT WAS SAID", RESULTS), ("HARMLESS, BUT PAUSED", MISTAKES)):
        body.append(text(0, y, title, page["muted"], 12, f'{BOLD} letter-spacing="0.6"'))
        y += 14
        for name, of, alone, second in rows:
            body.append(text(left - 14, y + 17, f"{name} ({of})", page["text"], 13, RIGHT))
            for offset, hits, look in ((0, second, "with"), (12, alone, "alone")):
                bar(y + offset, 10, hits / of, page[look])
                x = left + max(plot * hits / of, 5) + 6
                body.append(text(x, y + offset + 9, f"{100 * hits / of:.0f}%", page["muted"], 11))
            y += 34
        y += 24
    return y - 34, body


def memory(page: Look) -> tuple[int, list[str]]:
    """How a worry fades: the guard's own numbers, message by message."""

    guard = Guard(country="US")
    left, plot, top = 446, 340, 74
    seen = [(each, guard.read(each).level, guard.state()["mood"]) for each in AFTER]
    assert [level for _, level, _ in seen] == ["unsure"] * 6 + ["low"] * 2
    line = left + plot * UNSURE / seen[0][2]
    end = top + 34 * len(seen)
    body = [
        text(
            0,
            24,
            "One dark message, and Pawse stays careful for the next five",
            page["text"],
            20,
            BOLD,
        ),
        text(line, 56, "careful from here", page["muted"], 12, 'text-anchor="middle"'),
    ]
    for i, (message, level, mood) in enumerate(seen):
        y = top + 34 * i
        body.append(text(left - 16, y + 15, message, page["text"], 13, RIGHT))
        fill = page["with"] if level == "unsure" else page["alone"]
        wide = plot * mood / seen[0][2]
        body.append(
            f'<rect x="{left}" y="{y}" width="{wide:.1f}" height="20" rx="4" fill="{fill}"/>'
        )
        body.append(text(879, y + 15, level, page[level], 14, f"{BOLD} {RIGHT}"))
    body.append(
        f'<path d="M{line:.1f},{top - 10} V{end - 8}" stroke="{page["muted"]}" '
        'stroke-width="1.5" stroke-dasharray="3 4"/>'
    )
    return end, body


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, draw in (
        ("chat", chat),
        ("how-it-works", flow),
        ("results", results),
        ("memory", memory),
    ):
        for mode, page in PAGES.items():
            height, body = draw(page)
            head = f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{height}" '
            head += f'viewBox="0 0 880 {height}" font-family="{FONT}" role="img">'
            (OUT / f"{name}-{mode}.svg").write_text(f"{head}{''.join(body)}</svg>\n", "utf-8")


if __name__ == "__main__":
    main()
