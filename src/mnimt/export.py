"""Deterministic, full-precision CSV export for measurement records."""

from __future__ import annotations

import csv
import os
import tempfile
from pathlib import Path
from typing import Any

from .core import range_label
from .session import IncompleteMeasurementError, MeasurementRecord

EXPORT_COLUMNS: tuple[str, ...] = (
    "Measurement_ID",
    "Image_ID",
    "Image_SHA256",
    "Image_Bytes",
    "Timestamp_UTC",
    "Software_Version",
    "Scale_px_per_mm",
    "Calibration_Reference_px",
    "Calibration_Reference_mm",
    "Length_Start_X",
    "Length_Start_Y",
    "Length_End_X",
    "Length_End_Y",
    "Length_px",
    "Length_mm",
    "Width_Start_X",
    "Width_Start_Y",
    "Width_End_X",
    "Width_End_Y",
    "Width_px",
    "Width_mm",
    "Length_Plausible_Range_mm",
    "Width_Plausible_Range_mm",
    "Flagged",
    "Flag_Reason",
)


def _blank(value: float | None) -> float | str:
    return "" if value is None else value


def measurement_to_row(record: MeasurementRecord) -> dict[str, Any]:
    """Flatten a complete record without rounding numeric observations."""

    if not record.is_complete:
        raise IncompleteMeasurementError([record.measurement_id])
    calibration = record.calibration
    plausibility = record.plausibility
    return {
        "Measurement_ID": record.measurement_id,
        "Image_ID": record.image_id,
        "Image_SHA256": record.image_sha256,
        "Image_Bytes": record.image_bytes,
        "Timestamp_UTC": record.timestamp_utc,
        "Software_Version": record.software_version,
        "Scale_px_per_mm": calibration.px_per_mm,
        "Calibration_Reference_px": _blank(calibration.reference_px),
        "Calibration_Reference_mm": _blank(calibration.reference_mm),
        "Length_Start_X": record.length_start[0],
        "Length_Start_Y": record.length_start[1],
        "Length_End_X": record.length_end[0],
        "Length_End_Y": record.length_end[1],
        "Length_px": record.length_px,
        "Length_mm": record.length_mm,
        "Width_Start_X": "" if record.width_start is None else record.width_start[0],
        "Width_Start_Y": "" if record.width_start is None else record.width_start[1],
        "Width_End_X": "" if record.width_end is None else record.width_end[0],
        "Width_End_Y": "" if record.width_end is None else record.width_end[1],
        "Width_px": _blank(record.width_px),
        "Width_mm": _blank(record.width_mm),
        "Length_Plausible_Range_mm": range_label(plausibility.length_range_mm),
        "Width_Plausible_Range_mm": range_label(plausibility.width_range_mm),
        "Flagged": "true" if record.flagged else "false",
        "Flag_Reason": record.flag_reason,
    }


def write_csv(
    records: tuple[MeasurementRecord, ...] | list[MeasurementRecord],
    path: str | Path,
) -> int:
    """Atomically write complete records to a UTF-8 CSV and return the row count.

    Existing output is left unchanged if any record is incomplete or if writing
    fails. Values are written from the model, not from rounded UI text.
    """

    items = tuple(records)
    if not items:
        raise ValueError("There are no measurements to export")
    missing = [record.measurement_id for record in items if not record.is_complete]
    if missing:
        raise IncompleteMeasurementError(missing)

    rows = [measurement_to_row(record) for record in items]
    destination = Path(path)
    parent = destination.parent
    if not parent.is_dir():
        raise FileNotFoundError(f"Export directory does not exist: {parent}")

    temporary_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temporary_name = handle.name
            writer = csv.DictWriter(handle, fieldnames=EXPORT_COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
            handle.flush()
            os.fsync(handle.fileno())
        Path(temporary_name).replace(destination)
        temporary_name = None
    finally:
        if temporary_name is not None:
            Path(temporary_name).unlink(missing_ok=True)
    return len(rows)
