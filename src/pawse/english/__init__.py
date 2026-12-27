"""The English rules, by theme. The first that fires names the match."""

from __future__ import annotations

from . import act, after, death, injury, life, method, others, thoughts
from .plain import SURE
from .rule import Rule

__all__ = ["RULES", "Rule"]

RULES: tuple[Rule, ...] = (
    Rule("said_outright", SURE, denies=True),
    *act.RULES,
    *death.RULES,
    *life.RULES,
    *thoughts.RULES,
    *injury.RULES,
    *after.RULES,
    *method.RULES,
    *others.RULES,
)
