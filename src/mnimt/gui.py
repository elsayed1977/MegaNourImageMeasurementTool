"""Clean desktop interface for manual research measurements.

This is the corrected successor interface, not the legacy v0.243 monolith. It
contains only the manual workflow backed by the tested core in ``mnimt.core`` and
``mnimt.session``: open image, calibrate, length then width, inspect and export.
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

from PIL import Image, ImageTk

from . import __version__
from .core import PlausibilitySpec, Point, parse_range, two_point_distance
from .export import write_csv
from .session import (
    MeasurementError,
    MeasurementRecord,
    MeasurementSession,
)

IMAGE_FILETYPES = [
    ("Images", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff"),
    ("PNG", "*.png"),
    ("JPEG", "*.jpg *.jpeg"),
    ("TIFF", "*.tif *.tiff"),
    ("Bitmap", "*.bmp"),
    ("All files", "*.*"),
]


class MeasurementApp:
    """Tkinter desktop application using a single image-scoped session."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(f"Mega Nour Image Measurement Tool {__version__}")
        self.root.geometry("1220x760")
        self.root.minsize(980, 640)

        self.session: MeasurementSession | None = None
        self.original_image: Image.Image | None = None
        self._photo: ImageTk.PhotoImage | None = None
        self.display_scale = 1.0
        self.image_left = 0.0
        self.image_top = 0.0
        self.mode: str | None = None
        self.points: list[Point] = []

        self.image_var = tk.StringVar(value="No image loaded")
        self.sha_var = tk.StringVar(value="")
        self.calibration_var = tk.StringVar(value="Not calibrated")
        self.instructions_var = tk.StringVar(
            value="Open an image, calibrate it, then measure length followed by width."
        )
        self.status_var = tk.StringVar(value="Ready")
        self.length_range_var = tk.StringVar(value="")
        self.width_range_var = tk.StringVar(value="")

        self._build_ui()
        self.root.bind("<Escape>", self.cancel_pending)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.update_controls()

    # ------------------------------------------------------------------ layout
    def _build_ui(self) -> None:
        toolbar = ttk.Frame(self.root, padding=(10, 8))
        toolbar.pack(side=tk.TOP, fill=tk.X)
        self.btn_open = ttk.Button(toolbar, text="Open image…", command=self.open_image)
        self.btn_calibrate = ttk.Button(toolbar, text="Calibrate", command=self.start_calibration)
        self.btn_length = ttk.Button(toolbar, text="Measure length", command=self.start_length)
        self.btn_width = ttk.Button(toolbar, text="Measure width", command=self.start_width)
        self.btn_undo = ttk.Button(toolbar, text="Undo last", command=self.undo_last)
        self.btn_export = ttk.Button(toolbar, text="Export CSV…", command=self.export_csv)
        for button in (
            self.btn_open,
            self.btn_calibrate,
            self.btn_length,
            self.btn_width,
            self.btn_undo,
            self.btn_export,
        ):
            button.pack(side=tk.LEFT, padx=(0, 6))

        ttk.Label(
            self.root,
            textvariable=self.instructions_var,
            padding=(12, 0, 12, 6),
            foreground="#1f4e79",
        ).pack(side=tk.TOP, anchor=tk.W)

        panes = ttk.Panedwindow(self.root, orient=tk.HORIZONTAL)
        panes.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 6))

        self.canvas = tk.Canvas(panes, background="#202124", highlightthickness=0)
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        panes.add(self.canvas, weight=3)

        side = ttk.Frame(panes, padding=(10, 0, 0, 0))
        panes.add(side, weight=2)

        info = ttk.LabelFrame(side, text="Image and calibration", padding=8)
        info.pack(fill=tk.X)
        ttk.Label(info, textvariable=self.image_var, wraplength=420, justify=tk.LEFT).pack(
            anchor=tk.W
        )
        ttk.Label(info, textvariable=self.sha_var, wraplength=420, justify=tk.LEFT).pack(
            anchor=tk.W, pady=(3, 0)
        )
        ttk.Label(info, textvariable=self.calibration_var, wraplength=420, justify=tk.LEFT).pack(
            anchor=tk.W, pady=(3, 0)
        )

        plausibility = ttk.LabelFrame(side, text="Optional plausibility screening (mm)", padding=8)
        plausibility.pack(fill=tk.X, pady=(8, 0))
        row = ttk.Frame(plausibility)
        row.pack(fill=tk.X)
        ttk.Label(row, text="Length range:").grid(row=0, column=0, sticky=tk.W)
        self.length_range_entry = ttk.Entry(row, textvariable=self.length_range_var, width=12)
        self.length_range_entry.grid(row=0, column=1, sticky=tk.W, padx=(6, 14))
        ttk.Label(row, text="Width range:").grid(row=0, column=2, sticky=tk.W)
        self.width_range_entry = ttk.Entry(row, textvariable=self.width_range_var, width=12)
        self.width_range_entry.grid(row=0, column=3, sticky=tk.W, padx=(6, 0))
        ttk.Label(
            plausibility,
            text="Write min-max, e.g. 25-45. Screening is a flag, not calibration proof; "
            "settings lock after the first measurement.",
            wraplength=420,
            justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(5, 0))

        measurements = ttk.LabelFrame(side, text="Measurements", padding=8)
        measurements.pack(fill=tk.BOTH, expand=True, pady=(8, 0))
        columns = ("id", "length_px", "length_mm", "width_px", "width_mm", "flagged")
        self.table = ttk.Treeview(
            measurements, columns=columns, show="headings", selectmode="browse", height=10
        )
        headings = {
            "id": ("#", 42),
            "length_px": ("Length px", 92),
            "length_mm": ("Length mm", 96),
            "width_px": ("Width px", 86),
            "width_mm": ("Width mm", 90),
            "flagged": ("Flagged", 100),
        }
        for key, (heading, width) in headings.items():
            self.table.heading(key, text=heading)
            self.table.column(key, width=width, minwidth=40, anchor=tk.CENTER, stretch=True)
        yscroll = ttk.Scrollbar(measurements, orient=tk.VERTICAL, command=self.table.yview)
        xscroll = ttk.Scrollbar(measurements, orient=tk.HORIZONTAL, command=self.table.xview)
        self.table.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        measurements.rowconfigure(0, weight=1)
        measurements.columnconfigure(0, weight=1)

        ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            padding=(8, 4),
        ).pack(side=tk.BOTTOM, fill=tk.X)

    # --------------------------------------------------------------- workflow
    def update_controls(self) -> None:
        has_image = self.session is not None and self.session.image is not None
        calibrated = has_image and self.session is not None and self.session.calibration is not None
        records = () if self.session is None else self.session.records
        has_records = bool(records)
        pending = has_image and self.session is not None and self.session.pending_record is not None

        def state(enabled: bool) -> str:
            return "normal" if enabled else "disabled"

        self.btn_calibrate.configure(state=state(has_image and not has_records))
        self.btn_length.configure(state=state(calibrated and not pending))
        self.btn_width.configure(state=state(calibrated and pending))
        self.btn_undo.configure(state=state(has_records))
        self.btn_export.configure(state=state(bool(records) and not pending))
        entry_state = state(has_image and not has_records)
        self.length_range_entry.configure(state=entry_state)
        self.width_range_entry.configure(state=entry_state)

    def _set_mode(self, mode: str | None, instruction: str) -> None:
        self.mode = mode
        self.points = []
        self.instructions_var.set(instruction)
        self._redraw()

    def open_image(self) -> None:
        path = filedialog.askopenfilename(title="Open image", filetypes=IMAGE_FILETYPES)
        if not path:
            return
        if (
            self.session is not None
            and self.session.records
            and not messagebox.askyesno(
                "Discard measurements?",
                "Opening another image starts a new image-scoped session and clears the "
                "current measurements and calibration. Export first if you need them. Continue?",
                parent=self.root,
            )
        ):
            return
        try:
            with Image.open(path) as opened:
                opened.load()
                image = opened.copy()
        except Exception as exc:
            messagebox.showerror("Open image", f"Could not open the image:\n{exc}", parent=self.root)
            return
        try:
            session = MeasurementSession(path)
        except Exception as exc:
            messagebox.showerror("Open image", f"Could not fingerprint the image:\n{exc}", parent=self.root)
            return

        self.session = session
        self.original_image = image
        self.length_range_var.set("")
        self.width_range_var.set("")
        self.image_var.set(f"Image: {session.image.image_id}  ({image.width} × {image.height} px)")
        self.sha_var.set(f"SHA-256: {session.image.sha256}")
        self.calibration_var.set("Not calibrated — click Calibrate")
        self._set_mode(None, "Click Calibrate, then select two points on a known reference.")
        self._refresh_measurements()
        self.status_var.set("Image loaded; a fresh image-scoped session has started.")
        self.update_controls()

    def start_calibration(self) -> None:
        if self.session is None or self.original_image is None:
            return
        if self.session.records:
            messagebox.showinfo(
                "Calibration locked",
                "Undo or clear existing measurements before recalibrating this image.",
                parent=self.root,
            )
            return
        self._set_mode(
            "calibrate",
            "Calibration: click the first endpoint of the known reference (Esc to cancel).",
        )
        self.status_var.set("Calibration: choose the first reference point.")

    def _current_plausibility(self) -> PlausibilitySpec:
        return PlausibilitySpec(
            length_range_mm=parse_range(self.length_range_var.get()),
            width_range_mm=parse_range(self.width_range_var.get()),
        )

    def start_length(self) -> None:
        if self.session is None or self.session.calibration is None:
            messagebox.showwarning(
                "Calibration required", "Calibrate this image first.", parent=self.root
            )
            return
        if self.session.pending_record is not None:
            return
        if not self.session.records:
            try:
                self.session.set_plausibility(self._current_plausibility())
            except (ValueError, TypeError, MeasurementError) as exc:
                messagebox.showerror("Plausibility range", str(exc), parent=self.root)
                return
        self._set_mode(
            "length",
            "Length: click two endpoints along the object's length (Esc to cancel).",
        )
        self.status_var.set("Length: choose the first endpoint.")

    def start_width(self) -> None:
        if self.session is None or self.session.pending_record is None:
            messagebox.showwarning(
                "Length required", "Complete a length measurement first.", parent=self.root
            )
            return
        record = self.session.pending_record
        self._set_mode(
            "width",
            f"Width for measurement #{record.measurement_id}: click two endpoints (Esc to cancel).",
        )
        self.status_var.set(f"Width for measurement #{record.measurement_id}: choose the first endpoint.")

    def cancel_pending(self, event: object | None = None) -> None:
        if self.mode is None and not self.points:
            return
        self._set_mode(None, "Pending points cancelled. Choose a measurement action when ready.")
        self.status_var.set("Pending clicks cancelled.")

    def close(self) -> None:
        if (
            self.session is not None
            and self.session.records
            and not messagebox.askyesno(
                "Exit MNIMT?",
                "There are measurements in memory. Export first if you need them. Exit anyway?",
                parent=self.root,
            )
        ):
            return
        self.root.destroy()

    # --------------------------------------------------------------- canvas/UI
    def _on_canvas_resize(self, event: object | None = None) -> None:
        self._redraw()

    def _to_canvas(self, point: Point) -> tuple[float, float]:
        return (
            self.image_left + point[0] * self.display_scale,
            self.image_top + point[1] * self.display_scale,
        )

    def _from_canvas(self, x: float, y: float) -> Point | None:
        if self.original_image is None or self._photo is None or self.display_scale <= 0:
            return None
        px = (x - self.image_left) / self.display_scale
        py = (y - self.image_top) / self.display_scale
        if 0.0 <= px <= self.original_image.width and 0.0 <= py <= self.original_image.height:
            return (px, py)
        return None

    def _redraw(self, event: object | None = None) -> None:
        if self.original_image is None or self.session is None:
            return
        canvas_width = max(self.canvas.winfo_width(), 1)
        canvas_height = max(self.canvas.winfo_height(), 1)
        if canvas_width <= 1 or canvas_height <= 1:
            return
        width, height = self.original_image.size
        scale = min(canvas_width / width, canvas_height / height, 1.0)
        shown_width = max(1, int(round(width * scale)))
        shown_height = max(1, int(round(height * scale)))
        if shown_width == width and shown_height == height:
            display_image = self.original_image
        else:
            display_image = self.original_image.resize(
                (shown_width, shown_height), Image.Resampling.LANCZOS
            )
        self._photo = ImageTk.PhotoImage(display_image)
        self.display_scale = scale
        self.image_left = (canvas_width - shown_width) / 2.0
        self.image_top = (canvas_height - shown_height) / 2.0
        self.canvas.delete("all")
        self.canvas.create_image(
            self.image_left, self.image_top, anchor=tk.NW, image=self._photo, tags="image"
        )
        for record in self.session.records:
            self._draw_record(record)
        if self.points:
            x, y = self._to_canvas(self.points[0])
            self.canvas.create_oval(
                x - 5, y - 5, x + 5, y + 5, outline="#ffd54f", width=2, tags="pending"
            )

    def _draw_record(self, record: MeasurementRecord) -> None:
        colour = "#ff5252" if not record.flagged else "#ffb300"
        start = self._to_canvas(record.length_start)
        end = self._to_canvas(record.length_end)
        self.canvas.create_line(*start, *end, fill=colour, width=2, tags="measurement")
        self.canvas.create_text(
            (start[0] + end[0]) / 2,
            (start[1] + end[1]) / 2 - 10,
            text=f"L{record.measurement_id}: {record.length_mm:.3f} mm",
            fill="#ffffff",
            tags="measurement",
        )
        if record.width_start is not None and record.width_end is not None:
            width_start = self._to_canvas(record.width_start)
            width_end = self._to_canvas(record.width_end)
            self.canvas.create_line(
                *width_start, *width_end, fill="#4caf50", width=2, tags="measurement"
            )
            self.canvas.create_text(
                (width_start[0] + width_end[0]) / 2,
                (width_start[1] + width_end[1]) / 2 + 10,
                text=f"W{record.measurement_id}: {record.width_mm:.3f} mm",
                fill="#ffffff",
                tags="measurement",
            )

    def on_canvas_click(self, event: tk.Event) -> None:
        if self.mode is None or self.session is None:
            return
        point = self._from_canvas(event.x, event.y)
        if point is None:
            self.status_var.set("Click inside the displayed image.")
            return
        self.points.append(point)
        if len(self.points) == 1:
            self.status_var.set("First point recorded; choose the second point (Esc to cancel).")
            self._redraw()
            return
        if len(self.points) < 2:
            return
        first, second = self.points[0], self.points[1]
        self.points = []
        current_mode = self.mode
        self.mode = None
        if current_mode == "calibrate":
            self._finish_calibration(first, second)
        elif current_mode == "length":
            self._finish_length(first, second)
        elif current_mode == "width":
            self._finish_width(first, second)
        self._redraw()
        self._refresh_measurements()
        self.update_controls()

    def _finish_calibration(self, first: Point, second: Point) -> None:
        assert self.session is not None
        try:
            reference_px = two_point_distance(first, second)
        except ValueError as exc:
            messagebox.showerror("Calibration", str(exc), parent=self.root)
            return
        if reference_px <= 0.0:
            messagebox.showerror(
                "Calibration", "Reference endpoints must be distinct.", parent=self.root
            )
            return
        known_mm = simpledialog.askfloat(
            "Calibration reference",
            "Known length of the selected reference in millimetres (mm):",
            parent=self.root,
            minvalue=0.0,
        )
        if known_mm is None:
            self.instructions_var.set("Calibration cancelled. Choose an action when ready.")
            self.status_var.set("Calibration cancelled.")
            return
        try:
            calibration = self.session.calibrate(reference_px, known_mm)
        except (ValueError, MeasurementError) as exc:
            messagebox.showerror("Calibration", str(exc), parent=self.root)
            return
        self.calibration_var.set(
            f"Calibrated: {calibration.px_per_mm:.9g} px/mm "
            f"(reference {calibration.reference_px:g} px = {calibration.reference_mm:g} mm)"
        )
        self.instructions_var.set("Calibrated. Choose Measure length to record the first object.")
        self.status_var.set("Calibration applied to this image only.")

    def _finish_length(self, first: Point, second: Point) -> None:
        assert self.session is not None
        try:
            record = self.session.add_length(first, second)
        except (ValueError, MeasurementError) as exc:
            messagebox.showerror("Length measurement", str(exc), parent=self.root)
            return
        self.instructions_var.set(f"Measurement #{record.measurement_id}: now choose Measure width.")
        self.status_var.set(
            f"Length #{record.measurement_id}: {record.length_px:.6g} px = {record.length_mm:.6g} mm."
        )

    def _finish_width(self, first: Point, second: Point) -> None:
        assert self.session is not None
        try:
            record = self.session.add_width(first, second)
        except (ValueError, MeasurementError) as exc:
            messagebox.showerror("Width measurement", str(exc), parent=self.root)
            return
        flag = " FLAGGED: " + record.flag_reason if record.flagged else ""
        self.instructions_var.set("Measurement complete. Start another length or export CSV.")
        self.status_var.set(
            f"Measurement #{record.measurement_id} complete: width {record.width_mm:.6g} mm.{flag}"
        )

    def _refresh_measurements(self) -> None:
        for item in self.table.get_children():
            self.table.delete(item)
        if self.session is None:
            return
        for record in self.session.records:
            self.table.insert(
                "",
                tk.END,
                values=(
                    record.measurement_id,
                    f"{record.length_px:.2f}",
                    f"{record.length_mm:.3f}",
                    "" if record.width_px is None else f"{record.width_px:.2f}",
                    "" if record.width_mm is None else f"{record.width_mm:.3f}",
                    "Yes" if record.flagged else "No",
                ),
            )

    def undo_last(self) -> None:
        if self.session is None:
            return
        try:
            removed = self.session.undo_last()
        except MeasurementError as exc:
            messagebox.showinfo("Undo", str(exc), parent=self.root)
            return
        self.mode = None
        self.points = []
        self._refresh_measurements()
        self.update_controls()
        self._redraw()
        self.instructions_var.set("Last measurement removed. Choose an action when ready.")
        self.status_var.set(f"Removed measurement #{removed.measurement_id}.")

    def export_csv(self) -> None:
        if self.session is None or not self.session.records:
            return
        try:
            self.session.require_complete()
        except MeasurementError as exc:
            messagebox.showwarning("Export", str(exc), parent=self.root)
            return
        initial = Path(self.session.image.image_id).stem + "_measurements.csv"
        path = filedialog.asksaveasfilename(
            title="Export measurements",
            defaultextension=".csv",
            initialfile=initial,
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            count = write_csv(self.session.records, path)
        except Exception as exc:
            messagebox.showerror("Export", f"Could not export measurements:\n{exc}", parent=self.root)
            return
        self.instructions_var.set("Export complete. Data were written from full-precision records.")
        self.status_var.set(f"Exported {count} complete measurement(s) to {Path(path).name}.")
        messagebox.showinfo(
            "Export complete",
            f"Exported {count} measurement(s) with provenance and full-precision values.",
            parent=self.root,
        )


def run() -> None:
    root = tk.Tk()
    MeasurementApp(root)
    root.mainloop()


if __name__ == "__main__":  # pragma: no cover - manual launch
    run()
