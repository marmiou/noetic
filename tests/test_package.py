"""Tests for the Noetic package foundation."""

from noetic import __version__


def test_package_exposes_version() -> None:
    assert __version__ == "0.1.0"
