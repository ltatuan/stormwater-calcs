# AGENTS.md

Instructions for AI coding agents working in this repository.

## Project

Python package `stormwater_calcs` (src layout). No runtime dependencies; `pytest` for tests.

## Commands

- Install: `pip install -e ".[dev]"`
- Test: `pytest`
- Run calcs: `swc <runoff|tc|rational|dcv> ...` (prints JSON)

## Rules

1. **Every formula must cite its source** (document, edition, equation or table number) in the docstring.
2. **Every new calculation needs a test against a published worked example** or a hand calculation shown in the test comment. No test, no merge.
3. Units are US customary. Put units in parameter names (`length_ft`, `p_in`, `area_ac`).
4. Validate inputs and raise `ValueError` with a clear message. Never silently clamp engineering inputs (the Rational C·Cf ≤ 1.0 cap is the documented exception).
5. CLI output must stay valid JSON; do not print anything else to stdout.
6. **Never add project, client, or employer data** (drawings, reports, site addresses, names). Use synthetic or textbook data only.
7. Do not change a published coefficient without citing the newer source in the commit message.
8. Keep functions small and pure; no hidden state.
