"""Checks against published TR-55 (1986) values."""
import pytest

from stormwater_calcs import tr55


def test_runoff_table_2_1_p5_cn80():
    # TR-55 Table 2-1: P = 5.0 in, CN = 80 -> Q = 2.89 in
    assert tr55.runoff_depth(5.0, 80) == pytest.approx(2.89, abs=0.01)


def test_runoff_below_initial_abstraction_is_zero():
    assert tr55.runoff_depth(0.4, 80) == 0.0  # Ia = 0.5 in


def test_example_3_1_sheet_flow():
    # TR-55 Example 3-1, segment AB: dense grass n=0.24, L=100 ft, P2=3.6 in, s=0.01 -> 0.30 hr
    assert tr55.sheet_flow_time(0.24, 100, 3.6, 0.01) == pytest.approx(0.30, abs=0.01)


def test_example_3_1_shallow_flow():
    # Segment BC: unpaved, L=1400 ft, s=0.01 -> V=1.6 ft/s, Tt=0.24 hr
    v = tr55.shallow_flow_velocity(0.01, "unpaved")
    assert v == pytest.approx(1.6, abs=0.02)
    assert tr55.travel_time(1400, v) == pytest.approx(0.24, abs=0.01)


def test_example_3_1_channel_flow():
    # Segment CD: A=27 sf, Pw=28.2 ft, s=0.005, n=0.05, L=7300 ft -> V~2.0 ft/s, Tt~1.0 hr
    tc = tr55.time_of_concentration(
        channel=[{"length_ft": 7300, "n": 0.05, "area_sqft": 27, "wetted_perimeter_ft": 28.2, "slope": 0.005}]
    )
    assert tc.channel_hr == pytest.approx(1.01, rel=0.03)


def test_example_3_1_total_tc():
    # Published total Tc = 1.53 hr (TR-55 rounds V to 2.0 ft/s; unrounded result is ~1.53 within 2%)
    tc = tr55.time_of_concentration(
        sheet={"n": 0.24, "length_ft": 100, "p2_in": 3.6, "slope": 0.01},
        shallow=[{"length_ft": 1400, "slope": 0.01, "surface": "unpaved"}],
        channel=[{"length_ft": 7300, "n": 0.05, "area_sqft": 27, "wetted_perimeter_ft": 28.2, "slope": 0.005}],
    )
    assert tc.total_hr == pytest.approx(1.53, rel=0.02)


@pytest.mark.parametrize("cn", [0, -5, 101])
def test_invalid_cn(cn):
    with pytest.raises(ValueError):
        tr55.potential_retention(cn)


def test_sheet_flow_length_limit():
    with pytest.raises(ValueError):
        tr55.sheet_flow_time(0.24, 350, 3.6, 0.01)
