from __future__ import annotations
from typing import Any, Mapping
from .errors import SchemaError
from .naming import require_identifier, pluralize
from .schema_types import TYPE_MAP, ScalarField, RelationField, ReverseRelationField, ModelSpec, ProjectSpec

ALLOWED_PROVIDERS = {"postgresql", "sqlite"}


def _bool(raw: Mapping[str, Any], key: str, default: bool=False) -> bool:
    value = raw.get(key, default)
    if not isinstance(value, bool):
        raise SchemaError(f"{key} must be boolean")
    return value


def _parse_scalar(name: str, raw: Mapping[str, Any], context: str) -> ScalarField:
    generic = raw.get("type")
    if generic not in TYPE_MAP:
        raise SchemaError(f"{context}.type unsupported: {generic!r}")
    primary = _bool(raw, "primary")
    auto = _bool(raw, "auto")
    optional = _bool(raw, "optional")
    read_only = _bool(raw, "readOnly")
    updated = _bool(raw, "updatedAt")
    policy = raw.get("policy") or {}
    if not isinstance(policy, Mapping):
        raise SchemaError(f"{context}.policy must be object")
    unknown_policy = set(policy) - {"readonly"}
    if unknown_policy:
        raise SchemaError(f"{context}.policy unknown keys: {sorted(unknown_policy)}")
    policy_readonly = bool(policy.get("readonly", False))
    default = raw.get("default")
    return ScalarField(
        name=name, generic_type=generic, prisma_type=TYPE_MAP[generic],
        optional=optional, primary=primary, unique=_bool(raw,"unique"), default=default,
        auto=auto, updated_at=updated, read_only=read_only or auto or updated,
        policy_readonly=policy_readonly,
    )


def build_project_spec(payload: Mapping[str, Any]) -> ProjectSpec:
    if not isinstance(payload, Mapping):
        raise SchemaError("root schema must be object")
    db = payload.get("database") or {}
    provider = db.get("provider", "postgresql")
    if provider not in ALLOWED_PROVIDERS:
        raise SchemaError(f"database.provider unsupported: {provider}")
    url_env = db.get("urlEnv", "DATABASE_URL")
    api = payload.get("api") or {}
    base_path = api.get("basePath", "/api")
    raw_models = payload.get("models")
    if not isinstance(raw_models, list) or not raw_models:
        raise SchemaError("models must be a non-empty array")

    models: list[ModelSpec] = []
    raw_by_name: dict[str, Mapping[str, Any]] = {}
    # pass 1: model names + scalar fields
    for idx, raw_model in enumerate(raw_models):
        if not isinstance(raw_model, Mapping):
            raise SchemaError(f"models[{idx}] must be object")
        name = require_identifier(raw_model.get("name"), f"models[{idx}].name")
        if name in raw_by_name:
            raise SchemaError(f"duplicate model {name}")
        permissions = raw_model.get("permissions") or {}
        if not isinstance(permissions, Mapping):
            raise SchemaError(f"model {name}.permissions must be object")
        policy = raw_model.get("policy") or {}
        if not isinstance(policy, Mapping):
            raise SchemaError(f"model {name}.policy must be object")
        owner_relation = policy.get("owner")
        if owner_relation is not None:
            require_identifier(owner_relation, f"model {name}.policy.owner")
        model = ModelSpec(name=name, route=raw_model.get("route"), permissions=permissions, owner_relation=owner_relation)
        fields = raw_model.get("fields")
        if not isinstance(fields, Mapping) or not fields:
            raise SchemaError(f"model {name}.fields must be non-empty object")
        for field_name, raw_field in fields.items():
            require_identifier(field_name, f"model {name}.field")
            if not isinstance(raw_field, Mapping):
                raise SchemaError(f"model {name}.{field_name} must be object")
            if raw_field.get("type") != "relation":
                model.scalar_fields.append(_parse_scalar(field_name, raw_field, f"model {name}.{field_name}"))
        # require one primary key before relation pass
        try:
            model.primary_field
        except ValueError as exc:
            raise SchemaError(str(exc)) from exc
        models.append(model); raw_by_name[name]=raw_model

    project = ProjectSpec(provider, url_env, base_path, models)

    # pass 2: resolve relations and inject scalar FKs/reverse relations
    relation_names: set[str] = set()
    for model in models:
        fields = raw_by_name[model.name]["fields"]
        for field_name, raw_field in fields.items():
            if raw_field.get("type") != "relation":
                continue
            target_name = raw_field.get("target")
            if not isinstance(target_name, str):
                raise SchemaError(f"relation {model.name}.{field_name} target required")
            try: target = project.model_by_name(target_name)
            except KeyError as exc: raise SchemaError(f"relation {model.name}.{field_name} target {target_name} unknown") from exc
            optional = bool(raw_field.get("optional", False))
            fk_name = raw_field.get("foreignKey") or f"{field_name}Id"
            require_identifier(fk_name, f"relation {model.name}.{field_name}.foreignKey")
            relation_name = raw_field.get("relationName") or f"{model.name}_{field_name}_{target.name}"
            if relation_name in relation_names:
                raise SchemaError(f"duplicate relation name {relation_name}")
            relation_names.add(relation_name)
            target_pk = target.primary_field
            existing_fk = model.scalar_by_name(fk_name)
            if existing_fk is None:
                model.scalar_fields.append(ScalarField(
                    name=fk_name, generic_type=target_pk.generic_type, prisma_type=target_pk.prisma_type,
                    optional=optional, injected=True,
                ))
            elif existing_fk.generic_type != target_pk.generic_type:
                raise SchemaError(f"relation {model.name}.{field_name} FK type must match {target.name}.{target_pk.name}")
            owner = model.owner_relation == field_name
            relation = RelationField(field_name,target.name,fk_name,relation_name,optional,
                                     raw_field.get("onDelete"),raw_field.get("onUpdate"),owner)
            model.relation_fields.append(relation)
            target.reverse_fields.append(ReverseRelationField(
                name=raw_field.get("backref") or pluralize(model.name), source=model.name, relation_name=relation_name))

    # validate owner and freeze owner FK as policy readonly
    for model in models:
        if not model.owner_relation:
            continue
        relation = next((r for r in model.relation_fields if r.name == model.owner_relation), None)
        if relation is None:
            raise SchemaError(f"model {model.name}.policy.owner must name a declared relation")
        if relation.optional:
            raise SchemaError(f"model {model.name}.policy.owner cannot be optional")
        fk = model.scalar_by_name(relation.foreign_key)
        assert fk is not None
        fk.policy_readonly = True
    return project
