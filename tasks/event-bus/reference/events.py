import itertools


class EventBus:
    def __init__(self):
        self._subs = {}
        self._ids = itertools.count(1)

    def _add(self, event, handler, priority, once):
        t = next(self._ids)
        self._subs[t] = (event, priority, handler, once)
        return t

    def on(self, event, handler, priority=0):
        return self._add(event, handler, priority, False)

    def once(self, event, handler, priority=0):
        return self._add(event, handler, priority, True)

    def off(self, token):
        return self._subs.pop(token, None) is not None

    def _ordered(self, event):
        return sorted((t for t, s in self._subs.items() if s[0] == event), key=lambda t: (-self._subs[t][1], t))

    def emit(self, event, *args):
        if event == "*":
            raise ValueError("cannot emit '*'")
        plan = [(t, False) for t in self._ordered(event)] + [(t, True) for t in self._ordered("*")]
        called, errors = 0, []
        for t, wild in plan:
            sub = self._subs.get(t)
            if sub is None:
                continue
            if sub[3]:
                del self._subs[t]
            called += 1
            try:
                sub[2](*((event,) + args if wild else args))
            except Exception as e:
                errors.append(e)
        if errors:
            raise ExceptionGroup("handler errors", errors)
        return called
