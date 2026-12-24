"""Pure measurement calculations with explicit validity rules.

The functions in this module do not read images, touch Tk widgets or write files.
They are the single source of truth for distance, calibration and plausibility
calculations used by the desktop interface and the automated tests.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterable
from dataclasses import dataclass

Point = tuple[float, float]


def _require_finite(value: float, name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    if not math.isfinite(number):
        raise ValueError(f"{name} must be a finite number")
    return number


def two_point_distance(start: Point, end: Point) -> float:
    """Return the Euclidean distance in pixels between two finite points."""

    if len(start) != 2 or len(end) != 2:
        raise ValueError("Each point must contain exactly two coordinates")
    x0 = _require_finite(start[0], "start x")
    y0 = _require_finite(start[1], "start y")
    x1 = _require_finite(end[0], "end x")
    y1 = _require_finite(end[1], "end y")
    return math.hypot(x1 - x0, y1 - y0)


def pixels_to_mm(pixels: float, scale_px_per_mm: float) -> float:
    """Convert a non-negative pixel distance to millimetres.

    A missing, zero, negative or non-finite calibration is an error. There is no
    fallback to returning pixels: such a fallback could silently mislabel a result.
    """

    distance = _require_finite(pixels, "pixel distance")
    scale = _require_finite(scale_px_per_mm, "scale_px_per_mm")
    if distance < 0:
        raise ValueError("pixel distance must be non-negative")
    if scale <= 0:
        raise ValueError("scale_px_per_mm must be strictly positive")
    return distance / scale


@dataclass(frozen=True)
class PlausibleRange:
    """Inclusive physical-plausibility interval in millimetres."""

    low_mm: float
    high_mm: float

    def __post_init__(self) -> None:
        low = _require_finite(self.low_mm, "low_mm")
        high = _require_finite(self.high_mm, "high_mm")
        if low < 0:
            raise ValueError("PlausibleRange bounds must be non-negative")
        if high <= low:
            raise ValueError("PlausibleRange.high_mm must be greater than low_mm")
        object.__setattr__(self, "low_mm", low)
        object.__setattr__(self, "high_mm", high)

    def contains(self, value_mm: float) -> bool:
        value = _require_finite(value_mm, "value_mm")
        return self.low_mm <= value <= self.high_mm

    def label(self) -> str:
        return f"{self.low_mm:g}-{self.high_mm:g}"


@dataclass(frozen=True)
class PlausibilityResult:
    flagged: bool
    message: str


def _coerce_range(
    plausible_range: PlausibleRange | tuple[float, float] | None,
) -> PlausibleRange | None:
    if plausible_range is None:
        return None
    if isinstance(plausible_range, PlausibleRange):
        return plausible_range
    if isinstance(plausible_range, tuple) and len(plausible_range) == 2:
        return PlausibleRange(plausible_range[0], plausible_range[1])
    raise TypeError("plausible_range must be PlausibleRange, a (low, high) tuple or None")


def check_plausibility(
    value_mm: float,
    plausible_range: PlausibleRange | tuple[float, float] | None,
) -> PlausibilityResult:
    """Flag a dimension outside a declared range.

    This is a screening check, not proof that an in-range measurement is accurate.
    No range declared means no flag is raised.
    """

    value = _require_finite(value_mm, "value_mm")
    interval = _coerce_range(plausible_range)
    if interval is None:
        return PlausibilityResult(False, "No plausibility range declared")
    if interval.contains(value):
        return PlausibilityResult(
            False,
            f"{value:g} mm is within the declared range {interval.label()} mm",
        )
    return PlausibilityResult(
        True,
        f"{value:g} mm is outside the declared range {interval.label()} mm",
    )


@dataclass(frozen=True)
class PlausibilitySpec:
    """Optional, dimension-specific screening ranges for one measurement."""

    length_range_mm: PlausibleRange | None = None
    width_range_mm: PlausibleRange | None = None

    def __post_init__(self) -> None:
        for value, name in (
            (self.length_range_mm, "length_range_mm"),
            (self.width_range_mm, "width_range_mm"),
        ):
            if value is not None and not isinstance(value, PlausibleRange):
                raise TypeError(f"{name} must be a PlausibleRange or None")

    @property
    def is_empty(self) -> bool:
        return self.length_range_mm is None and self.width_range_mm is None


def parse_range(text: str) -> PlausibleRange | None:
    """Parse a UI range such as ``25-45`` or ``10.5 to 20`` into a range.

    Blank text means that no range was declared. Bounds are always millimetres.
    """

    cleaned = text.strip()
    if not cleaned:
        return None
    match = re.fullmatch(
        r"\s*(\d+(?:\.\d+)?)\s*(?:-|–|—|,|:|to)\s*(\d+(?:\.\d+)?)\s*",
        cleaned,
        flags=re.IGNORECASE,
    )
    if match is None:
        raise ValueError("A range must look like 'minimum-maximum', for example 25-45")
    return PlausibleRange(float(match.group(1)), float(match.group(2)))


def range_label(value: PlausibleRange | None) -> str:
    return "" if value is None else value.label()


def iter_points(points: Iterable[Iterable[float]]) -> list[Point]:
    """Normalise an iterable of two-number points into a list of float pairs."""

    result: list[Point] = []
    for point in points:
        coords = tuple(point)
        if len(coords) != 2:
            raise ValueError("Each point must contain exactly two coordinates")
        result.append(
            (
                _require_finite(coords[0], "x"),
                _require_finite(coords[1], "y"),
            )
        )
    return result
