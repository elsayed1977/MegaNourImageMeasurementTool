"""End-to-end Tk workflow on a synthetic image (run under Xvfb on Linux CI)."""

from __future__ import annotations

import csv
import tkinter as tk
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from PIL import Image, ImageDraw

from mnimt.export import EXPORT_COLUMNS
from mnimt.gui import MeasurementApp

pytestmark = pytest.mark.gui


def _new_root() -> tk.Tk:
    try:
        return tk.Tk()
    except tk.TclError as exc:
        # Some hosted Windows Python installations ship tkinter without Tcl/Tk data.
        # The core/session/export tests still run there; GUI behaviour is exercised
        # on Ubuntu under Xvfb and on local Windows Python installations.
        pytest.skip(f"Tk runtime unavailable in this environment: {exc}")


def _click(app: MeasurementApp, root: tk.Tk, point: tuple[float, float]) -> None:
    x, y = app._to_canvas(point)
    app.on_canvas_click(SimpleNamespace(x=x, y=y))
    root.update()


def test_open_calibrate_measure_and_export_through_ui(tmp_path) -> None:
    image_path = tmp_path / "synthetic_ruler.png"
    image = Image.new("RGB", (500, 400), "white")
    ImageDraw.Draw(image).line((100, 100, 200, 100), fill="black", width=1)
    image.save(image_path)
    csv_path = tmp_path / "gui-export.csv"

    root = _new_root()
    root.geometry("1100x720+80+80")
    try:
        app = MeasurementApp(root)
        root.update()
        assert app.btn_length.instate(["disabled"])

        with patch("mnimt.gui.filedialog.askopenfilename", return_value=str(image_path)):
            app.open_image()
        root.update()
        assert app.session is not None
        assert app.session.image is not None
        assert app.session.calibration is None
        assert app.session.records == ()
        assert app.btn_length.instate(["disabled"])

        with patch("mnimt.gui.simpledialog.askfloat", return_value=20.0):
            app.start_calibration()
            _click(app, root, (100.0, 100.0))
            _click(app, root, (200.0, 100.0))  # 100 px = 20 mm -> 5 px/mm
        assert app.session.calibration is not None
        assert app.session.calibration.px_per_mm == pytest.approx(5.0)

        app.length_range_var.set("25-45")
        app.width_range_var.set("10-20")
        app.start_length()
        _click(app, root, (100.0, 100.0))
        _click(app, root, (255.8, 100.0))  # 155.8 px -> 31.16 mm
        assert len(app.session.records) == 1
        assert not app.session.records[0].is_complete
        assert app.btn_width.instate(["!disabled"])
        assert app.btn_length.instate(["disabled"])
        assert app.btn_export.instate(["disabled"])

        app.start_width()
        _click(app, root, (100.0, 130.0))
        _click(app, root, (160.0, 130.0))  # 60 px -> 12 mm
        record = app.session.records[0]
        assert record.is_complete
        assert record.length_mm == pytest.approx(31.16)
        assert record.width_mm == pytest.approx(12.0)
        assert record.flagged is False
        assert app.btn_export.instate(["!disabled"])
        assert len(app.table.get_children()) == 1

        with (
            patch("mnimt.gui.filedialog.asksaveasfilename", return_value=str(csv_path)),
            patch("mnimt.gui.messagebox.showinfo", return_value="ok"),
        ):
            app.export_csv()
        root.update()

        assert csv_path.exists()
        with csv_path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            assert tuple(reader.fieldnames or ()) == EXPORT_COLUMNS
        assert len(rows) == 1
        assert rows[0]["Flagged"] == "false"
        assert rows[0]["Software_Version"] == "0.244.0"
        assert float(rows[0]["Length_mm"]) == pytest.approx(31.16)
        assert float(rows[0]["Width_mm"]) == pytest.approx(12.0)
        assert len(rows[0]["Image_SHA256"]) == 64
    finally:
        root.destroy()


def test_ui_blocks_second_length_until_width_and_undo_unlocks(tmp_path) -> None:
    image_path = tmp_path / "synthetic_square.png"
    Image.new("RGB", (400, 300), "white").save(image_path)
    root = _new_root()
    root.geometry("1100x720+80+80")
    try:
        app = MeasurementApp(root)
        root.update()
        with patch("mnimt.gui.filedialog.askopenfilename", return_value=str(image_path)):
            app.open_image()
        root.update()
        with patch("mnimt.gui.simpledialog.askfloat", return_value=10.0):
            app.start_calibration()
            _click(app, root, (10.0, 10.0))
            _click(app, root, (110.0, 10.0))  # 100 px = 10 mm -> 10 px/mm
        app.start_length()
        _click(app, root, (20.0, 20.0))
        _click(app, root, (320.0, 20.0))  # 30 mm, width pending
        assert app.session is not None
        assert app.session.pending_record is not None
        assert app.btn_length.instate(["disabled"])
        app.undo_last()
        root.update()
        assert app.session.records == ()
        assert app.session.calibration is not None
        assert app.btn_length.instate(["!disabled"])
        assert app.btn_width.instate(["disabled"])
        assert app.btn_calibrate.instate(["!disabled"])
    finally:
        root.destroy()


def test_large_image_display_transform_and_new_image_reset(tmp_path) -> None:
    """Click coordinates are mapped to original pixels when the image is downscaled."""

    large_path = tmp_path / "large_synthetic.png"
    Image.new("RGB", (2400, 1600), "white").save(large_path)
    second_path = tmp_path / "second_synthetic.png"
    Image.new("RGB", (400, 300), "white").save(second_path)

    root = _new_root()
    root.geometry("1100x720+80+80")
    try:
        app = MeasurementApp(root)
        root.update()
        with patch("mnimt.gui.filedialog.askopenfilename", return_value=str(large_path)):
            app.open_image()
        root.update()
        assert app.display_scale < 1.0  # the 2400-px source is larger than the canvas

        with patch("mnimt.gui.simpledialog.askfloat", return_value=25.0):
            app.start_calibration()
            _click(app, root, (200.0, 200.0))
            _click(app, root, (700.0, 200.0))  # 500 source px = 25 mm => 20 px/mm
        assert app.session is not None and app.session.calibration is not None
        assert app.session.calibration.px_per_mm == pytest.approx(20.0)

        app.length_range_var.set("25-45")
        app.width_range_var.set("10-20")
        app.start_length()
        _click(app, root, (300.0, 300.0))
        _click(app, root, (1100.0, 300.0))  # 800 source px => 40 mm
        app.start_width()
        _click(app, root, (500.0, 500.0))
        _click(app, root, (500.0, 800.0))  # 300 source px => 15 mm

        record = app.session.records[0]
        assert record.length_px == pytest.approx(800.0)
        assert record.length_mm == pytest.approx(40.0)
        assert record.width_px == pytest.approx(300.0)
        assert record.width_mm == pytest.approx(15.0)
        assert record.flagged is False

        # Declining the discard confirmation keeps the complete current session intact.
        with (
            patch("mnimt.gui.filedialog.askopenfilename", return_value=str(second_path)),
            patch("mnimt.gui.messagebox.askyesno", return_value=False),
        ):
            app.open_image()
        assert app.session.records == (record,)
        assert app.session.calibration is not None

        # Accepting starts a fresh image-scoped session with no inherited calibration.
        with (
            patch("mnimt.gui.filedialog.askopenfilename", return_value=str(second_path)),
            patch("mnimt.gui.messagebox.askyesno", return_value=True),
        ):
            app.open_image()
        root.update()
        assert app.session is not None and app.session.image is not None
        assert app.session.image.image_id == "second_synthetic.png"
        assert app.session.calibration is None
        assert app.session.records == ()
        assert app.table.get_children() == ()
        assert app.length_range_var.get() == ""
        assert app.width_range_var.get() == ""
        assert app.btn_length.instate(["disabled"])
        assert app.btn_export.instate(["disabled"])
    finally:
        root.destroy()
