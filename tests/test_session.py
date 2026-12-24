"""Image-scoped workflow tests: calibration isolation, pairing, provenance, flags."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime

import pytest

from mnimt.core import PlausibilitySpec, PlausibleRange
from mnimt.session import (
    Calibration,
    CalibrationLockedError,
    CalibrationRequiredError,
    ImageNotLoadedError,
    MeasurementError,
    MeasurementSession,
    NoPendingMeasurementError,
    PendingWidthError,
)


def fixed_clock() -> datetime:
    return datetime(2026, 12, 24, 17, 30, 45, 123456, tzinfo=UTC)


def make_image(tmp_path, name: str = "specimen.png", payload: bytes = b"synthetic-image-A"):
    path = tmp_path / name
    path.write_bytes(payload)
    return path


def calibrated_session(tmp_path, name: str = "specimen.png", payload: bytes = b"synthetic-image-A"):
    path = make_image(tmp_path, name, payload)
    session = MeasurementSession(path, clock=fixed_clock, software_version="0.244.0-test")
    session.calibrate(reference_px=100.0, reference_mm=20.0)  # 5 px/mm
    return session, path


def test_image_identity_sha256_and_size(tmp_path) -> None:
    payload = b"synthetic-image-contents\x00\x01"
    path = make_image(tmp_path, "probe.png", payload)
    session = MeasurementSession(path, clock=fixed_clock, software_version="test-build")
    assert session.image is not None
    assert session.image.image_id == "probe.png"
    assert session.image.sha256 == hashlib.sha256(payload).hexdigest()
    assert session.image.size_bytes == len(payload)


def test_missing_or_empty_image_is_rejected_without_replacing_state(tmp_path) -> None:
    session, _ = calibrated_session(tmp_path)
    original = session.image
    with pytest.raises(FileNotFoundError):
        session.load_image(tmp_path / "does-not-exist.png")
    empty = tmp_path / "empty.png"
    empty.write_bytes(b"")
    with pytest.raises(ValueError):
        session.load_image(empty)
    assert session.image == original
    assert session.calibration is not None


def test_requires_image_and_positive_calibration(tmp_path) -> None:
    empty = MeasurementSession()
    with pytest.raises(ImageNotLoadedError):
        empty.add_length((0.0, 0.0), (10.0, 0.0))
    session = MeasurementSession(make_image(tmp_path), clock=fixed_clock)
    with pytest.raises(CalibrationRequiredError):
        session.add_length((0.0, 0.0), (50.0, 0.0))
    with pytest.raises(ValueError):
        session.calibrate(reference_px=100.0, reference_mm=0.0)
    assert session.calibration is None
    assert session.records == ()


def test_complete_measurement_carries_required_provenance(tmp_path) -> None:
    session, _ = calibrated_session(tmp_path)
    length = session.add_length((10.0, 20.0), (60.0, 20.0))  # 50 px -> 10 mm
    assert not length.is_complete
    assert session.pending_record == length
    assert length.timestamp_utc == "2026-12-24T17:30:45Z"
    assert length.software_version == "0.244.0-test"
    assert length.image_id == "specimen.png"
    assert length.image_sha256 == hashlib.sha256(b"synthetic-image-A").hexdigest()
    assert length.image_bytes == len(b"synthetic-image-A")
    assert length.scale_px_per_mm == 5.0
    assert length.calibration.reference_px == 100.0
    assert length.calibration.reference_mm == 20.0
    assert length.length_px == pytest.approx(50.0)
    assert length.length_mm == pytest.approx(10.0)

    completed = session.add_width((10.0, 15.0), (10.0, 40.0))  # 25 px -> 5 mm
    assert completed.is_complete
    assert completed.width_px == pytest.approx(25.0)
    assert completed.width_mm == pytest.approx(5.0)
    assert completed.length_start == length.length_start
    assert completed.timestamp_utc == length.timestamp_utc
    assert session.pending_record is None
    assert session.records == (completed,)


def test_calibration_change_is_locked_until_records_are_undone(tmp_path) -> None:
    session, _ = calibrated_session(tmp_path)
    session.add_length((0.0, 0.0), (50.0, 0.0))
    with pytest.raises(CalibrationLockedError):
        session.calibrate(reference_px=200.0, reference_mm=20.0)
    with pytest.raises(CalibrationLockedError):
        session.set_calibration(Calibration(10.0))
    assert session.calibration is not None
    assert session.calibration.px_per_mm == 5.0
    removed = session.undo_last()
    assert removed.measurement_id == 1
    assert session.records == ()
    assert session.pending_record is None
    # With no remaining records, a new calibration is allowed.
    replacement = session.calibrate(reference_px=200.0, reference_mm=20.0)
    assert replacement.px_per_mm == pytest.approx(10.0)


def test_loading_new_image_resets_calibration_records_and_ranges(tmp_path) -> None:
    session, _ = calibrated_session(tmp_path, "first.png", b"first")
    session.set_plausibility(
        PlausibilitySpec(length_range_mm=PlausibleRange(25.0, 45.0))
    )
    session.add_length((0.0, 0.0), (50.0, 0.0))
    session.add_width((0.0, 0.0), (0.0, 25.0))
    second = make_image(tmp_path, "second.png", b"second-different-bytes")
    identity = session.load_image(second)
    assert identity.image_id == "second.png"
    assert session.calibration is None
    assert session.plausibility.is_empty
    assert session.records == ()
    with pytest.raises(CalibrationRequiredError):
        session.add_length((0.0, 0.0), (10.0, 0.0))
    # A different image must not inherit the previous image's px/mm.
    session.calibrate(reference_px=111.6, reference_mm=20.0)
    assert session.calibration is not None
    assert session.calibration.px_per_mm == pytest.approx(5.58)


def test_length_width_pairing_is_strict(tmp_path) -> None:
    session, _ = calibrated_session(tmp_path)
    with pytest.raises(NoPendingMeasurementError):
        session.add_width((0.0, 0.0), (0.0, 20.0))
    first = session.add_length((0.0, 0.0), (60.0, 0.0))
    with pytest.raises(PendingWidthError):
        session.add_length((0.0, 10.0), (70.0, 10.0))
    completed = session.add_width((0.0, 10.0), (0.0, 35.0))
    assert completed.measurement_id == first.measurement_id == 1
    with pytest.raises(NoPendingMeasurementError):
        session.add_width((0.0, 0.0), (0.0, 20.0))
    second = session.add_length((100.0, 100.0), (200.0, 100.0))
    assert second.measurement_id == 2
    assert session.records[0] == completed


def test_identical_endpoints_are_rejected_and_do_not_create_records(tmp_path) -> None:
    session, _ = calibrated_session(tmp_path)
    with pytest.raises(ValueError, match="distinct"):
        session.add_length((4.0, 5.0), (4.0, 5.0))
    assert session.records == ()
    session.add_length((0.0, 0.0), (50.0, 0.0))
    with pytest.raises(ValueError, match="distinct"):
        session.add_width((2.0, 2.0), (2.0, 2.0))
    pending = session.pending_record
    assert pending is not None
    assert pending.width_px is None
    assert pending.length_px == pytest.approx(50.0)


def test_plausibility_flags_are_recorded_and_locked(tmp_path) -> None:
    session, _ = calibrated_session(tmp_path)
    spec = PlausibilitySpec(
        length_range_mm=PlausibleRange(25.0, 45.0),
        width_range_mm=PlausibleRange(10.0, 20.0),
    )
    session.set_plausibility(spec)
    # 50 px / 5 = 10 mm length (flagged low); 25 px / 5 = 5 mm width (flagged low).
    session.add_length((0.0, 0.0), (50.0, 0.0))
    with pytest.raises(MeasurementError, match="cannot change"):
        session.set_plausibility(PlausibilitySpec())
    record = session.add_width((0.0, 0.0), (0.0, 25.0))
    assert record.flagged is True
    assert "Length: 10 mm is outside" in record.flag_reason
    assert "Width: 5 mm is outside" in record.flag_reason
    assert record.plausibility == spec


def test_in_range_measurement_is_not_flagged(tmp_path) -> None:
    session, _ = calibrated_session(tmp_path)
    session.set_plausibility(
        PlausibilitySpec(
            length_range_mm=PlausibleRange(25.0, 45.0),
            width_range_mm=PlausibleRange(10.0, 20.0),
        )
    )
    # 158.85 px / 5 = 31.77 mm length; 60 px / 5 = 12 mm width.
    session.add_length((0.0, 0.0), (158.85, 0.0))
    record = session.add_width((0.0, 0.0), (0.0, 60.0))
    assert record.length_mm == pytest.approx(31.77)
    assert record.width_mm == pytest.approx(12.0)
    assert record.flagged is False
    assert record.flag_reason == ""


def test_out_of_range_length_is_flagged_before_width_is_entered(tmp_path) -> None:
    session, _ = calibrated_session(tmp_path)
    session.set_plausibility(
        PlausibilitySpec(length_range_mm=PlausibleRange(25.0, 45.0))
    )
    pending = session.add_length((0.0, 0.0), (50.0, 0.0))  # 10 mm
    assert pending.flagged is True
    assert pending.is_complete is False


def test_clear_measurements_allows_new_protocol_on_same_image(tmp_path) -> None:
    session, _ = calibrated_session(tmp_path)
    session.add_length((0.0, 0.0), (50.0, 0.0))
    session.add_width((0.0, 0.0), (0.0, 25.0))
    session.clear_measurements()
    assert session.records == ()
    assert session.pending_record is None
    assert session.calibration is not None
    assert session.calibration.px_per_mm == 5.0
    with pytest.raises(MeasurementError, match="no measurement to undo"):
        session.undo_last()
    session.set_plausibility(PlausibilitySpec())
    assert session.plausibility.is_empty


def test_naive_clock_is_interpreted_as_utc(tmp_path) -> None:
    session = MeasurementSession(
        make_image(tmp_path),
        clock=lambda: datetime(2026, 1, 2, 3, 4, 5),
        software_version="test",
    )
    session.calibrate(reference_px=50.0, reference_mm=10.0)
    record = session.add_length((0.0, 0.0), (10.0, 0.0))
    assert record.timestamp_utc == "2026-01-02T03:04:05Z"
