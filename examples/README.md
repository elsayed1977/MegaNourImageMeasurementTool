# Synthetic example image (not research data)

The repository intentionally contains no specimen images or measurement spreadsheets.
To try the manual workflow, generate a synthetic ruler-like PNG locally:

```bash
python examples/make_synthetic_image.py synthetic_ruler.png
python -m mnimt
```

Open the generated file, click **Calibrate**, and select the two ends of the drawn black
reference line. Enter its known length as `20` mm (the line is 100 pixels long, so scale
is 5 px/mm). Optionally enter length range `25-45`; then measure a horizontal length and
a width as described in [`docs/user-manual-en.md`](../docs/user-manual-en.md).

The image is generated at runtime and is not committed. It is only a workflow fixture:
the numbers obtained from it are synthetic checks, not scientific validation evidence.
