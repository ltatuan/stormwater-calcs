"""Command-line interface. Every command prints JSON so AI agents and scripts can parse it.

Examples:
    swc runoff --p 5 --cn 80
    swc tc --input tc.json
    swc rational --c 0.85 --i 3.2 --a 2.5
    swc dcv --input dmas.json --depth 0.85 --method riverside
"""
from __future__ import annotations

import argparse
import json
import sys

from . import rational, tr55, wqmp


def _load(path: str) -> dict | list:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="swc", description="Stormwater calcs (TR-55, Rational, WQMP DCV). JSON output.")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("runoff", help="TR-55 runoff depth Q (in)")
    r.add_argument("--p", type=float, required=True, help="rainfall depth P (in)")
    r.add_argument("--cn", type=float, required=True, help="curve number")

    t = sub.add_parser("tc", help="TR-55 time of concentration from a JSON file")
    t.add_argument("--input", required=True, help='JSON: {"sheet": {...}, "shallow": [...], "channel": [...]}')

    ra = sub.add_parser("rational", help="Rational method peak flow (cfs)")
    ra.add_argument("--c", type=float, required=True)
    ra.add_argument("--i", type=float, required=True, help="intensity (in/hr)")
    ra.add_argument("--a", type=float, required=True, help="area (ac)")
    ra.add_argument("--cf", type=float, default=1.0, help="frequency factor (default 1.0)")

    d = sub.add_parser("dcv", help="WQMP design capture volume from a JSON list of DMAs")
    d.add_argument("--input", required=True, help='JSON: [{"name", "area_ac", "imp"}]')
    d.add_argument("--depth", type=float, required=True, help="design storm depth (in)")
    d.add_argument("--method", choices=["riverside", "orange"], default="riverside")

    a = p.parse_args(argv)
    try:
        if a.cmd == "runoff":
            out = {"p_in": a.p, "cn": a.cn, "s_in": tr55.potential_retention(a.cn), "q_in": tr55.runoff_depth(a.p, a.cn)}
        elif a.cmd == "tc":
            out = tr55.time_of_concentration(**_load(a.input)).to_dict()
        elif a.cmd == "rational":
            out = {"q_cfs": rational.peak_flow(a.c, a.i, a.a, a.cf)}
        else:
            out = wqmp.site_dcv(_load(a.input), a.depth, a.method)
    except (ValueError, KeyError, OSError) as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 1
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
