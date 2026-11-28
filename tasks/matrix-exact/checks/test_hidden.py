import random
from fractions import Fraction

import pytest
from matrix import Matrix


def test_basics():
    m = Matrix([[1, 2, 3], [4, 5, 6]])
    assert m.shape == (2, 3)
    assert m.T == Matrix([[1, 4], [2, 5], [3, 6]])
    assert m @ m.T == Matrix([[14, 32], [32, 77]])
    assert Matrix.identity(2) == Matrix([[1, 0], [0, 1]])
    rows = [[1, 2]]
    m2 = Matrix(rows)
    rows[0][0] = 99
    assert m2.rows == [[1, 2]]
    r = m2.rows
    r[0][0] = 5
    assert m2.rows == [[1, 2]]


def test_validation():
    for bad in ([], [[]], [[1, 2], [3]]):
        with pytest.raises(ValueError):
            Matrix(bad)
    with pytest.raises(ValueError):
        Matrix([[1, 2]]) @ Matrix([[1, 2]])
    with pytest.raises(ValueError):
        Matrix([[1, 2]]).det()
    with pytest.raises(ValueError):
        Matrix([[1, 2], [2, 4]]).inverse()


def test_det_known():
    assert Matrix([[2, 0, 1], [1, 3, 2], [1, 1, 2]]).det() == 6
    assert Matrix([[0, 1], [1, 0]]).det() == -1
    assert Matrix([[Fraction(1, 2), 1], [1, 4]]).det() == 1
    assert Matrix([[7]]).det() == 7


def test_random_inverse_and_det_product():
    rng = random.Random(4)
    done = 0
    while done < 40:
        n = rng.randint(1, 5)
        a = Matrix([[rng.randint(-5, 5) for _ in range(n)] for _ in range(n)])
        b = Matrix([[rng.randint(-5, 5) for _ in range(n)] for _ in range(n)])
        assert (a @ b).det() == a.det() * b.det()
        if a.det() != 0:
            assert a @ a.inverse() == Matrix.identity(n)
            assert a.inverse() @ a == Matrix.identity(n)
            done += 1
