def match(pattern: str, path: str) -> bool:
    """Match a whole '/'-separated path against a glob pattern.

    - "*" matches any run of characters except "/"; "?" matches one character except "/".
    - "[abc]", "[a-z]", "[!abc]" match one character from / not from the set; never "/".
      A "[" with no closing "]" is a literal "[".
    - "**" forming a whole path segment matches across directories:
        "a/**/b" matches a/b, a/x/b, a/x/y/b (zero or more segments);
        "**/x" matches x and d/e/x (zero or more);
        a trailing "a/**" matches everything below a (one or more segments), but not "a" itself.
      Anywhere else "**" behaves like "*".
    - A backslash makes the next character literal. Every other character matches itself.
    """
    raise NotImplementedError
