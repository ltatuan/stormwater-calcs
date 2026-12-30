# stormwater-calcs

Transparent, tested stormwater calculations for US site design — usable from Python, the command line, or an AI coding agent.

| Module | What it does | Reference |
|---|---|---|
| `tr55` | Runoff depth (CN method), sheet / shallow concentrated / channel travel time, time of concentration | NRCS TR-55, 2nd ed. (1986), Ch. 2–3 |
| `rational` | Composite C, peak flow Q = C·i·A with frequency factor | Rational Method (US units) |
| `wqmp` | Southern California WQMP design capture volume (DCV) per DMA and per site | Riverside County LID BMP Design Handbook; Orange County TGD |

## Why

Spreadsheet calcs are hard to review and easy to break. Every function here is small and documented with its source. TR-55 results are checked against the published tables and worked example. WQMP runoff coefficients are checked against the county documents; DCV volumes and the Rational Method are checked by hand calculation.

## Verification

| Check | Published | This package |
|---|---|---|
| TR-55 Table 2-1, P = 5.0 in, CN = 80 | Q = 2.89 in | 2.893 in |
| TR-55 Example 3-1, sheet flow (AB) | 0.30 hr | 0.296 hr |
| TR-55 Example 3-1, shallow flow (BC) | 0.24 hr | 0.241 hr |
| TR-55 Example 3-1, channel flow (CD) | 0.99 hr | 0.991 hr |
| TR-55 Example 3-1, total Tc | 1.53 hr | 1.528 hr |
| Riverside VBMP worksheet, C at If = 1.0 | 0.89 | 0.892 |
| OCTA sample calc (OC TGD formula), C at imp = 75% | 0.71 | 0.7125 |

The tests also cover all 13 curve numbers of Table 2-1 at P = 3.0 and 5.0 in.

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
- `riverside` expects the **effective** impervious fraction (If) from the Handbook table. Landscaping is 0.10, not 0.
- `riverside` covers the Santa Ana and Santa Margarita regions. The Whitewater region uses a fixed 0.40 in depth instead of the isohyetal map.
- WQMP coefficients and design storm depths change between manual editions. Formulas were checked against the Riverside Handbook (9/2011 and 6/2018) and the OC TGD worksheets (12/2013). **Verify against the current governing manual for your jurisdiction.**
- This is a calculation aid, not a substitute for engineering judgment or the review of a licensed engineer.

## License

[MIT](LICENSE)

## Roadmap

- [ ] TR-55 graphical peak discharge (Ch. 4)
- [ ] Rainfall intensity lookup from NOAA Atlas 14 tables (user-supplied CSV)
- [ ] MCP server so AI assistants can call these calcs directly
- [ ] Excel/CSV report export
