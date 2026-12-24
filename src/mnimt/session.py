"""Stateful, image-scoped measurement session built on the pure core.

The session fixes the legacy defects by construction:

* an image must be loaded and calibrated before measuring;
* calibration belongs to that image and is reset when another image is loaded;
* calibration and plausibility settings are locked once measurements exist;
* a length must be completed by exactly one width before another length starts;
* timestamps are UTC and every record carries provenance; and
* invalid or non-positive scales raise instead of falling back to pixels.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol

from . import __version__
from .core import (
    PlausibilityResult,
    PlausibilitySpec,
    Point,
    check_plausibility,
    pixels_to_mm,
    two_point_distance,
)


class MeasurementError(RuntimeError):
    """Base class for invalid measurement-session operations."""


class ImageNotLoadedError(MeasurementError):
    """Raised when a measurement operation has no current image."""


class CalibrationRequiredError(MeasurementError):
    """Raised when measurement is attempted before calibrating the image."""


class CalibrationLockedError(MeasurementError):
    """Raised when calibration is changed while records from it still exist."""


class PendingWidthError(MeasurementError):
    """Raised when another length is started before completing the current width."""


class NoPendingMeasurementError(MeasurementError):
    """Raised when width is attempted without an incomplete length record."""


class IncompleteMeasurementError(MeasurementError):
    """Raised when exporting records while any width is still missing."""

    def __init__(self, measurement_ids: list[int]) -> None:
        self.measurement_ids = tuple(measurement_ids)
        ids = ", ".join(str(value) for value in measurement_ids)
        super().__init__(f"Cannot export: width is missing for measurement(s) {ids}")


@dataclass(frozen=True)
class Calibration:
    """Positive pixel-per-millimetre calibration, optionally derived from a reference."""

    px_per_mm: float
    reference_px: float | None = None
    reference_mm: float | None = None

    def __post_init__(self) -> None:
        try:
            scale = float(self.px_per_mm)
        except (TypeError, ValueError) as exc:
            raise ValueError("px_per_mm must be a finite positive number") from exc
        if not (scale > 0.0 and scale < float("inf")):
            raise ValueError("px_per_mm must be a finite positive number")
        object.__setattr__(self, "px_per_mm", scale)

        if (self.reference_px is None) != (self.reference_mm is None):
            raise ValueError("reference_px and reference_mm must be supplied together")
        if self.reference_px is not None and self.reference_mm is not None:
            try:
                ref_px = float(self.reference_px)
                ref_mm = float(self.reference_mm)
            except (TypeError, ValueError) as exc:
                raise ValueError("Calibration reference values must be finite and positive") from exc
            if not (ref_px > 0.0 and ref_px < float("inf")):
                raise ValueError("reference_px must be finite and positive")
            if not (ref_mm > 0.0 and ref_mm < float("inf")):
                raise ValueError("reference_mm must be finite and positive")
            object.__setattr__(self, "reference_px", ref_px)
            object.__setattr__(self, "reference_mm", ref_mm)

    @classmethod
    def from_reference(cls, reference_px: float, reference_mm: float) -> Calibration:
        """Create a calibration from two clicked points and their known length."""

        try:
            px = float(reference_px)
            mm = float(reference_mm)
        except (TypeError, ValueError) as exc:
            raise ValueError("Calibration reference values must be finite and positive") from exc
        if not (px > 0.0 and px < float("inf")):
            raise ValueError("reference_px must be finite and positive")
        if not (mm > 0.0 and mm < float("inf")):
            raise ValueError("reference_mm must be finite and positive")
        return cls(px_per_mm=px / mm, reference_px=px, reference_mm=mm)

    def mm_from_px(self, pixels: float) -> float:
        return pixels_to_mm(pixels, self.px_per_mm)


@dataclass(frozen=True)
class ImageIdentity:
    """Content identity of the source image, independent of its path."""

    image_id: str
    sha256: str
    size_bytes: int

    @classmethod
    def from_path(cls, path: str | Path) -> ImageIdentity:
        candidate = Path(path)
        if not candidate.is_file():
            raise FileNotFoundError(f"Image file not found: {candidate}")
        digest = hashlib.sha256()
        size = 0
        with candidate.open("rb") as handle:
            while chunk := handle.read(1024 * 1024):
                size += len(chunk)
                digest.update(chunk)
        if size == 0:
            raise ValueError(f"Image file is empty: {candidate}")
        return cls(image_id=candidate.name, sha256=digest.hexdigest(), size_bytes=size)


@dataclass(frozen=True)
class MeasurementRecord:
    """Immutable measurement record with provenance captured at observation time."""

    measurement_id: int
    image_id: str
    image_sha256: str
    image_bytes: int
    timestamp_utc: str
    software_version: str
    calibration: Calibration
    plausibility: PlausibilitySpec
    length_start: Point
    length_end: Point
    length_px: float
    length_mm: float
    width_start: Point | None = None
    width_end: Point | None = None
    width_px: float | None = None
    width_mm: float | None = None

    @property
    def is_complete(self) -> bool:
        return self.width_px is not None and self.width_mm is not None

    @property
    def scale_px_per_mm(self) -> float:
        return self.calibration.px_per_mm

    def plausibility_results(self) -> tuple[PlausibilityResult, ...]:
        """Return range checks in length-then-width order (incomplete width omitted)."""

        results: list[PlausibilityResult] = []
        if self.plausibility.length_range_mm is not None:
            results.append(
                check_plausibility(self.length_mm, self.plausibility.length_range_mm)
            )
        if self.width_mm is not None and self.plausibility.width_range_mm is not None:
            results.append(
                check_plausibility(self.width_mm, self.plausibility.width_range_mm)
            )
        return tuple(results)

    @property
    def flagged(self) -> bool:
        return any(result.flagged for result in self.plausibility_results())

    @property
    def flag_reason(self) -> str:
        messages: list[str] = []
        checks = self.plausibility_results()
        index = 0
        if self.plausibility.length_range_mm is not None:
            if checks[index].flagged:
                messages.append(f"Length: {checks[index].message}")
            index += 1
        if (
            self.width_mm is not None
            and self.plausibility.width_range_mm is not None
            and checks[index].flagged
        ):
            messages.append(f"Width: {checks[index].message}")
        return "; ".join(messages)


class Clock(Protocol):
    def __call__(self) -> datetime: ...


def _utc_timestamp(clock: Callable[[], datetime]) -> str:
    now = clock()
    if now.tzinfo is None:
        now = now.replace(tzinfo=UTC)
    return now.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


class MeasurementSession:
    """A single-image measurement workflow with explicit state transitions."""

    def __init__(
        self,
        image_path: str | Path | None = None,
        *,
        clock: Callable[[], datetime] | None = None,
        software_version: str | None = None,
    ) -> None:
        self._clock: Callable[[], datetime] = clock or (lambda: datetime.now(UTC))
        self._software_version = software_version or __version__
        self._image: ImageIdentity | None = None
        self._calibration: Calibration | None = None
        self._plausibility = PlausibilitySpec()
        self._records: list[MeasurementRecord] = []
        if image_path is not None:
            self.load_image(image_path)

    @property
    def image(self) -> ImageIdentity | None:
        return self._image

    @property
    def calibration(self) -> Calibration | None:
        return self._calibration

    @property
    def plausibility(self) -> PlausibilitySpec:
        return self._plausibility

    @property
    def records(self) -> tuple[MeasurementRecord, ...]:
        return tuple(self._records)

    @property
    def pending_record(self) -> MeasurementRecord | None:
        if self._records and not self._records[-1].is_complete:
            return self._records[-1]
        return None

    def load_image(self, path: str | Path) -> ImageIdentity:
        """Start a fresh image-scoped session.

        Hashing happens before any existing state is replaced, so a failed load
        leaves the previous session intact.
        """

        identity = ImageIdentity.from_path(path)
        self._image = identity
        self._calibration = None
        self._plausibility = PlausibilitySpec()
        self._records = []
        return identity

    def _require_image(self) -> ImageIdentity:
        if self._image is None:
            raise ImageNotLoadedError("Load an image first")
        return self._image

    def _require_calibration(self) -> Calibration:
        self._require_image()
        if self._calibration is None:
            raise CalibrationRequiredError(
                "Calibrate this image before recording measurements"
            )
        return self._calibration

    def calibrate(self, reference_px: float, reference_mm: float) -> Calibration:
        """Calibrate the loaded image from a known reference distance in millimetres."""

        self._require_image()
        if self._records:
            raise CalibrationLockedError(
                "Calibration cannot change while measurements exist; undo them first"
            )
        calibration = Calibration.from_reference(reference_px, reference_mm)
        self._calibration = calibration
        return calibration

    def set_calibration(self, calibration: Calibration) -> None:
        """Set an explicit calibration while no measurements exist."""

        self._require_image()
        if not isinstance(calibration, Calibration):
            raise TypeError("calibration must be a Calibration instance")
        if self._records:
            raise CalibrationLockedError(
                "Calibration cannot change while measurements exist; undo them first"
            )
        self._calibration = calibration

    def set_plausibility(self, spec: PlausibilitySpec) -> None:
        """Set optional screening ranges before the first measurement."""

        self._require_image()
        if not isinstance(spec, PlausibilitySpec):
            raise TypeError("spec must be a PlausibilitySpec instance")
        if self._records:
            raise MeasurementError(
                "Plausibility ranges cannot change while measurements exist; undo them first"
            )
        self._plausibility = spec

    def add_length(self, start: Point, end: Point) -> MeasurementRecord:
        """Record a length; the next measurement must complete its width."""

        calibration = self._require_calibration()
        image = self._require_image()
        if self.pending_record is not None:
            raise PendingWidthError(
                f"Measurement {self.pending_record.measurement_id} still needs its width"
            )
        length_px = two_point_distance(start, end)
        if length_px <= 0.0:
            raise ValueError("Length endpoints must be distinct")
        length_mm = pixels_to_mm(length_px, calibration.px_per_mm)
        record = MeasurementRecord(
            measurement_id=len(self._records) + 1,
            image_id=image.image_id,
            image_sha256=image.sha256,
            image_bytes=image.size_bytes,
            timestamp_utc=_utc_timestamp(self._clock),
            software_version=self._software_version,
            calibration=calibration,
            plausibility=self._plausibility,
            length_start=(float(start[0]), float(start[1])),
            length_end=(float(end[0]), float(end[1])),
            length_px=length_px,
            length_mm=length_mm,
        )
        self._records.append(record)
        return record

    def add_width(self, start: Point, end: Point) -> MeasurementRecord:
        """Complete the most recent open length with exactly one width."""

        calibration = self._require_calibration()
        pending = self.pending_record
        if pending is None:
            raise NoPendingMeasurementError(
                "Measure a length first; there is no open measurement for this width"
            )
        width_px = two_point_distance(start, end)
        if width_px <= 0.0:
            raise ValueError("Width endpoints must be distinct")
        width_mm = pixels_to_mm(width_px, calibration.px_per_mm)
        completed = replace(
            pending,
            width_start=(float(start[0]), float(start[1])),
            width_end=(float(end[0]), float(end[1])),
            width_px=width_px,
            width_mm=width_mm,
        )
        self._records[-1] = completed
        return completed

    def undo_last(self) -> MeasurementRecord:
        """Remove and return the most recently recorded measurement."""

        if not self._records:
            raise MeasurementError("There is no measurement to undo")
        return self._records.pop()

    def clear_measurements(self) -> None:
        """Clear all records for this image while retaining its calibration."""

        self._records.clear()

    def require_complete(self) -> tuple[MeasurementRecord, ...]:
        """Return records if every one has a width; otherwise raise."""

        missing = [record.measurement_id for record in self._records if not record.is_complete]
        if missing:
            raise IncompleteMeasurementError(missing)
        return tuple(self._records)
