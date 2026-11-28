class TaskQueue:
    """Priority queue of hashable tasks; a LOWER priority number is served first.

    - push(task, priority): add a task, or if it is already queued, change its priority; a
      re-pushed task counts as newly inserted for tie-breaking.
    - pop() -> task with the lowest priority number; ties are served first-in-first-out.
      Empty queue -> KeyError.
    - peek() -> same task pop() would return, without removing it (KeyError if empty).
    - remove(task): KeyError if not queued.
    - len(q), `task in q`.
    - Every operation must be O(log n) amortized; 20,000 pushes followed by 20,000 pops must take
      well under a second.
    """
