import inspect
import re

import pytest
import globber
from globber import match


@pytest.mark.parametrize("pat,path,ok", [
    ("*.py", "a.py", True), ("*.py", "d/a.py", False), ("?.py", "ab.py", False), ("?.py", "a.py", True),
    ("a/*/c", "a/b/c", True), ("a/*/c", "a/b/x/c", False), ("*", "a/b", False),
    ("a/**/b", "a/b", True), ("a/**/b", "a/x/b", True), ("a/**/b", "a/x/y/b", True), ("a/**/b", "a/x/y/c", False),
    ("**/x", "x", True), ("**/x", "d/e/x", True), ("**/x", "d/e/y", False),
    ("a/**", "a/b", True), ("a/**", "a/b/c", True), ("a/**", "a", False), ("a/**", "b/c", False),
    ("[abc].txt", "b.txt", True), ("[!abc].txt", "b.txt", False), ("[!abc].txt", "d.txt", True),
    ("[a-c]x", "bx", True), ("[a-c]x", "dx", False), ("a[/]b", "a/b", False),
    ("[abc", "[abc", True), ("x[ab", "xa", False), (r"\*", "*", True), (r"\*", "a", False), (r"\?", "?", True),
    ("a**b", "axxb", True), ("a**b", "ax/xb", False), ("a.b", "axb", False), ("(x)+", "(x)+", True),
    ("src/**/test_*.py", "src/pkg/sub/test_a.py", True), ("src/**/test_*.py", "src/test_a.py", True),
    ("src/**/test_*.py", "src/pkg/a_test.py", False), ("**/*.md", "README.md", True), ("**/*.md", "docs/x/y.md", True),
    ("a/**/b/**/c", "a/b/c", True), ("a/**/b/**/c", "a/x/b/y/z/c", True), ("a/**/b/**/c", "a/x/c", False),
])
def test_match(pat, path, ok):
    assert match(pat, path) is ok


def test_no_stdlib_glob():
    src = inspect.getsource(globber)
    assert not re.search(r"^\s*(import|from)\s+(fnmatch|glob)\b", src, re.M)
