import pytest
from wrap import justify


def test_classic():
    assert justify("This is an example of text justification.", 16) == [
        "This    is    an", "example  of text", "justification.  "]


def test_last_line_and_single_word():
    assert justify("What must be acknowledgment shall be", 16) == [
        "What   must   be", "acknowledgment  ", "shall be        "]


def test_uneven_gaps_go_left():
    assert justify("a b c d", 6) == ["a  b c", "d     "]
    assert justify("aa b c d e", 9) == ["aa  b c d", "e        "]


def test_whitespace_and_edges():
    assert justify("  one\ttwo\nthree  ", 9) == ["one   two", "three    "]
    assert justify("", 5) == [] and justify("   ", 5) == []
    assert justify("exact", 5) == ["exact"]
    with pytest.raises(ValueError):
        justify("toolongword", 5)
    with pytest.raises(ValueError):
        justify("a", 0)


def test_every_line_has_width():
    import random
    rng = random.Random(9)
    words = ["".join(rng.choice("abcdef") for _ in range(rng.randint(1, 8))) for _ in range(300)]
    lines = justify(" ".join(words), 20)
    assert all(len(l) == 20 for l in lines)
    assert " ".join(lines).split() == words
    for l in lines[:-1]:
        if len(l.split()) > 1:
            assert not l.endswith(" ") and not l.startswith(" ")
