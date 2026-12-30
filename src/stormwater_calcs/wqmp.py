"""Southern California WQMP design capture volume (DCV).

DCV (cu ft) = C * d * A * 43560 / 12
    d : design storm depth (in) for the site, read from the county isohyetal map
    A : drainage area (acres)
    C : runoff coefficient as a function of impervious fraction

Runoff coefficient formulas implemented:
    "riverside": C = 0.858*imp^3 - 0.78*imp^2 + 0.774*imp + 0.04
                 (Riverside County LID BMP Design Handbook)
    "orange":    C = 0.75*imp + 0.15
                 (Orange County Technical Guidance Document)

ALWAYS verify coefficients and storm depth against the current edition of the
governing manual before using results on a project. Jurisdictions update them.
"""
from __future__ import annotations

SQFT_PER_ACRE = 43560.0


def runoff_coefficient(imp: float, method: str = "riverside") -> float:
    """Runoff coefficient C from impervious fraction imp (0-1)."""
    if not 0 <= imp <= 1:
        raise ValueError("Impervious fraction must be within [0, 1]")
    if method == "riverside":
        return 0.858 * imp**3 - 0.78 * imp**2 + 0.774 * imp + 0.04
    if method == "orange":
        return 0.75 * imp + 0.15
    raise ValueError("method must be 'riverside' or 'orange'")


def design_capture_volume(area_ac: float, imp: float, depth_in: float, method: str = "riverside") -> dict:
    """DCV for one drainage management area (DMA)."""
    if area_ac < 0 or depth_in < 0:
        raise ValueError("Area and depth must be >= 0")
    c = runoff_coefficient(imp, method)
    dcv = c * depth_in * area_ac * SQFT_PER_ACRE / 12.0
    return {"method": method, "area_ac": area_ac, "imp": imp, "depth_in": depth_in, "c": c, "dcv_cuft": dcv}


def site_dcv(dmas: list[dict], depth_in: float, method: str = "riverside") -> dict:
    """Sum DCV over DMAs: [{"name", "area_ac", "imp"}]."""
    rows = [
        {"name": d.get("name", f"DMA-{k + 1}"), **design_capture_volume(d["area_ac"], d["imp"], depth_in, method)}
        for k, d in enumerate(dmas)
    ]
    return {"dmas": rows, "total_dcv_cuft": sum(r["dcv_cuft"] for r in rows)}
