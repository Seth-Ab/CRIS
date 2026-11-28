def slugify(text: str, max_length: int | None = None) -> str:
    """Turn text into a URL slug.

    - Lowercase. Accented Latin letters are folded to ASCII ("Crème Brûlée" -> "creme-brulee");
      any other non-ASCII character is dropped.
    - Every run of characters that are not [a-z0-9] becomes a single "-". No leading/trailing "-".
    - If max_length is given and the slug is longer, cut it to at most max_length characters at a
      "-" boundary (never mid-word) and strip a trailing "-". If the first word alone is longer than
      max_length, hard-cut that word to max_length.
    """
    raise NotImplementedError
