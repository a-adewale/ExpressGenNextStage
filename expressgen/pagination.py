from dataclasses import dataclass
from .errors import SchemaError

@dataclass(frozen=True)
class PageSpec:
    limit: int = 50
    offset: int = 0
    cursor: str | None = None

def parse_page(query: dict[str, object], *, max_limit: int=200) -> PageSpec:
    try:
        limit=int(query.get("limit",50)); offset=int(query.get("offset",0))
    except (TypeError,ValueError) as exc:
        raise SchemaError("limit and offset must be integers") from exc
    if limit < 1 or limit > max_limit: raise SchemaError(f"limit must be 1..{max_limit}")
    if offset < 0: raise SchemaError("offset must be >= 0")
    cursor=query.get("cursor")
    if cursor is not None and not isinstance(cursor,str): raise SchemaError("cursor must be string")
    return PageSpec(limit,offset,cursor)
