"""Real tests for the measurement core. No test in this module is skipped."""

from __future__ import annotations

import math

import pytest

from mnimt import core
from mnimt.core import PlausibilitySpec, PlausibleRange, parse_range
from mnimt.session import Calibration


# ── pixel-to-millimetre conversion ──────────────────────────────────────────
def test_pixels_to_mm_basic() -> None:
    assert core.pixels_to_mm(100.0, scale_px_per_mm=5.0) == pytest.approx(20.0)


def test_pixels_to_mm_is_linear() -> None:
    """Doubling the pixel distance doubles the physical distance."""
    a = core.pixels_to_mm(50.0, 5.58)
    b = core.pixels_to_mm(100.0, 5.58)
    assert b == pytest.approx(2 * a)


def test_pixels_to_mm_accepts_zero_distance() -> None:
    assert core.pixels_to_mm(0.0, scale_px_per_mm=5.0) == 0.0


@pytest.mark.parametrize(
    "bad_scale",
    [0.0, -1.0, math.nan, math.inf, -math.inf],
)
def test_pixels_to_mm_rejects_invalid_scale(bad_scale: float) -> None:
    """A missing or impossible calibration must raise, never silently return pixels."""
    with pytest.raises(ValueError):
        core.pixels_to_mm(100.0, scale_px_per_mm=bad_scale)


@pytest.mark.parametrize("bad_distance", [-0.1, math.nan, math.inf])
def test_pixels_to_mm_rejects_invalid_distance(bad_distance: float) -> None:
    with pytest.raises(ValueError):
        core.pixels_to_mm(bad_distance, scale_px_per_mm=5.0)


# ── Euclidean distance between clicked endpoints ────────────────────────────
def test_two_point_distance_axis_aligned() -> None:
    assert core.two_point_distance((0.0, 0.0), (30.0, 40.0)) == pytest.approx(50.0)


def test_two_point_distance_is_symmetric() -> None:
    p0, p1 = (12.5, 88.0), (197.3, 240.1)
    assert core.two_point_distance(p0, p1) == pytest.approx(
        core.two_point_distance(p1, p0)
    )


def test_two_point_distance_identical_points_is_zero() -> None:
    assert core.two_point_distance((4.0, 9.0), (4.0, 9.0)) == 0.0


@pytest.mark.parametrize("bad_point", [(0.0, math.nan), (math.inf, 0.0), (1.0, 2.0, 3.0)])
def test_two_point_distance_rejects_invalid_points(bad_point: tuple[float, ...]) -> None:
    with pytest.raises(ValueError):
        core.two_point_distance(bad_point, (0.0, 0.0))  # type: ignore[arg-type]


# ── physical plausibility: screening only, never proof of accuracy ──────────
def test_dimension_below_declared_range_is_flagged() -> None:
    result = core.check_plausibility(22.34, plausible_range=(25.0, 45.0))
    assert result.flagged is True


def test_impossible_dimension_is_flagged_with_value_in_message() -> None:
    result = core.check_plausibility(6.75, plausible_range=(25.0, 45.0))
    assert result.flagged is True
    assert "6.75" in result.message


def test_plausibility_separates_good_value_from_scale_error() -> None:
    good = core.check_plausibility(31.77, plausible_range=(25.0, 45.0))
    bad = core.check_plausibility(31.77 / 4.3, plausible_range=(25.0, 45.0))
    assert good.flagged is False
    assert bad.flagged is True


def test_plausibility_bounds_are_inclusive() -> None:
    interval = PlausibleRange(25.0, 45.0)
    assert core.check_plausibility(25.0, interval).flagged is False
    assert core.check_plausibility(45.0, interval).flagged is False
    assert core.check_plausibility(24.999, interval).flagged is True
    assert core.check_plausibility(45.001, interval).flagged is True


def test_no_declared_range_does_not_flag() -> None:
    result = core.check_plausibility(0.1, None)
    assert result.flagged is False
    assert "No plausibility" in result.message


@pytest.mark.parametrize(
    "low,high",
    [(-1.0, 10.0), (5.0, 5.0), (10.0, 5.0), (math.nan, 10.0), (0.0, math.inf)],
)
def test_invalid_plausibility_ranges_are_rejected(low: float, high: float) -> None:
    with pytest.raises(ValueError):
        PlausibleRange(low, high)


@pytest.mark.parametrize(
    "text,expected",
    [
        ("", None),
        ("  ", None),
        ("25-45", (25.0, 45.0)),
        ("25 - 45", (25.0, 45.0)),
        ("10.5 to 20", (10.5, 20.0)),
        ("10.5,20", (10.5, 20.0)),
        ("10.5:20", (10.5, 20.0)),
    ],
)
def test_parse_range_accepts_documented_forms(
    text: str, expected: tuple[float, float] | None
) -> None:
    value = parse_range(text)
    if expected is None:
        assert value is None
    else:
        assert value == PlausibleRange(*expected)


@pytest.mark.parametrize("text", ["25", "abc", "25/45", "0-0", "50-25", "-1 to 5"])
def test_parse_range_rejects_malformed_or_impossible_values(text: str) -> None:
    with pytest.raises(ValueError):
        parse_range(text)


# ── calibration objects ─────────────────────────────────────────────────────
def test_calibration_from_reference_and_conversion() -> None:
    calibration = Calibration.from_reference(reference_px=55.8, reference_mm=10.0)
    assert calibration.px_per_mm == pytest.approx(5.58)
    assert calibration.mm_from_px(41.79) == pytest.approx(41.79 / 5.58)


@pytest.mark.parametrize(
    "reference_px,reference_mm",
    [(0.0, 10.0), (-5.0, 10.0), (50.0, 0.0), (50.0, -2.0), (math.nan, 10.0), (50.0, math.inf)],
)
def test_calibration_rejects_invalid_reference(reference_px: float, reference_mm: float) -> None:
    with pytest.raises(ValueError):
        Calibration.from_reference(reference_px, reference_mm)


def test_empty_plausibility_spec_reports_empty() -> None:
    assert PlausibilitySpec().is_empty
    assert not PlausibilitySpec(length_range_mm=PlausibleRange(25.0, 45.0)).is_empty


@pytest.mark.parametrize("bad_value", ["not-a-number", None, object()])
def test_numeric_inputs_reject_non_numeric_values(bad_value: object) -> None:
    with pytest.raises(ValueError, match="finite number"):
        core.pixels_to_mm(bad_value, 5.0)  # type: ignore[arg-type]


def test_plausibility_rejects_wrong_range_types() -> None:
    with pytest.raises(TypeError, match="plausible_range"):
        core.check_plausibility(30.0, "25-45")  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="length_range_mm"):
        PlausibilitySpec(length_range_mm=(25.0, 45.0))  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="width_range_mm"):
        PlausibilitySpec(width_range_mm="10-20")  # type: ignore[arg-type]


def test_range_label_formats_and_blank_none() -> None:
    assert core.range_label(None) == ""
    assert core.range_label(PlausibleRange(25.0, 45.0)) == "25-45"


@pytest.mark.parametrize("bad_scale", [0.0, -1.0, math.nan, math.inf, "bad"])
def test_direct_calibration_constructor_validates_scale(bad_scale: object) -> None:
    with pytest.raises(ValueError, match="px_per_mm"):
        Calibration(bad_scale)  # type: ignore[arg-type]


def test_direct_calibration_constructor_validates_optional_reference() -> None:
    with pytest.raises(ValueError, match="supplied together"):
        Calibration(5.0, reference_px=100.0)
    with pytest.raises(ValueError, match="supplied together"):
        Calibration(5.0, reference_mm=20.0)
    with pytest.raises(ValueError, match="reference values"):
        Calibration(5.0, reference_px="bad", reference_mm=20.0)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="reference_px"):
        Calibration(5.0, reference_px=0.0, reference_mm=20.0)
    with pytest.raises(ValueError, match="reference_mm"):
        Calibration(5.0, reference_px=100.0, reference_mm=-1.0)
    valid = Calibration(5.0, reference_px=100, reference_mm=20)
    assert valid.reference_px == 100.0
    assert valid.reference_mm == 20.0
