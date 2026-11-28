class Conflict(Exception):
    """Raised by Calendar.book; `.existing` is the id of a booking it overlaps."""

    def __init__(self, existing: int):
        super().__init__(f"overlaps booking {existing}")
        self.existing = existing


class Calendar:
    """Bookings are half-open intervals [start, end) of integer minutes.

    - book(start, end, title) -> int id. start < end, else ValueError. Overlapping any existing
      booking raises Conflict (touching, e.g. [0,10) and [10,20), is fine). Ids start at 1,
      increase, and are never reused, even after cancel.
    - cancel(id): remove; unknown id -> KeyError.
    - bookings() -> list of (id, start, end, title) sorted by start.
    - free_slots(day_start, day_end, min_len=1) -> sorted list of (start, end) gaps inside
      [day_start, day_end) that are at least min_len long. Bookings that stick out of the window
      are clipped to it.
    """
