import inspect
import shlex

import pytest
import cmdline
from cmdline import split

CASES = [
    "a b  c", "  lead and trail  ", "a'b c'd", "a\"b c\"'d'", '""', "''", 'a "" b', r"a\ b",
    r"\"x\"", r'"a\"b"', r'"a\\b"', r'"a\nb"', r"'a\nb'", r"a\\b", '"$HOME"', 'x"y"z',
    "tab\there\nnewline", r'"\$"', "", "   ", "'it'\\''s'", r'"a\'b"', "a#b c", "''x", r"\'",
]


@pytest.mark.parametrize("s", CASES)
def test_matches_posix_shell(s):
    assert split(s) == shlex.split(s)


@pytest.mark.parametrize("s", ["'abc", '"abc', "abc\\", '"a\\"', "a 'b"])
def test_errors(s):
    with pytest.raises(ValueError):
        split(s)


def test_no_shlex():
    assert "shlex" not in inspect.getsource(cmdline)
