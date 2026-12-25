"""A Brainfuck interpreter - built from scratch - executes programs
in the esoteric language whose entire instruction set is eight
single-character commands operating on an infinite tape of memory
cells and a single data pointer: `>`/`<` move the pointer,
`+`/`-` change the current cell, `.`/`,` output/input a byte,
and `[`/`]` form a while-loop that repeats its body as long as the
current cell is nonzero.

## Why every matching `[`/`]` pair is located once, before
execution starts, rather than scanning forward or backward for the
matching bracket every time a loop is entered or exited

A loop can be entered and exited many times during execution (once
per iteration), and each entry or exit needs to know exactly where
its matching bracket is - scanning the source for it from scratch
every single time would make a program's total work scale with both
its number of brackets and its number of loop iterations combined,
turning what should be a cheap jump into a hot, repeated linear
scan. Building a single bracket-to-bracket map up front costs one
pass over the source and turns every subsequent jump into a direct
O(1) lookup, however many times that loop actually runs.

## Why that bracket-matching pass uses an explicit stack rather
than counting nesting depth with a running integer

A running depth counter can confirm that brackets balance overall,
but it cannot answer "which specific `[` does *this* `]` close" -
multiple loops can be open at once, nested or sequential, and only
a stack naturally tracks *which* open bracket is the most recent
one still waiting for its close, which is exactly the one a `]`
must pair with. Pushing a `[`'s position and popping it when its
`]` is found is what recovers the exact pairing, not just whether
the brackets are balanced.

## Why the tape (memory) is backed by a plain Python list that
grows only when the pointer first moves right of the end, rather
than a fixed-size preallocated array

Brainfuck's own definition calls for memory that is effectively
unbounded in at least one direction, and no fixed size is safe to
preallocate without either wasting memory for small programs or
failing outright for large ones. Growing the list lazily, exactly
when the pointer first reaches an index it doesn't cover yet, gives
every program as much tape as it actually uses without requiring
the interpreter to guess a size in advance.
"""

from __future__ import annotations

__all__ = ["run", "BrainfuckError"]


class BrainfuckError(Exception):
    """Raised for a malformed Brainfuck program (unbalanced brackets)."""


def _match_brackets(source):
    matches = {}
    stack = []
    for i, char in enumerate(source):
        if char == "[":
            stack.append(i)
        elif char == "]":
            if not stack:
                raise BrainfuckError(f"unmatched ']' at position {i}")
            open_index = stack.pop()
            matches[open_index] = i
            matches[i] = open_index
    if stack:
        raise BrainfuckError(f"unmatched '[' at position {stack[0]}")
    return matches


def run(source, input_bytes=b"", cell_size=256):
    """Executes a Brainfuck program. `input_bytes` supplies the
    bytes consumed by `,`, in order; `cell_size` is the modulus
    cell values wrap around at (256 for standard 8-bit cells).
    Returns the bytes produced by every `.` command."""
    matches = _match_brackets(source)

    tape = [0]
    pointer = 0
    pc = 0
    input_index = 0
    output = bytearray()

    while pc < len(source):
        char = source[pc]

        if char == ">":
            pointer += 1
            while pointer >= len(tape):
                tape.append(0)
        elif char == "<":
            if pointer == 0:
                raise BrainfuckError("pointer moved left of tape start")
            pointer -= 1
        elif char == "+":
            tape[pointer] = (tape[pointer] + 1) % cell_size
        elif char == "-":
            tape[pointer] = (tape[pointer] - 1) % cell_size
        elif char == ".":
            output.append(tape[pointer])
        elif char == ",":
            if input_index < len(input_bytes):
                tape[pointer] = input_bytes[input_index]
                input_index += 1
            else:
                tape[pointer] = 0
        elif char == "[":
            if tape[pointer] == 0:
                pc = matches[pc]
        elif char == "]":
            if tape[pointer] != 0:
                pc = matches[pc]

        pc += 1

    return bytes(output)
