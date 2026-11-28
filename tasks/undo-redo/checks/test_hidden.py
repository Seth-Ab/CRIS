import pytest
from editor import Buffer


def type_(b, pos, s):
    for i, ch in enumerate(s):
        b.insert(pos + i, ch)


def test_typing_is_one_step():
    b = Buffer()
    type_(b, 0, "hello")
    assert b.text == "hello"
    assert b.undo() is True and b.text == ""
    assert b.undo() is False
    assert b.redo() is True and b.text == "hello"
    assert b.redo() is False


def test_non_adjacent_and_multichar_are_separate():
    b = Buffer("abc")
    b.insert(0, "x")
    b.insert(4, "y")
    b.insert(5, "zz")
    b.insert(7, "q")
    assert b.text == "xabcyzzq"
    b.undo(); assert b.text == "xabcyzz"
    b.undo(); assert b.text == "xabcy"
    b.undo(); assert b.text == "xabc"
    b.undo(); assert b.text == "abc"


def test_delete_undo_redo():
    b = Buffer("hello world")
    b.delete(5, 6)
    assert b.text == "hello"
    b.undo()
    assert b.text == "hello world"
    b.redo()
    assert b.text == "hello"


def test_new_edit_clears_redo():
    b = Buffer("ab")
    b.insert(2, "c")
    b.undo()
    b.insert(0, "z")
    assert b.redo() is False and b.text == "zab"


def test_no_grouping_across_undo_redo():
    b = Buffer()
    type_(b, 0, "ab")
    b.undo()
    b.redo()
    b.insert(2, "c")
    b.undo()
    assert b.text == "ab"
    b.delete(0, 1)
    b.insert(1, "x")
    b.insert(2, "y")
    b.undo()
    assert b.text == "b"


def test_bounds_and_noops():
    b = Buffer("abc")
    for args in ((-1, "x"), (4, "x")):
        with pytest.raises(IndexError):
            b.insert(*args)
    for args in ((2, 2), (-1, 1), (0, -1)):
        with pytest.raises(IndexError):
            b.delete(*args)
    b.insert(1, "")
    b.delete(1, 0)
    assert b.undo() is False and b.text == "abc"
