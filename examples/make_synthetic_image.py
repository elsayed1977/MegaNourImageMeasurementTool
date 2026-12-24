"""Generate a small synthetic ruler image for a workflow demonstration.

This writes a non-research fixture only. The source image and any CSV exported from it
must not be presented as experimental data.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw


def make_ruler(path: Path) -> None:
    image = Image.new("RGB", (500, 400), "white")
    draw = ImageDraw.Draw(image)
    # 100-pixel reference line. If calibrated as 20 mm, scale is 5 px/mm.
    draw.line((100, 100, 200, 100), fill="black", width=2)
    draw.line((100, 100, 100, 112), fill="black", width=2)
    draw.line((200, 100, 200, 112), fill="black", width=2)
    image.save(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="destination PNG path")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    make_ruler(args.output)
    print(f"Wrote synthetic fixture: {args.output}")


if __name__ == "__main__":
    main()
