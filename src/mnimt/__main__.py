"""Command-line entry point for MNIMT."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from . import __version__


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mnimt",
        description="Mega Nour Image Measurement Tool — offline manual image measurement",
    )
    parser.add_argument("--version", action="store_true", help="print the software version and exit")
    arguments = parser.parse_args(argv)
    if arguments.version:
        print(__version__)
        return 0
    try:
        from .gui import run
    except ImportError as exc:  # pragma: no cover - depends on local Tk/Pillow installation
        parser.exit(2, f"mnimt could not load its desktop interface: {exc}\n")
    run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
