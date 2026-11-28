import copy
import re


class PointerError(Exception):
    pass


def parse(pointer):
    if pointer == "":
        return []
    if not pointer.startswith("/"):
        raise PointerError(pointer)
    toks = pointer[1:].split("/")
    for t in toks:
        if re.search(r"~(?![01])", t):
            raise PointerError(pointer)
    return [t.replace("~1", "/").replace("~0", "~") for t in toks]


def _index(lst, tok):
    if not re.fullmatch(r"0|[1-9][0-9]*", tok):
        raise PointerError(tok)
    i = int(tok)
    if i >= len(lst):
        raise PointerError(tok)
    return i


def _step(node, tok):
    if isinstance(node, dict):
        if tok not in node:
            raise PointerError(tok)
        return node[tok]
    if isinstance(node, list):
        return node[_index(node, tok)]
    raise PointerError(tok)


def get(doc, pointer):
    node = doc
    for tok in parse(pointer):
        node = _step(node, tok)
    return node


def set_(doc, pointer, value):
    toks = parse(pointer)
    if not toks:
        return value
    new = copy.deepcopy(doc)
    parent = new
    for tok in toks[:-1]:
        parent = _step(parent, tok)
    last = toks[-1]
    if isinstance(parent, dict):
        parent[last] = value
    elif isinstance(parent, list):
        if last == "-":
            parent.append(value)
        else:
            parent[_index(parent, last)] = value
    else:
        raise PointerError(last)
    return new
