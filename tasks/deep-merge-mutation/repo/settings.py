DEFAULTS = {"db": {"host": "localhost", "port": 5432, "opts": {"ssl": False}}, "tags": ["base"]}


def deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge override into base. Nested dicts merge; any other value (including lists)
    from override replaces the one in base."""
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            base[k] = deep_merge(base[k], v)
        else:
            base[k] = v
    return base


def load(user: dict) -> dict:
    return deep_merge(DEFAULTS, user)
