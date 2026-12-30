"""NRCS TR-55 (Urban Hydrology for Small Watersheds, 2nd ed., June 1986).

Units: US customary (inches, feet, hours) unless stated otherwise.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, asdict

# Appendix F, equations for Figure 3-1: V = coeff * s^0.5 (ft/s)
SHALLOW_COEFF = {"unpaved": 16.1345, "paved": 20.3282}


def potential_retention(cn: float) -> float:
    """Maximum potential retention S (in). TR-55 Eq. 2-4."""
    if not 0 < cn <= 100:
        raise ValueError("CN must be in (0, 100]")
    return 1000.0 / cn - 10.0


def runoff_depth(p_in: float, cn: float, ia_ratio: float = 0.2) -> float:
    """Direct runoff depth Q (in). TR-55 Eq. 2-1/2-3 with Ia = ia_ratio * S."""
    if p_in < 0:
        raise ValueError("Rainfall must be >= 0")
    s = potential_retention(cn)
    ia = ia_ratio * s
    if p_in <= ia:
        return 0.0
    return (p_in - ia) ** 2 / (p_in - ia + s)


def sheet_flow_time(n: float, length_ft: float, p2_in: float, slope: float) -> float:
    """Sheet flow travel time (hr). TR-55 Eq. 3-3. TR-55 (1986) limits length to 300 ft.

    Many agencies now use a 100 ft limit; check local criteria.
    """
    if length_ft > 300:
        raise ValueError("TR-55 limits sheet flow length to 300 ft")
    _check_positive(n=n, length_ft=length_ft, p2_in=p2_in, slope=slope)
    return 0.007 * (n * length_ft) ** 0.8 / (p2_in ** 0.5 * slope ** 0.4)


def shallow_flow_velocity(slope: float, surface: str = "unpaved") -> float:
    """Shallow concentrated flow average velocity (ft/s). TR-55 Fig. 3-1 / App. F."""
    if surface not in SHALLOW_COEFF:
        raise ValueError(f"surface must be one of {list(SHALLOW_COEFF)}")
    _check_positive(slope=slope)
    return SHALLOW_COEFF[surface] * slope ** 0.5


def manning_velocity(n: float, hydraulic_radius_ft: float, slope: float) -> float:
    """Manning's velocity (ft/s), US units. TR-55 Eq. 3-4."""
    _check_positive(n=n, hydraulic_radius_ft=hydraulic_radius_ft, slope=slope)
    return 1.49 / n * hydraulic_radius_ft ** (2 / 3) * slope ** 0.5


def travel_time(length_ft: float, velocity_fps: float) -> float:
    """Travel time (hr) = L / (3600 V). TR-55 Eq. 3-1."""
    _check_positive(length_ft=length_ft, velocity_fps=velocity_fps)
    return length_ft / (3600.0 * velocity_fps)


@dataclass
class TcResult:
    sheet_hr: float
    shallow_hr: float
    channel_hr: float

    @property
    def total_hr(self) -> float:
        return self.sheet_hr + self.shallow_hr + self.channel_hr

    def to_dict(self) -> dict:
        d = asdict(self)
        d["total_hr"] = self.total_hr
        return d


def time_of_concentration(
    sheet: dict | None = None,
    shallow: list[dict] | None = None,
    channel: list[dict] | None = None,
) -> TcResult:
    """Tc as the sum of segment travel times (TR-55 Ch. 3, Worksheet 3).

    sheet:   {"n", "length_ft", "p2_in", "slope"}
    shallow: [{"length_ft", "slope", "surface"}]
    channel: [{"length_ft", "n", "area_sqft", "wetted_perimeter_ft", "slope"}]
    """
    t_sheet = sheet_flow_time(**sheet) if sheet else 0.0
    t_shallow = sum(
        travel_time(s["length_ft"], shallow_flow_velocity(s["slope"], s.get("surface", "unpaved")))
        for s in (shallow or [])
    )
    t_channel = 0.0
    for c in channel or []:
        r = c["area_sqft"] / c["wetted_perimeter_ft"]
        t_channel += travel_time(c["length_ft"], manning_velocity(c["n"], r, c["slope"]))
    return TcResult(t_sheet, t_shallow, t_channel)


def _check_positive(**kwargs: float) -> None:
    for k, v in kwargs.items():
        if not (isinstance(v, (int, float)) and v > 0 and math.isfinite(v)):
            raise ValueError(f"{k} must be a positive number, got {v!r}")
