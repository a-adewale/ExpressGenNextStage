from dataclasses import dataclass
from .errors import SchemaError
from .naming import lower_first, pluralize
from .policy import SchemaPolicy, policy_from_project

@dataclass(frozen=True)
class OwnerPolicy:
    relation_name: str
    foreign_key: str
    target_model: str

@dataclass(frozen=True)
class ZodField:
    name: str
    generic_type: str
    nullable: bool
    required: bool
    references_model: str | None = None

@dataclass(frozen=True)
class RouterSpec:
    model_name: str
    delegate_name: str
    mount_path: str
    pk_name: str
    pk_type: str
    read_roles: tuple[str,...]
    write_roles: tuple[str,...]
    owner: OwnerPolicy | None
    readonly_fields: tuple[str,...]
    zod_fields: tuple[ZodField,...]
    filter_fields: tuple[str,...]


def build_router_specs(project, policy: SchemaPolicy|None=None) -> list[RouterSpec]:
    policy = policy or policy_from_project(project)
    specs=[]; seen=set()
    for model in project.models:
        p=policy.for_model(model.name)
        owner=None
        if p.owner_relation:
            rel=next((r for r in model.relation_fields if r.name==p.owner_relation),None)
            if rel is None: raise SchemaError(f"owner relation {p.owner_relation} missing on {model.name}")
            owner=OwnerPolicy(rel.name,rel.foreign_key,rel.target)
        readonly=set(p.readonly_fields)
        fk_targets={r.foreign_key:r.target for r in model.relation_fields}
        writable=[f for f in model.scalar_fields if not f.read_only and f.name not in readonly]
        zod=tuple(ZodField(f.name,f.generic_type,f.optional,not f.optional and not f.has_server_value,fk_targets.get(f.name)) for f in writable)
        route=model.route or ('/'+pluralize(model.name))
        mount=project.base_path.rstrip('/')+route
        if mount in seen: raise SchemaError(f"duplicate mount path {mount}")
        seen.add(mount)
        read_roles=tuple(model.permissions.get('read') or ())
        write_roles=tuple(model.permissions.get('write') or ())
        specs.append(RouterSpec(model.name,lower_first(model.name),mount,model.primary_field.name,model.primary_field.generic_type,
                                read_roles,write_roles,owner,tuple(readonly),zod,tuple(f.name for f in model.scalar_fields if not f.read_only)))
    return specs
