"""Rational Method: Q = C * i * A.

US units: Q (cfs), i (in/hr), A (acres). The unit conversion factor 1.008 is
taken as 1.0, as is standard practice in most US agency manuals.
Check your agency's manual for frequency (antecedent) factors Cf.
"""
from __future__ import annotations


def composite_c(areas: list[tuple[float, float]]) -> float:
    """Area-weighted runoff coefficient from [(area, C), ...]."""
    total = sum(a for a, _ in areas)
    if total <= 0:
        raise ValueError("Total area must be > 0")
    for a, c in areas:
        if a < 0 or not 0 <= c <= 1:
            raise ValueError("Areas must be >= 0 and C within [0, 1]")
    return sum(a * c for a, c in areas) / total


def peak_flow(c: float, i_in_hr: float, area_ac: float, cf: float = 1.0) -> float:
    """Peak flow Q (cfs). C*Cf is capped at 1.0."""
    if not 0 <= c <= 1:
        raise ValueError("C must be within [0, 1]")
    if i_in_hr < 0 or area_ac < 0 or cf <= 0:
        raise ValueError("i and A must be >= 0, Cf > 0")
    return min(c * cf, 1.0) * i_in_hr * area_ac
