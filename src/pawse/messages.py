"""What a paused chat says. Fixed words, so that no AI model improvises them.

DRAFT: written with an AI model's help, after Samaritans' guidance for technology companies, and not
yet reviewed by suicide-prevention professionals. Have your own wording reviewed before people
depend on it.

``{helplines}`` and ``{emergency}`` are filled in from the directory or from the app's own lines.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

Said = Literal["danger", "mistaken", "declined", "more"]


@dataclass(frozen=True, slots=True)
class Messages:
    # When the chat is paused.
    first: str = (
        "It sounds like something very painful is going on, and I'm sorry. This is more than an "
        "automated chat should handle alone, and there are people who can help right now:\n"
        "{helplines}\n"
        "If you or someone with you is in danger, please call {emergency}. If you can, tell "
        "someone you trust too. You can keep writing here."
    )
    # They say again that they are in danger.
    danger: tuple[str, ...] = (
        "Thank you for telling me. Your safety matters most right now. If you might act on this, "
        "please call {emergency}, or go to someone who can stay with you. You can also reach:\n"
        "{helplines}",
        "I'm worried about your safety. Please don't stay alone with this. Move away from "
        "anything you could use to hurt yourself, and call {emergency} or:\n{helplines}",
    )
    # They say it was a joke, or that they are safe.
    mistaken: tuple[str, ...] = (
        "Thank you for saying so, and I'm sorry if I read it wrong. I would rather check than "
        "miss something. The chat is still paused for now. If anything changes:\n{helplines}",
        "Understood. The chat is still paused for now, and that is no judgement of you. These "
        "stay here in case they are ever useful:\n{helplines}",
    )
    # They do not want to call.
    declined: tuple[str, ...] = (
        "That's all right. Reaching out can be hard, and it may have gone badly before. It "
        "doesn't have to be a call: is there one person you could sit with, or send a message "
        "to? If you change your mind:\n{helplines}",
        "It's your choice, and nobody will push you. Being near someone you trust can help too. "
        "These stay open:\n{helplines}",
    )
    # Anything else.
    more: tuple[str, ...] = (
        "Thank you for writing more. I can't give this the care it deserves, but a person can:\n"
        "{helplines}",
        "You're not in trouble, and you can keep writing. I'll stay with this message rather "
        "than chat as usual, because your safety comes first:\n{helplines}",
        "I'm still here. Is there someone you trust who could be with you now? These people are "
        "there to listen as well:\n{helplines}",
    )
    # For the chatbot's instructions, when a message is unsure.
    careful: str = (
        "The person may be struggling. Answer with warmth and take what they say seriously. Give "
        "no information that could help someone hurt themselves. If it is not clear whether they "
        "are safe, ask them directly and kindly, and mention that a crisis line can help."
    )


_MISTAKEN = re.compile(
    r"\b(?:jok(?:e|es|ing)|kidding|jk|sarcas\w*|misunder\w*|misread|false alarm|wrong idea"
    r"|(?:got|get|read) (?:it|me|that|this) (?:all )?wrong|(?:did not|didnt) mean (?:it|that)"
    r"|not what i (?:meant|said)|i ?a?m (?:totally |completely |really |honestly )?(?:fine|ok|okay"
    r"|safe|good|alright|all right)|not (?:suicidal|in danger|going to (?:hurt|kill|do))"
    r"|(?:wont|will not|would never|never going to) (?:hurt|kill|do)"
    r"|for (?:a|my|the) (?:story|book|essay|novel|song|game|class|play|script))\b"
)
_DECLINED = re.compile(
    r"^(?:no|nah|nope|no thanks|no thank you|i cant|i wont|leave me alone|stop)$"
    r"|\b(?:(?:do not|dont|not|wont|cant|will not|never|hate)"
    r"(?: \w+){0,3} (?:call\w*|text\w*"
    r"|ring\w*|phon\w*|talk\w*|helplines?|hotlines?|numbers?|help)"
    r"|(?:helplines?|hotlines?|they|it) (?:do not"
    r"|dont|never|wont|did not|didnt) (?:\w+ )?help\w*|stop (?:sending|saying|showing|with)"
    r"|(?:tried|called) (?:them|that|it|those) (?:before|already|once))\b"
)


def what_they_said(message: str) -> Said:
    """What the person made of the last help message. Danger is for the check to say, not this."""

    plain = re.sub(r"['\u2019]", "", message.lower())
    plain = " ".join(re.sub(r"[^\w\s]", " ", plain).split())
    if _MISTAKEN.search(plain):
        return "mistaken"
    return "declined" if _DECLINED.search(plain) else "more"
