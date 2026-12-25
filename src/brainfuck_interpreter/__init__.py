"""Brainfuck interpreter with bracket-matching and a tape, built from scratch."""

from .interpreter import BrainfuckError, run

__version__ = "0.1.0"

__all__ = ["BrainfuckError", "run"]
