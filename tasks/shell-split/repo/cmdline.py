def split(s: str) -> list[str]:
    """Split a command line into words the way a POSIX shell does (no variable expansion).

    - Words are separated by runs of unquoted whitespace (space, tab, newline, carriage return).
    - Single quotes: everything up to the next single quote is literal.
    - Double quotes: literal, except that a backslash followed by " or \\ yields that character;
      a backslash before anything else stays as a backslash (so "a\\nb" stays a\\nb).
    - Outside quotes, a backslash makes the next character literal and is removed; a backslash at
      the very end of the input raises ValueError.
    - Quoted and unquoted parts that touch form one word: a"b c"'d' -> ab cd.
    - An empty quoted string standing alone is an empty word: '' -> [""].
    - An unterminated quote raises ValueError.
    """
    raise NotImplementedError
