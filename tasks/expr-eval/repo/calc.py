def evaluate(expr: str):
    """Evaluate an arithmetic expression without eval, exec, compile or the ast module.

    - Numbers: integers and decimals (3, 2.5, 5., .5). Operators: + - * / // % **, parentheses,
      unary + and -. Whitespace is ignored.
    - Precedence, associativity and result types match Python exactly: ** binds tighter than a
      unary minus on its left (-2**2 == -4) but a unary minus on its right is allowed (2**-1 == 0.5),
      ** is right-associative (2**3**2 == 512), // and % floor like Python, integer-only
      expressions give ints except for /.
    - Division (/, //, %) by zero raises ZeroDivisionError. Any malformed input raises ValueError.
    """
    raise NotImplementedError
