# brainfuck-interpreter

A Brainfuck interpreter - built entirely from scratch - executes
programs in the esoteric language whose entire instruction set is
eight single-character commands operating on an infinite tape of
memory cells and a single data pointer.

## Decisions worth knowing

- **Every matching `[`/`]` pair is located once, before execution
  starts**: a loop can run many times, and scanning for its
  matching bracket from scratch on every entry/exit would make
  total work scale with iterations as well as brackets - a single
  pass that builds a bracket-to-bracket map turns every jump into
  an O(1) lookup however many times the loop runs.
- **Bracket matching uses an explicit stack, not a running depth
  counter**: a counter can only confirm brackets balance overall,
  not answer "which `[` does this `]` close" - only a stack
  naturally tracks which open bracket is the most recent one still
  waiting for its close.
- **The tape is a plain list that grows lazily when the pointer
  first moves past its end**, rather than a fixed preallocated
  array: Brainfuck's memory is effectively unbounded, and no fixed
  size is safe to guess for every program in advance.

## Usage

```python
from brainfuck_interpreter import run

run("++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>---.+++++++..+++.>>.<-.<.+++.------.--------.>>+.>++.")
# b"Hello World!\n"

run(",[.,]", input_bytes=b"abc\x00")  # echoes input: b"abc"
```

## Tests

`pytest` (8 tests) plus an end-to-end demo: the classic Hello
World program, an interactive-style echo program, and a
loop-based multiplication program computing 6 x 7.

- `test_the_canonical_hello_world_program_produces_the_known_output`
  is the strongest available correctness check - this exact program
  is a widely published Brainfuck classic whose output is
  unambiguously documented, a direct, independent ground truth
  rather than a self-referential check.

## Known limitations

- Cell values wrap at a fixed `cell_size` (256 by default, standard
  8-bit cells); some Brainfuck variants use different cell widths,
  which this implementation supports only via the `cell_size`
  argument, not auto-detection.
- Moving the pointer left of the tape's start raises an error
  rather than silently extending the tape leftward, matching the
  common convention that the tape starts at a fixed left boundary.
