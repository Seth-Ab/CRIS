import functools
import re

_ID = r"[0-9A-Za-z-]+"
_NUM = r"0|[1-9]\d*"
_RE = re.compile(rf"^({_NUM})\.({_NUM})\.({_NUM})(?:-({_ID}(?:\.{_ID})*))?(?:\+({_ID}(?:\.{_ID})*))?$")


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, prerelease=(), build=()):
        self.major, self.minor, self.patch = major, minor, patch
        self.prerelease, self.build = tuple(prerelease), tuple(build)

    @classmethod
    def parse(cls, s):
        m = _RE.match(s) if isinstance(s, str) else None
        if not m:
            raise ValueError(f"invalid version: {s!r}")
        pre = []
        if m.group(4):
            for p in m.group(4).split("."):
                if p.isdigit():
                    if len(p) > 1 and p[0] == "0":
                        raise ValueError(f"leading zero in {s!r}")
                    pre.append(int(p))
                else:
                    pre.append(p)
        build = m.group(5).split(".") if m.group(5) else []
        return cls(int(m.group(1)), int(m.group(2)), int(m.group(3)), pre, build)

    def _key(self):
        pre = tuple((0, p, "") if isinstance(p, int) else (1, 0, p) for p in self.prerelease)
        return (self.major, self.minor, self.patch, 0 if self.prerelease else 1, pre)

    def __eq__(self, o):
        return isinstance(o, Version) and self._key() == o._key()

    def __lt__(self, o):
        return self._key() < o._key()

    def __hash__(self):
        return hash(self._key())

    def __str__(self):
        s = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            s += "-" + ".".join(map(str, self.prerelease))
        if self.build:
            s += "+" + ".".join(self.build)
        return s


def _comparators(spec):
    out = []
    for tok in spec.split():
        m = re.fullmatch(r"(\^|~|>=|<=|>|<|=)?(.+)", tok)
        op, v = m.group(1) or "=", Version.parse(m.group(2))
        if op == "^":
            if v.major > 0:
                hi = Version(v.major + 1, 0, 0)
            elif v.minor > 0:
                hi = Version(0, v.minor + 1, 0)
            else:
                hi = Version(0, 0, v.patch + 1)
            out += [(">=", v), ("<", hi)]
        elif op == "~":
            out += [(">=", v), ("<", Version(v.major, v.minor + 1, 0))]
        else:
            out.append((op, v))
    if not out:
        raise ValueError("empty spec")
    return out


def satisfies(version, spec):
    v = Version.parse(version)
    comps = _comparators(spec)
    if v.prerelease and not any(c.prerelease and (c.major, c.minor, c.patch) == (v.major, v.minor, v.patch)
                                for _, c in comps):
        return False
    ops = {"=": lambda a, b: a == b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b,
           "<": lambda a, b: a < b, "<=": lambda a, b: a <= b}
    return all(ops[op](v, c) for op, c in comps)
