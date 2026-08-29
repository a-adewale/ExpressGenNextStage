from __future__ import annotations
from dataclasses import dataclass, field
from typing import Mapping
from .errors import PolicyParseError

@dataclass(frozen=True)
class ModelPolicy:
    name: str
    owner_relation: str | None = None
    readonly_fields: tuple[str, ...] = ()

@dataclass(frozen=True)
class SchemaPolicy:
    models: Mapping[str, ModelPolicy] = field(default_factory=dict)
    def for_model(self, name: str) -> ModelPolicy:
        return self.models.get(name) or ModelPolicy(name)


def _parse_attr(text: str) -> tuple[str, tuple[str,...]]:
    text=text.strip()
    if not text.startswith('@'):
        raise PolicyParseError(f"not a policy attribute: {text}")
    if '(' not in text:
        return text, ()
    if not text.endswith(')'):
        raise PolicyParseError(f"malformed policy attribute: {text}")
    name,args=text.split('(',1)
    inner=args[:-1].strip()
    values=tuple(x.strip() for x in inner.split(',')) if inner else ()
    return name, values


def extract_policy_from_prisma(text: str) -> SchemaPolicy:
    lines=text.splitlines(); models={}; pending=[]; current=None; readonly=[]; owner=None; depth=0
    for raw in lines:
        stripped=raw.strip()
        if stripped.startswith('///'):
            pending.append(stripped[3:].strip()); continue
        if stripped.startswith('model ') and stripped.endswith('{'):
            name=stripped.split()[1]; current=name; readonly=[]; owner=None; depth=1
            for attr in pending:
                n,args=_parse_attr(attr)
                if n == '@@owner':
                    if len(args)!=1: raise PolicyParseError('@@owner expects one relation')
                    if owner is not None: raise PolicyParseError('duplicate @@owner')
                    owner=args[0]
                elif n.startswith('@@'):
                    raise PolicyParseError(f'unknown model policy {n}')
            pending=[]; continue
        if current is not None:
            depth += raw.count('{') - raw.count('}')
            if stripped == '}' or depth<=0:
                if pending: raise PolicyParseError('dangling policy comment before model close')
                models[current]=ModelPolicy(current,owner,tuple(readonly)); current=None; pending=[]; depth=0; continue
            if stripped and not stripped.startswith('//'):
                field_name=stripped.split()[0]
                for attr in pending:
                    n,args=_parse_attr(attr)
                    if n=='@readonly':
                        if args: raise PolicyParseError('@readonly takes no arguments')
                        readonly.append(field_name)
                    elif n.startswith('@'):
                        raise PolicyParseError(f'unknown field policy {n}')
                pending=[]
        elif pending and stripped:
            pending=[]
    if current is not None: raise PolicyParseError('unclosed model block')
    return SchemaPolicy(models)


def policy_from_project(project) -> SchemaPolicy:
    return SchemaPolicy({m.name:ModelPolicy(m.name,m.owner_relation,tuple(f.name for f in m.scalar_fields if f.policy_readonly)) for m in project.models})
