"""Client filter parsing.

IMPORTANT NEXT-STAGE GAP:
This module only validates client filter syntax. It does not know about ownership
policies and generated GET routes currently pass the result directly to Prisma.
The next implementation must compose, never merge-overwrite, policy filters.
"""
from dataclasses import dataclass
from typing import Any
from .errors import SchemaError

OPS={"eq","ne","lt","lte","gt","gte","in"}

@dataclass(frozen=True)
class FilterTerm:
    field: str
    op: str
    value: Any


def parse_filter_query(query: dict[str, Any], allowed_fields: set[str]) -> list[FilterTerm]:
    terms=[]
    for key,value in query.items():
        if not key.startswith('filter['): continue
        if not key.endswith(']'): raise SchemaError(f'malformed filter key {key}')
        body=key[7:-1]
        if ':' in body: field,op=body.split(':',1)
        else: field,op=body,'eq'
        if field not in allowed_fields: raise SchemaError(f'filter field {field} not allowed')
        if op not in OPS: raise SchemaError(f'filter operator {op} not allowed')
        terms.append(FilterTerm(field,op,value))
    return terms


def compile_prisma_where(terms: list[FilterTerm]) -> dict[str, Any]:
    mapping={"eq":"equals","ne":"not","lt":"lt","lte":"lte","gt":"gt","gte":"gte","in":"in"}
    where={}
    for t in terms:
        value=t.value
        if t.op=='in' and isinstance(value,str): value=[x for x in value.split(',') if x!='']
        where[t.field] = value if t.op=='eq' else {mapping[t.op]:value}
    return where
