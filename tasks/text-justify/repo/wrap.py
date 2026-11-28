def justify(text: str, width: int) -> list[str]:
    """Full-justify the words of text (split on any whitespace) into lines of exactly `width` chars.

    - Greedy: put as many words on a line as fit when separated by single spaces.
    - Spread the extra spaces between the words as evenly as possible; when they don't divide
      evenly, the leftmost gaps get one more.
    - A line with a single word is left-justified and padded with trailing spaces.
    - The last line is left-justified (single spaces) and padded with trailing spaces.
    - A word longer than width raises ValueError; width < 1 raises ValueError.
    - Empty or all-whitespace text returns [].
    """
    raise NotImplementedError
