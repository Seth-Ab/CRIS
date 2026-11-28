import pytest
from booking import Calendar, Conflict


def test_book_and_list():
    c = Calendar()
    b = c.book(60, 120, "b")
    a = c.book(0, 30, "a")
    assert (a, b) == (2, 1)
    assert c.bookings() == [(2, 0, 30, "a"), (1, 60, 120, "b")]


def test_conflicts_and_touching():
    c = Calendar()
    c.book(10, 20, "x")
    c.book(0, 10, "touch-left")
    c.book(20, 30, "touch-right")
    for s, e in ((15, 25), (5, 15), (12, 18), (0, 40), (19, 21)):
        with pytest.raises(Conflict) as err:
            c.book(s, e, "bad")
    assert isinstance(err.value.existing, int)
    with pytest.raises(Conflict) as err:
        c.book(12, 18, "inside")
    assert err.value.existing == 1
    for s, e in ((5, 5), (10, 2)):
        with pytest.raises(ValueError):
            c.book(s, e, "bad")
    assert len(c.bookings()) == 3


def test_cancel_and_ids_not_reused():
    c = Calendar()
    i = c.book(0, 10, "a")
    c.cancel(i)
    assert c.bookings() == []
    assert c.book(0, 10, "again") == 2
    with pytest.raises(KeyError):
        c.cancel(i)


def test_free_slots():
    c = Calendar()
    c.book(540, 600, "standup")       # 9:00-10:00
    c.book(630, 660, "1:1")           # 10:30-11:00
    c.book(1000, 1300, "late")        # sticks out of the window
    c.book(400, 500, "early")         # before the window, partially
    assert c.free_slots(480, 1020) == [(500, 540), (600, 630), (660, 1000)]
    assert c.free_slots(480, 1020, min_len=35) == [(500, 540), (660, 1000)]
    assert c.free_slots(0, 100) == [(0, 100)]
    assert c.free_slots(540, 600) == []
