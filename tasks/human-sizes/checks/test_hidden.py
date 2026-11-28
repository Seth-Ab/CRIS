import pytest
from sizes import format_size, parse_size


@pytest.mark.parametrize("args,out", [
    ((0,), "0 B"), ((999,), "999 B"), ((1000,), "1 kB"), ((1500,), "1.5 kB"), ((1536, True), "1.5 KiB"),
    ((1023, True), "1023 B"), ((1024, True), "1 KiB"), ((999_949,), "999.9 kB"), ((999_950,), "1 MB"),
    ((1_234_567, False, 2), "1.23 MB"), ((1_225_000, False, 2), "1.23 MB"), ((2_500, False, 0), "3 kB"),
    ((-1500,), "-1.5 kB"), ((10 ** 18,), "1000 PB"), ((1024 ** 5 * 2048, True), "2048 PiB"),
    ((1_000_000_000,), "1 GB"), ((1_048_575, True), "1 MiB"), ((1_100_000, False, 3), "1.1 MB"),
])
def test_format(args, out):
    assert format_size(*args) == out


@pytest.mark.parametrize("s,n", [
    ("1.5 KiB", 1536), ("2.5kb", 2500), ("10 B", 10), ("7", 7), ("1 MiB", 1048576), (" 3 GB ", 3_000_000_000),
    ("0.5 KB", 500), ("1.5 kib", 1536), ("2k", 2000), ("1.0005 kB", 1001), ("1 Pi", 1024 ** 5), (".5k", 500),
])
def test_parse(s, n):
    assert parse_size(s) == n


@pytest.mark.parametrize("s", ["", "abc", "-1kB", "5 XB", "1.2.3 kB", "kb", "1 k b", "1e3"])
def test_parse_errors(s):
    with pytest.raises(ValueError):
        parse_size(s)
