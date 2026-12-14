"""Command-line interface for Noetic."""

import argparse

from noetic import __version__


def main() -> int:
    """Run the Noetic command-line interface."""
    parser = argparse.ArgumentParser(
        prog="noetic",
        description="A framework for testing prompt-injection resistance.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.parse_args()
    return 0
