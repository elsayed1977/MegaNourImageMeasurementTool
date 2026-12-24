"""CSV export tests: full precision, provenance, flags and atomic behaviour."""

from __future__ import annotations

import csv
import math
from datetime import UTC, datetime

import pytest

from mnimt.core import PlausibilitySpec, PlausibleRange
from mnimt.export import EXPORT_COLUMNS, measurement_to_row, write_csv
from mnimt.session import IncompleteMeasurementError, MeasurementSession


def clock() -> datetime:
    return datetime(2026, 12, 24, 18, 0, 0, tzinfo=UTC)


def session_for_export(tmp_path, payload=b"synthetic-export-image"):
    image = tmp_path / "clove_001.png"
    image.write_bytes(payload)
    session = MeasurementSession(image, clock=clock, software_version="0.244.0-test")
    session.calibrate(reference_px=55.8, reference_mm=10.0)  # 5.58 px/mm
    return session


def test_export_columns_are_stable_and_provenance_complete(tmp_path) -> None:
    session = session_for_export(tmp_path)
    session.add_length((10.0, 20.0), (51.79, 20.0))  # 41.79 px
    session.add_width((10.0, 20.0), (10.0, 55.0))  # 35 px
    destination = tmp_path / "measurements.csv"
    count = write_csv(session.records, destination)
    assert count == 1

    with destination.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        assert tuple(reader.fieldnames or ()) == EXPORT_COLUMNS
    assert len(rows) == 1
    row = rows[0]
    record = session.records[0]
    assert row["Measurement_ID"] == "1"
    assert row["Image_ID"] == "clove_001.png"
    assert row["Image_SHA256"] == record.image_sha256
    assert len(row["Image_SHA256"]) == 64
    assert row["Image_Bytes"] == str(len(b"synthetic-export-image"))
    assert row["Timestamp_UTC"] == "2026-12-24T18:00:00Z"
    assert row["Software_Version"] == "0.244.0-test"
    assert float(row["Scale_px_per_mm"]) == pytest.approx(5.58)
    assert float(row["Calibration_Reference_px"]) == 55.8
    assert float(row["Calibration_Reference_mm"]) == 10.0
    assert float(row["Length_px"]) == pytest.approx(41.79)
    assert float(row["Length_mm"]) == pytest.approx(record.length_mm)
    assert float(row["Width_px"]) == pytest.approx(35.0)
    assert float(row["Width_mm"]) == pytest.approx(record.width_mm)
    assert row["Length_Start_X"] == "10.0"
    assert row["Length_Start_Y"] == "20.0"
    assert row["Width_Start_X"] == "10.0"
    assert row["Width_End_Y"] == "55.0"
    assert row["Length_Plausible_Range_mm"] == ""
    assert row["Width_Plausible_Range_mm"] == ""
    assert row["Flagged"] == "false"
    assert row["Flag_Reason"] == ""


def test_export_preserves_full_precision_not_rounded_table_text(tmp_path) -> None:
    session = session_for_export(tmp_path)
    # 41.79 px / 5.58 is 7.488... mm, which a UI would display as 7.49.
    session.add_length((0.0, 0.0), (41.79, 0.0))
    completed = session.add_width((0.0, 0.0), (0.0, 35.0))
    destination = tmp_path / "full_precision.csv"
    write_csv(session.records, destination)
    with destination.open(encoding="utf-8", newline="") as handle:
        row = next(csv.DictReader(handle))
    assert float(row["Length_mm"]) == completed.length_mm
    assert float(row["Width_mm"]) == completed.width_mm
    assert row["Length_mm"] != f"{completed.length_mm:.2f}"
    assert row["Width_mm"] != f"{completed.width_mm:.2f}"
    # Serialised float round-trips to exactly the in-memory double.
    assert float(row["Length_mm"]).hex() == completed.length_mm.hex()
    assert float(row["Width_mm"]).hex() == completed.width_mm.hex()


def test_export_includes_flag_reason_and_declared_ranges(tmp_path) -> None:
    session = session_for_export(tmp_path)
    session.set_plausibility(
        PlausibilitySpec(
            length_range_mm=PlausibleRange(25.0, 45.0),
            width_range_mm=PlausibleRange(10.0, 20.0),
        )
    )
    session.add_length((0.0, 0.0), (41.79, 0.0))  # about 7.49 mm
    session.add_width((0.0, 0.0), (0.0, 35.0))  # about 6.27 mm
    destination = tmp_path / "flagged.csv"
    write_csv(session.records, destination)
    with destination.open(encoding="utf-8", newline="") as handle:
        row = next(csv.DictReader(handle))
    assert row["Length_Plausible_Range_mm"] == "25-45"
    assert row["Width_Plausible_Range_mm"] == "10-20"
    assert row["Flagged"] == "true"
    assert "Length:" in row["Flag_Reason"]
    assert "Width:" in row["Flag_Reason"]


def test_multiple_rows_keep_order_and_identifiers(tmp_path) -> None:
    session = session_for_export(tmp_path)
    for _ in range(3):
        session.add_length((0.0, 0.0), (150.0, 0.0))
        session.add_width((0.0, 0.0), (0.0, 60.0))
    destination = tmp_path / "three.csv"
    assert write_csv(list(session.records), destination) == 3
    with destination.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert [row["Measurement_ID"] for row in rows] == ["1", "2", "3"]
    assert len({row["Timestamp_UTC"] for row in rows}) == 1
    assert all(row["Image_SHA256"] == rows[0]["Image_SHA256"] for row in rows)


def test_incomplete_record_is_never_exported(tmp_path) -> None:
    session = session_for_export(tmp_path)
    session.add_length((0.0, 0.0), (150.0, 0.0))
    destination = tmp_path / "must_not_exist.csv"
    with pytest.raises(IncompleteMeasurementError) as caught:
        write_csv(session.records, destination)
    assert caught.value.measurement_ids == (1,)
    assert not destination.exists()
    assert list(tmp_path.glob("*.tmp")) == []
    with pytest.raises(IncompleteMeasurementError):
        measurement_to_row(session.records[0])


def test_failed_export_does_not_overwrite_existing_file(tmp_path) -> None:
    session = session_for_export(tmp_path)
    session.add_length((0.0, 0.0), (150.0, 0.0))
    session.add_width((0.0, 0.0), (0.0, 60.0))
    destination = tmp_path / "measurements.csv"
    write_csv(session.records, destination)
    original = destination.read_bytes()
    session.add_length((0.0, 0.0), (160.0, 0.0))  # now incomplete
    with pytest.raises(IncompleteMeasurementError):
        write_csv(session.records, destination)
    assert destination.read_bytes() == original
    assert not list(tmp_path.glob("*.tmp"))


def test_empty_export_and_missing_directory_are_rejected(tmp_path) -> None:
    session = session_for_export(tmp_path)
    with pytest.raises(ValueError, match="no measurements"):
        write_csv(session.records, tmp_path / "empty.csv")
    session.add_length((0.0, 0.0), (150.0, 0.0))
    session.add_width((0.0, 0.0), (0.0, 60.0))
    with pytest.raises(FileNotFoundError):
        write_csv(session.records, tmp_path / "missing-dir" / "out.csv")


def test_non_finite_measurements_cannot_reach_export(tmp_path) -> None:
    # The core rejects non-finite coordinates before a record is created.
    session = session_for_export(tmp_path)
    with pytest.raises(ValueError):
        session.add_length((0.0, 0.0), (math.nan, 0.0))
    assert session.records == ()


def test_write_failure_cleans_temp_file_and_preserves_destination(
    tmp_path, monkeypatch
) -> None:
    session = session_for_export(tmp_path)
    session.add_length((0.0, 0.0), (150.0, 0.0))
    session.add_width((0.0, 0.0), (0.0, 60.0))
    destination = tmp_path / "existing.csv"
    destination.write_bytes(b"previous-complete-export")

    def fail_replace(self, target):
        raise OSError("simulated disk failure during replacement")

    monkeypatch.setattr("pathlib.Path.replace", fail_replace)
    with pytest.raises(OSError, match="simulated disk failure"):
        write_csv(session.records, destination)

    assert destination.read_bytes() == b"previous-complete-export"
    assert list(tmp_path.glob(f".{destination.name}.*.tmp")) == []
