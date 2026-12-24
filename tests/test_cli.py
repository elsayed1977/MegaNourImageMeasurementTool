"""Console entry-point behaviour without opening an interactive window."""

from __future__ import annotations

from mnimt import __version__
from mnimt.__main__ import main


def test_version_option_prints_version_and_returns_zero(capsys) -> None:
    assert main(["--version"]) == 0
    captured = capsys.readouterr()
    assert captured.out.strip() == __version__ == "0.244.0"
    assert captured.err == ""


def test_no_arguments_calls_gui_run(monkeypatch) -> None:
    calls: list[bool] = []
    monkeypatch.setattr("mnimt.gui.run", lambda: calls.append(True))
    assert main([]) == 0
    assert calls == [True]
