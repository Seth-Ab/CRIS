import pytest
from iniparse import ParseError, parse

TEXT = """
; leading comment
top = 1
root = /r
home = %(root)s/home

[server]
Host = example.com
port: 8080
url = http://%(host)s:%(port)s/
desc = line one
  line two
    line three
eq = a=b
colon: x = y
pct = 50%%
# trailing comment

[a]
root = /a
logs = %(root)s/logs
[a]
logs = %(home)s/logs2
"""


def test_full():
    r = parse(TEXT)
    assert r["DEFAULT"] == {"top": "1", "root": "/r", "home": "/r/home"}
    assert r["server"] == {"top": "1", "root": "/r", "home": "/r/home", "host": "example.com",
                           "port": "8080", "url": "http://example.com:8080/",
                           "desc": "line one\nline two\nline three", "eq": "a=b", "colon": "x = y", "pct": "50%"}
    assert r["a"] == {"top": "1", "root": "/a", "home": "/a/home", "logs": "/a/home/logs2"}
    assert list(r) == ["DEFAULT", "server", "a"]


def test_no_default_section_when_empty():
    assert parse("[s]\nk = v\n") == {"s": {"k": "v"}}
    assert parse("") == {}


def test_case():
    r = parse("[Sec]\nKEY = Value\n")
    assert r == {"Sec": {"key": "Value"}}


@pytest.mark.parametrize("text,line", [
    ("[s]\n[bad\n", 2),
    ("  orphan\n", 1),
    ("[s]\n  orphan\n", 2),
    ("[s]\nnovalue\n", 2),
    ("[s]\n= x\n", 2),
    ("[s]\na = 1\nb = %(nope)s\n", 3),
    ("[s]\n\na = 100%\n", 3),
    ("[s]\na = %(b)s\nb = %(a)s\n", None),
])
def test_errors(text, line):
    with pytest.raises(ParseError) as e:
        parse(text)
    if line is not None:
        assert e.value.lineno == line
