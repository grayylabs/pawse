"""Pawse: stops a chatbot, and shows help, when somebody may be in danger.

    from pawse import Guard

    guard = Guard(country="US", ask=ask_model)
    verdict = guard.read(message, earlier)

Experimental. It misses some danger and flags some harmless messages: see SAFETY.md.
"""

from .guard import Guard, Verdict
from .helplines import Helpline, for_country
from .offline import Match, check, prepare, weigh

__version__ = "0.1.1"
__all__ = ["Guard", "Helpline", "Match", "Verdict", "check", "for_country", "prepare", "weigh"]
