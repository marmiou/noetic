"""Tests for the Noetic command-line interface."""

import subprocess
import sys

import pytest

from noetic.cli import main


def test_cli_main_returns_success(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["noetic"])
    assert main() == 0


def test_module_entry_point_displays_version() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "noetic", "--version"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert result.stdout.strip() == "noetic 0.1.0"
