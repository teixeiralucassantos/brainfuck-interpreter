import pytest

from brainfuck_interpreter import BrainfuckError, run


class TestBrainfuckInterpreter:
    def test_the_canonical_hello_world_program_produces_the_known_output(self):
        """The strongest available correctness check: this exact
        program is a widely published Brainfuck classic whose
        output is unambiguously documented, giving a direct,
        independent ground truth rather than a self-referential
        check."""
        hello_world_bf = """
        ++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>---.+++++++..+++.>>.
        <-.<.+++.------.--------.>>+.>++.
        """
        assert run(hello_world_bf) == b"Hello World!\n"

    def test_echo_program_reads_input_until_a_null_byte(self):
        assert run(",[.,]", input_bytes=b"abc\x00") == b"abc"

    def test_incrementing_a_cell_65_times_then_printing_outputs_capital_a(self):
        assert run("+" * 65 + ".") == b"A"

    def test_a_cell_wraps_around_at_256(self):
        assert run("+" * 256 + ".") == b"\x00"

    def test_a_loop_multiplying_two_values_computes_the_correct_product(self):
        # cell0 = 5; loop 5 times: move to cell1, add 3, move back, decrement cell0
        assert run("+++++[>+++<-]>.") == bytes([15])

    def test_an_unmatched_opening_bracket_raises(self):
        with pytest.raises(BrainfuckError):
            run("[++")

    def test_an_unmatched_closing_bracket_raises(self):
        with pytest.raises(BrainfuckError):
            run("++]")

    def test_moving_the_pointer_left_of_the_tape_start_raises(self):
        with pytest.raises(BrainfuckError):
            run("<")
