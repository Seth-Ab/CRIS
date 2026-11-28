import pytest
from events import EventBus


def test_priority_and_order():
    bus, calls = EventBus(), []
    bus.on("e", lambda: calls.append("low"), priority=-1)
    bus.on("e", lambda: calls.append("a"))
    bus.on("e", lambda: calls.append("high"), priority=5)
    bus.on("e", lambda: calls.append("b"))
    assert bus.emit("e") == 4
    assert calls == ["high", "a", "b", "low"]


def test_wildcard_after_specific_with_event_name():
    bus, calls = EventBus(), []
    bus.on("*", lambda ev, x: calls.append(("star", ev, x)), priority=100)
    bus.on("e", lambda x: calls.append(("e", x)))
    assert bus.emit("e", 1) == 2
    assert calls == [("e", 1), ("star", "e", 1)]
    assert bus.emit("other", 2) == 1
    with pytest.raises(ValueError):
        bus.emit("*")


def test_once_and_reentrancy():
    bus, calls = EventBus(), []

    def h():
        calls.append("once")
        bus.emit("e")

    bus.once("e", h)
    bus.on("e", lambda: calls.append("on"))
    bus.emit("e")
    assert calls.count("once") == 1
    bus.emit("e")
    assert calls.count("once") == 1


def test_off():
    bus, calls = EventBus(), []
    t = bus.on("e", lambda: calls.append(1))
    assert bus.off(t) is True and bus.off(t) is False and bus.off(12345) is False
    assert bus.emit("e") == 0 and calls == []
    t1, t2 = bus.on("e", lambda: None), bus.on("e", lambda: None)
    assert t1 != t2


def test_mutation_during_emit():
    bus, calls = EventBus(), []
    tokens = {}
    bus.on("e", lambda: (calls.append("first"), bus.off(tokens["second"]), bus.on("e", lambda: calls.append("new"))))
    tokens["second"] = bus.on("e", lambda: calls.append("second"))
    assert bus.emit("e") == 1
    assert calls == ["first"]
    calls.clear()
    bus.emit("e")
    assert "new" in calls


def test_errors_collected():
    bus, calls = EventBus(), []

    def bad(msg):
        def f():
            calls.append(msg)
            raise RuntimeError(msg)
        return f

    bus.on("e", bad("one"))
    bus.on("e", lambda: calls.append("ok"))
    bus.on("e", bad("two"))
    with pytest.raises(ExceptionGroup) as e:
        bus.emit("e")
    assert [str(x) for x in e.value.exceptions] == ["one", "two"]
    assert calls == ["one", "ok", "two"]
