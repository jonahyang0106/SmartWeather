import numpy as np
import pytest

from scscn_runoff import calculate_runoff


def test_zero_rainfall_produces_zero_runoff():
    assert calculate_runoff(0.0, 80.0) == 0.0


def test_rainfall_below_initial_abstraction_produces_zero_runoff():
    assert calculate_runoff(5.0, 80.0) == 0.0


def test_rainfall_equal_to_initial_abstraction_produces_zero_runoff():
    # For CN=80, S=63.5 mm and Ia=12.7 mm.
    assert calculate_runoff(12.7, 80.0) == 0.0


def test_known_example_matches_manual_calculation():
    assert calculate_runoff(50.0, 80.0) == pytest.approx(13.8025, rel=1e-4)


def test_cn_zero_infiltrates_all_water():
    assert calculate_runoff(50.0, 0.0) == 0.0


def test_cn_one_hundred_returns_rainfall_as_runoff():
    assert calculate_runoff(50.0, 100.0) == 50.0


def test_runoff_never_exceeds_rainfall_for_vector_inputs():
    rainfall = np.linspace(0.0, 150.0, 31)
    curve_numbers = np.array([0.0, 60.0, 70.0, 80.0, 90.0, 95.0, 100.0])

    for cn in curve_numbers:
        runoff = calculate_runoff(rainfall, cn)
        assert np.all(runoff <= rainfall + 1e-9)
        assert np.all(runoff >= 0.0)


def test_higher_curve_number_produces_more_runoff_for_fixed_rainfall():
    curve_numbers = np.array([60.0, 70.0, 80.0, 90.0, 95.0, 100.0])
    runoff = calculate_runoff(50.0, curve_numbers)
    assert np.all(np.diff(runoff) >= -1e-9)
