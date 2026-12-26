"""Curated evergreen generators for all 5 difficulty levels."""

from __future__ import annotations

import random
from typing import Callable, Dict, List

from . import easy, expert, hard, kindergarten, medium

GeneratorFn = Callable[[random.Random], Dict]

EVERGREEN_BY_DIFFICULTY: Dict[str, List[GeneratorFn]] = {
    "kindergarten": kindergarten.GENERATORS,
    "easy": easy.GENERATORS,
    "medium": medium.GENERATORS,
    "hard": hard.GENERATORS,
    "expert": expert.GENERATORS,
}
