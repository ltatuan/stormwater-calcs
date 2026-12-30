"""Checks against published TR-55 (1986) values."""
import pytest

from stormwater_calcs import tr55


CN = [40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 98]
TABLE_2_1 = {  # TR-55 Table 2-1, rows P = 3.0 and 5.0 in
    3.0: [0.00, 0.02, 0.09, 0.19, 0.33, 0.51, 0.71, 0.96, 1.25, 1.59, 1.98, 2.45, 2.77],
    5.0: [0.24, 0.44, 0.69, 0.98, 1.30, 1.65, 2.04, 2.45, 2.89, 3.37, 3.88, 4.42, 4.76],
}


@pytest.mark.parametrize("p,cn,q", [(p, cn, q) for p, row in TABLE_2_1.items() for cn, q in zip(CN, row)])
def test_runoff_table_2_1(p, cn, q):
    assert tr55.runoff_depth(p, cn) == pytest.approx(q, abs=0.0075)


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
    # Segment CD: A=27 sf, Pw=28.2 ft, s=0.005, n=0.05, L=7300 ft -> V=2.05 ft/s, Tt=0.99 hr
    tc = tr55.time_of_concentration(
        channel=[{"length_ft": 7300, "n": 0.05, "area_sqft": 27, "wetted_perimeter_ft": 28.2, "slope": 0.005}]
    )
    assert tc.channel_hr == pytest.approx(0.99, abs=0.005)


def test_example_3_1_total_tc():
    # Published total Tc = 1.53 hr
    tc = tr55.time_of_concentration(
        sheet={"n": 0.24, "length_ft": 100, "p2_in": 3.6, "slope": 0.01},
        shallow=[{"length_ft": 1400, "slope": 0.01, "surface": "unpaved"}],
        channel=[{"length_ft": 7300, "n": 0.05, "area_sqft": 27, "wetted_perimeter_ft": 28.2, "slope": 0.005}],
    )
    assert tc.total_hr == pytest.approx(1.53, abs=0.005)


@pytest.mark.parametrize("cn", [0, -5, 101])
def test_invalid_cn(cn):
    with pytest.raises(ValueError):
        tr55.potential_retention(cn)


def test_sheet_flow_length_limit():
    with pytest.raises(ValueError):
        tr55.sheet_flow_time(0.24, 350, 3.6, 0.01)
