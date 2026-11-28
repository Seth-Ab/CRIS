class Buffer:
    """A text buffer with undo/redo.

    - Buffer(text=""); .text is the current text.
    - insert(pos, s): requires 0 <= pos <= len(text) (IndexError otherwise). Inserting "" does
      nothing and is not recorded.
    - delete(pos, n): remove n characters starting at pos; requires n >= 0, pos >= 0 and
      pos + n <= len(text) (IndexError otherwise). n == 0 does nothing and is not recorded.
    - undo() -> bool: revert the most recent undo step; False if there is nothing to undo.
    - redo() -> bool: re-apply the most recently undone step; False if there is nothing to redo.
    - Any new edit (insert/delete) clears the redo history.
    - Typing is grouped: a single-character insert at exactly the position right after the previous
      single-character insert joins that insert's undo step, as long as no other operation
      (another edit, undo or redo) happened in between.
    """
