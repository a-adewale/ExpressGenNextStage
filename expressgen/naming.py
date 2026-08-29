import re
IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

def require_identifier(value: str, context: str) -> str:
    if not isinstance(value, str) or not IDENT_RE.match(value):
        raise ValueError(f"{context} must be a valid identifier")
    return value

def lower_first(name: str) -> str:
    return name[:1].lower() + name[1:]

def pluralize(name: str) -> str:
    lower = lower_first(name)
    if lower.endswith("y") and len(lower) > 1 and lower[-2] not in "aeiou":
        return lower[:-1] + "ies"
    if lower.endswith(("s","x","z","ch","sh")):
        return lower + "es"
    return lower + "s"
