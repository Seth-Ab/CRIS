def _is(t, x):
    if t == "object":
        return isinstance(x, dict)
    if t == "array":
        return isinstance(x, list)
    if t == "string":
        return isinstance(x, str)
    if t == "boolean":
        return isinstance(x, bool)
    if t == "null":
        return x is None
    if isinstance(x, bool):
        return False
    if t == "integer":
        return isinstance(x, int)
    if t == "number":
        return isinstance(x, (int, float))
    return False


def _walk(x, s, path, errs):
    if "type" in s and not _is(s["type"], x):
        errs.append(f"{path}: expected {s['type']}")
        return
    if "enum" in s and x not in s["enum"]:
        errs.append(f"{path}: must be one of {s['enum']!r}")
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        if "minimum" in s and x < s["minimum"]:
            errs.append(f"{path}: must be >= {s['minimum']}")
        if "maximum" in s and x > s["maximum"]:
            errs.append(f"{path}: must be <= {s['maximum']}")
    if isinstance(x, str):
        if "minLength" in s and len(x) < s["minLength"]:
            errs.append(f"{path}: length must be >= {s['minLength']}")
        if "maxLength" in s and len(x) > s["maxLength"]:
            errs.append(f"{path}: length must be <= {s['maxLength']}")
    if isinstance(x, dict):
        props = s.get("properties", {})
        for name in s.get("required", []):
            if name not in x:
                errs.append(f"{path}: missing required property '{name}'")
        for k, v in x.items():
            if k in props:
                _walk(v, props[k], f"{path}.{k}", errs)
            elif s.get("additionalProperties") is False:
                errs.append(f"{path}: unexpected property '{k}'")
    if isinstance(x, list) and "items" in s:
        for i, v in enumerate(x):
            _walk(v, s["items"], f"{path}[{i}]", errs)


def validate(instance, schema):
    errs = []
    _walk(instance, schema, "$", errs)
    return sorted(errs)
