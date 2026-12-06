"""Canonical exact numeric ingestion (Phase 4, C-12).

Phase 3 lost two PSPLIB result rows (j3013_6, j3029_8; four overlay records)
because a Fraction was compared against a JSON rational string ("902/17").
Every raw-result value that enters a mathematical comparison goes through
``exact`` (or ``exact_or_none``):

  int / Fraction            -> Fraction (bool rejected)
  "a/b", "-a/b", "12"       -> Fraction (exact)
  decimal strings "1.25"    -> Fraction("1.25") (exact decimal, no binary float)
  "inf", "+inf", "Infinity", float('inf') -> math.inf
  None                      -> None only through exact_or_none
  finite binary floats      -> rejected unless integral (no silent float math)
  limited markers ("LIMIT", "TIME_LIMIT", ...) and anything else -> ValueError
  lists / tuples            -> tuple of exact values (objective vectors)
"""

from fractions import Fraction as Q
from math import inf, isinf

_INF = {"inf", "+inf", "infinity", "+infinity"}
_NEG_INF = {"-inf", "-infinity"}


def exact(x):
    if isinstance(x, bool):
        raise ValueError("boolean is not a number")
    if isinstance(x, (list, tuple)):
        return tuple(exact(v) for v in x)
    if isinstance(x, Q):
        return x
    if isinstance(x, int):
        return Q(x)
    if isinstance(x, float):
        if isinf(x):
            return inf if x > 0 else -inf
        if x != x:
            raise ValueError("NaN is not an exact number")
        if x.is_integer():
            return Q(int(x))
        raise ValueError(f"refusing to treat binary float {x!r} as an exact rational")
    if isinstance(x, str):
        t = x.strip()
        low = t.lower()
        if low in _INF:
            return inf
        if low in _NEG_INF:
            return -inf
        try:
            return Q(t)
        except (ValueError, ZeroDivisionError) as e:
            raise ValueError(f"not an exact number: {x!r}") from e
    if x is None:
        raise ValueError("missing value")
    raise ValueError(f"not an exact number: {x!r}")


def exact_or_none(x):
    return None if x is None else exact(x)


def gt(a, b):
    """a > b on exact values; None on either side -> False (no comparison possible)."""
    a, b = exact_or_none(a), exact_or_none(b)
    return a is not None and b is not None and a > b
