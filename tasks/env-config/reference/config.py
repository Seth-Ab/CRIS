import copy

DEFAULTS = {
    "debug": False, "port": 8000, "ratio": 0.5, "name": "app",
    "db": {"host": "localhost", "port": 5432, "pool": {"size": 5}},
    "tags": ["a"],
}

_BOOL = {"true": True, "1": True, "yes": True, "on": True, "false": False, "0": False, "no": False, "off": False}


def _coerce(default, raw, var):
    try:
        if isinstance(default, bool):
            return _BOOL[raw.strip().lower()]
        if isinstance(default, int):
            return int(raw)
        if isinstance(default, float):
            return float(raw)
        if isinstance(default, list):
            return [p.strip() for p in raw.split(",") if p.strip()]
        return raw
    except (KeyError, ValueError):
        raise ValueError(f"{var}: cannot convert {raw!r} to {type(default).__name__}")


def load(env, defaults=DEFAULTS, prefix="APP_"):
    out = copy.deepcopy(defaults)
    for var, raw in env.items():
        if not var.lower().startswith(prefix.lower()):
            continue
        path = var[len(prefix):].lower().split("__")
        node = out
        for seg in path[:-1]:
            if not isinstance(node, dict) or not isinstance(node.get(seg), dict):
                raise KeyError(f"{var}: unknown setting")
            node = node[seg]
        last = path[-1]
        if not isinstance(node, dict) or last not in node or isinstance(node[last], dict):
            raise KeyError(f"{var}: unknown setting")
        node[last] = _coerce(node[last], raw, var)
    return out
