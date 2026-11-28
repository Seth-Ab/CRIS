from fractions import Fraction


class Matrix:
    """Immutable matrix with exact arithmetic.

    - Matrix(rows): rows is a non-empty list of equal-length, non-empty lists of int/Fraction;
      otherwise ValueError. The input lists are copied.
    - Matrix.identity(n)
    - m.shape -> (rows, cols); m.rows -> list of lists (a copy); m.T -> transpose
    - a @ b: matrix product (ValueError on incompatible shapes); a == b compares values.
    - m.det(): exact determinant (int or Fraction) of a square matrix, ValueError if not square.
    - m.inverse(): exact inverse with Fraction entries; ValueError if not square or singular.
    """
