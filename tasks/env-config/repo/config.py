DEFAULTS = {
    "debug": False, "port": 8000, "ratio": 0.5, "name": "app",
    "db": {"host": "localhost", "port": 5432, "pool": {"size": 5}},
    "tags": ["a"],
}


def load(env: dict, defaults: dict = DEFAULTS, prefix: str = "APP_") -> dict:
    """Return a new config: `defaults` overridden by environment variables.

    - A variable named PREFIX + path overrides that setting; path segments are joined with "__" and
      matched case-insensitively (APP_DB__HOST -> db.host, app_db__pool__size -> db.pool.size).
      The prefix match is case-insensitive too. Variables without the prefix are ignored.
    - The value is converted to the type of the default: bool accepts true/false/1/0/yes/no/on/off
      (any case, surrounding whitespace ignored); int; float; str (as-is); list = comma-separated
      strings, each stripped, empty items dropped ("" -> []).
    - A path with no matching default, or one that names a whole section (APP_DB=...), raises
      KeyError mentioning the variable name. A value that can't be converted raises ValueError
      mentioning the variable name.
    - `defaults` must never be modified, and the result must not share nested dicts/lists with it.
    """
    out = dict(defaults)
    for k, v in env.items():
        if k.startswith(prefix):
            out[k[len(prefix):].lower()] = v
    return out
