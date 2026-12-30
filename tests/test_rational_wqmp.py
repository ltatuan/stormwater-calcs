import pytest

from stormwater_calcs import rational, wqmp
from stormwater_calcs.cli import main


def test_composite_c():
    assert rational.composite_c([(1.0, 0.9), (1.0, 0.3)]) == pytest.approx(0.6)


def test_peak_flow_caps_c_times_cf():
    assert rational.peak_flow(0.9, 2.0, 1.0, cf=1.25) == pytest.approx(2.0)


def test_riverside_c_endpoints():
    assert wqmp.runoff_coefficient(0.0, "riverside") == pytest.approx(0.04)
    assert wqmp.runoff_coefficient(1.0, "riverside") == pytest.approx(0.892)


def test_orange_c_endpoints():
    assert wqmp.runoff_coefficient(0.0, "orange") == pytest.approx(0.15)
    assert wqmp.runoff_coefficient(1.0, "orange") == pytest.approx(0.90)


def test_riverside_c_matches_wqmp_worksheet():
    # Riverside Santa Ana VBMP worksheet: roofs / concrete, If = 1.0 -> C = 0.89
    assert round(wqmp.runoff_coefficient(1.0, "riverside"), 2) == 0.89


def test_orange_c_matches_octa_sample():
    # OCTA 2023 ECP Tier 1 sample calculation (cites OC TGD): imp = 75% -> C = 0.71
    assert wqmp.runoff_coefficient(0.75, "orange") == pytest.approx(0.71, abs=0.005)


def test_dcv_hand_calc():
    # 1 ac, 100% impervious, d = 1.0 in, Orange: 0.90 * 1/12 * 43560 = 3267 cf
    assert wqmp.design_capture_volume(1.0, 1.0, 1.0, "orange")["dcv_cuft"] == pytest.approx(3267.0)


def test_site_dcv_sums():
    out = wqmp.site_dcv([{"name": "A", "area_ac": 1, "imp": 1}, {"name": "B", "area_ac": 1, "imp": 1}], 1.0, "orange")
    assert out["total_dcv_cuft"] == pytest.approx(6534.0)


def test_cli_runoff_json(capsys):
    assert main(["runoff", "--p", "5", "--cn", "80"]) == 0
    assert '"q_in"' in capsys.readouterr().out


def test_cli_error_returns_1():
    assert main(["runoff", "--p", "5", "--cn", "0"]) == 1
