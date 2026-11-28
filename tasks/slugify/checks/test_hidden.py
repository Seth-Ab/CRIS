import pytest
from text import slugify


@pytest.mark.parametrize("src,exp", [
    ("Hello, World!", "hello-world"),
    ("  --Already--slugged--  ", "already-slugged"),
    ("Crème Brûlée", "creme-brulee"),
    ("C++ & Python 3.12", "c-python-3-12"),
    ("日本 tokyo", "tokyo"),
    ("", ""),
])
def test_basic(src, exp):
    assert slugify(src) == exp


def test_max_length_word_boundary():
    assert slugify("the quick brown fox", max_length=12) == "the-quick"
    assert slugify("the quick brown fox", max_length=9) == "the-quick"
    assert slugify("the quick", max_length=50) == "the-quick"


def test_max_length_long_first_word():
    assert slugify("supercalifragilistic word", max_length=5) == "super"
