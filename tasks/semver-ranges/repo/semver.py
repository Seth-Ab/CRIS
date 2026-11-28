class Version:
    """A Semantic Versioning 2.0.0 version.

    - Version.parse(s): "MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]" exactly per semver.org: numeric
      parts are non-negative integers without leading zeros; prerelease and build are dot-separated
      non-empty identifiers of [0-9A-Za-z-]; numeric prerelease identifiers have no leading zeros
      (build identifiers may). No "v" prefix, no surrounding whitespace. Invalid -> ValueError.
    - Attributes: major, minor, patch (ints), prerelease (tuple of str/int), build (tuple of str).
    - Comparisons (<, <=, ==, ...) follow semver precedence; build metadata is ignored, also by ==.
    - str(v) gives the canonical string, including build metadata.
    """


def satisfies(version: str, spec: str) -> bool:
    """True if version matches every space-separated comparator in spec.

    Comparators: "1.2.3" or "=1.2.3" (equal), ">", ">=", "<", "<=",
    "^X.Y.Z": >=X.Y.Z and < (X+1).0.0 if X > 0; < 0.(Y+1).0 if X == 0 and Y > 0; < 0.0.(Z+1) if X == Y == 0.
    "~X.Y.Z": >=X.Y.Z and < X.(Y+1).0.
    A version with a prerelease only satisfies the spec if at least one comparator's version has a
    prerelease with the same major.minor.patch (npm's rule); otherwise the answer is False.
    An invalid version or comparator raises ValueError.
    """
