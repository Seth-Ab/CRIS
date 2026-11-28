class EventBus:
    """In-process publish/subscribe.

    - on(event, handler, priority=0) -> int token; once(event, handler, priority=0) -> int token.
      Tokens are unique and never reused.
    - off(token) -> bool: unsubscribe; True if something was removed.
    - emit(event, *args) -> int: call handlers and return how many were called.
      Order: handlers for `event` by priority (higher first), ties in subscription order; then
      wildcard handlers subscribed to "*" in the same order, called as handler(event, *args).
      Emitting "*" itself raises ValueError.
    - A once-handler is unsubscribed just BEFORE it is called, so it runs at most once even if it
      emits the same event again from inside itself.
    - The handler list is fixed when emit starts: handlers subscribed during an emit are not called
      by that emit, but a handler that is unsubscribed during an emit (before its turn) is skipped.
    - If handlers raise Exception subclasses, the remaining handlers still run; afterwards emit raises
      ExceptionGroup("handler errors", [the exceptions in call order]) instead of returning.
    """
