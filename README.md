# stormwater-calcs

Transparent, tested stormwater calculations for US site design — usable from Python, the command line, or an AI coding agent.

| Module | What it does | Reference |
|---|---|---|
| `tr55` | Runoff depth (CN method), sheet / shallow concentrated / channel travel time, time of concentration | NRCS TR-55, 2nd ed. (1986), Ch. 2–3 |
| `rational` | Composite C, peak flow Q = C·i·A with frequency factor | Rational Method (US units) |
| `wqmp` | Southern California WQMP design capture volume (DCV) per DMA and per site | Riverside County LID BMP Design Handbook; Orange County TGD |

## Why

Spreadsheet calcs are hard to review and easy to break. Every function here is small and documented with its source. The TR-55 functions are checked against published worked examples; the Rational and WQMP functions are checked against hand calculations only.

## Verification

| Check | Published | This package |
|---|---|---|
| TR-55 Table 2-1, P = 5.0 in, CN = 80 | Q = 2.89 in | 2.893 in |
| TR-55 Example 3-1, sheet flow (AB) | 0.30 hr | 0.296 hr |
| TR-55 Example 3-1, shallow flow (BC) | 0.24 hr | 0.241 hr |
| TR-55 Example 3-1, total Tc | 1.53 hr | 1.528 hr |

Run them yourself: `pytest`

## Install

```bash
git clone https://github.com/ltatuan/stormwater-calcs.git
cd stormwater-calcs
pip install -e ".[dev]"
pytest
```

## Usage

### Python

```python
from stormwater_calcs import tr55, wqmp

tr55.runoff_depth(p_in=5.0, cn=80)          # 2.893 in

tc = tr55.time_of_concentration(
    sheet={"n": 0.24, "length_ft": 100, "p2_in": 3.6, "slope": 0.01},
    shallow=[{"length_ft": 1400, "slope": 0.01, "surface": "unpaved"}],
    channel=[{"length_ft": 7300, "n": 0.05, "area_sqft": 27,
              "wetted_perimeter_ft": 28.2, "slope": 0.005}],
)
tc.total_hr                                   # 1.528 hr

wqmp.site_dcv(
    [{"name": "DMA-A", "area_ac": 0.62, "imp": 0.85},
     {"name": "DMA-B", "area_ac": 0.31, "imp": 0.40}],
    depth_in=0.80, method="riverside",
)
```

### Command line (JSON output)

```bash
swc runoff --p 5 --cn 80
swc rational --c 0.85 --i 3.2 --a 2.5
swc tc --input tc.json
swc dcv --input dmas.json --depth 0.80 --method riverside
```

Errors are printed as `{"error": "..."}` on stderr with exit code 1.

### With an AI agent

The CLI is designed to be called by agents (Claude Code, Codex, Copilot, etc.). See [AGENTS.md](AGENTS.md) for the rules agents follow in this repo.

## Limitations

- US customary units only.
- WQMP coefficients and design storm depths change between manual editions. The runoff coefficient formulas here have not yet been checked against the current manuals. **Verify against the current governing manual for your jurisdiction.**
- This is a calculation aid, not a substitute for engineering judgment or the review of a licensed engineer.

## Roadmap

- [ ] TR-55 graphical peak discharge (Ch. 4)
- [ ] Rainfall intensity lookup from NOAA Atlas 14 tables (user-supplied CSV)
- [ ] MCP server so AI assistants can call these calcs directly
- [ ] Excel/CSV report export
