class ParseError(ValueError):
    def __init__(self, lineno: int, msg: str):
        super().__init__(f"line {lineno}: {msg}")
        self.lineno = lineno


def parse(text: str) -> dict[str, dict[str, str]]:
    """Parse INI text into {section: {key: value}}.

    - `[name]` starts a section (name stripped, case-sensitive). Repeating a section continues it.
      A header line missing its closing "]" is an error.
    - `key = value` or `key: value`; whichever of "=" / ":" comes first splits the line. Keys are
      stripped and lowercased, values stripped. An empty key is an error, and so is any other
      non-blank, non-comment line without "=" or ":".
    - Lines whose first non-space character is ";" or "#" are comments; blank lines are ignored.
      There are no inline comments.
    - A line that starts with whitespace (and is not blank or a comment) continues the previous
      value: the value becomes value + "\n" + stripped line. A continuation with no previous key in
      the current section is an error.
    - Keys before any section header belong to "DEFAULT". Every section's dict also contains the
      DEFAULT keys it doesn't override. "DEFAULT" appears in the result only if it has keys.
    - The same key twice in one section: the last one wins.
    - Interpolation (applied to every value in the result): "%(name)s" is replaced by the fully
      interpolated value of key `name` as seen from the section being built (its own keys, then
      DEFAULT); "%%" is a literal "%". Any other "%" is an error, as is a reference to a missing key
      or nesting deeper than 10 levels (e.g. a cycle).
    - Every error raises ParseError with the 1-based line number of the offending line (for
      interpolation errors: the line where the value containing the bad reference was defined).
    """
    raise NotImplementedError
