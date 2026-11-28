def validate(instance, schema: dict) -> list[str]:
    """Validate instance against a small JSON-Schema subset; return error messages sorted.

    Paths: the root is "$", an object property is "<path>.<name>", an array item is "<path>[<i>]".
    Keywords (unknown keywords are ignored):
    - type: one of "object", "array", "string", "integer", "number", "boolean", "null".
      "integer" means int, "number" means int or float; bool is never integer/number.
      Mismatch -> "<path>: expected <type>", and no other keyword is checked at that path.
    - enum: list of allowed values -> "<path>: must be one of <repr(list)>"
    - minimum / maximum (numbers only) -> "<path>: must be >= <min>" / "<path>: must be <= <max>"
    - minLength / maxLength (strings only) -> "<path>: length must be >= <n>" / "<path>: length must be <= <n>"
    - required (objects only): "<path>: missing required property '<name>'"
    - properties (objects only): validate each present property with its subschema.
    - additionalProperties: false (objects only) -> "<path>: unexpected property '<name>'" for
      every key not listed in properties.
    - items (arrays only): validate every element with this subschema.
    Keywords that don't apply to the instance's actual type are ignored (e.g. minimum on a string).
    """
    raise NotImplementedError
