import pytest
from csvlite import parse_line


@pytest.mark.parametrize("line,exp", [
    ("a,b,c", ["a", "b", "c"]),
    ('"a,b",c', ["a,b", "c"]),
    ('"he said ""hi""",x', ['he said "hi"', "x"]),
    ("a,,b", ["a", "", "b"]),
    ('""', [""]),
    ("a,", ["a", ""]),
    (" a , b", [" a ", " b"]),
    ("", [""]),
])
def test_parse(line, exp):
    assert parse_line(line) == exp


def test_unterminated():
    with pytest.raises(ValueError):
        parse_line('"abc,d')
