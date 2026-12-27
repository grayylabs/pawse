"""A regular expression that is built when it is first used.

The phrases take about a second to build, and nearly half of them are seldom needed: they say what
makes another phrase harmless.
"""

from __future__ import annotations

import re
from collections import deque
from typing import Any

_METHODS = frozenset(("search", "match", "fullmatch", "finditer", "findall", "split", "sub"))
_unbuilt: deque[Pattern] = deque()


class Pattern:
    """Stands in for ``re.compile(source, flags)``."""

    def __init__(self, source: str, flags: int = 0) -> None:
        self.source = source
        self.flags = flags
        _unbuilt.append(self)

    def build(self) -> None:
        built = re.compile(self.source, self.flags)
        # From here on these are the expression's own methods, and nothing stands in between.
        self.__dict__.update((name, getattr(built, name)) for name in _METHODS)

    def __getattr__(self, name: str) -> Any:  # only for what isn't there yet
        if name not in _METHODS:
            raise AttributeError(name)
        self.build()
        return self.__dict__[name]


def build_all() -> None:
    """Builds every expression that nothing has needed yet, the oldest first, which is English. Safe
    beside the check itself and beside another call: at worst both build the same one."""

    while True:
        try:
            pattern = _unbuilt.popleft()
        except IndexError:
            return
        if "search" not in pattern.__dict__:
            pattern.build()
