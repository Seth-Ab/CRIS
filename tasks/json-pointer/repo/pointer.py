class PointerError(Exception):
    pass


def parse(pointer: str) -> list[str]:
    """Split a JSON Pointer into reference tokens.

    "" -> []. Otherwise it must start with "/". In each token "~1" means "/" and "~0" means "~"
    (decode ~1 before ~0, so "~01" -> "~1"). A "~" not followed by 0 or 1, or a missing leading
    "/", raises PointerError.
    """
    raise NotImplementedError


def get(doc, pointer: str):
    """Resolve pointer against doc (nested dicts/lists).

    For a list, the token must be a non-negative base-10 integer without leading zeros ("0" ok,
    "01" not) and in range; "-" is not valid here. A missing key, an invalid index, or indexing
    into anything that is not a dict or list raises PointerError. "" returns doc itself.
    """
    raise NotImplementedError


def set_(doc, pointer: str, value):
    """Return a NEW document with the value at pointer set; doc itself is never modified
    (nested containers are copied as needed so the result shares no mutable state with doc).

    "" returns value. For a dict parent: add or replace the key. For a list parent: an in-range
    index replaces that element; "-" appends. The parent must already exist; anything else
    raises PointerError.
    """
    raise NotImplementedError
