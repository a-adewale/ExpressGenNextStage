from dataclasses import dataclass, field
from typing import Any, Mapping

TYPE_MAP = {
    "string": "String",
    "integer": "Int",
    "number": "Float",
    "boolean": "Boolean",
    "datetime": "DateTime",
    "json": "Json",
}

@dataclass
class ScalarField:
    name: str
    generic_type: str
    prisma_type: str
    optional: bool = False
    primary: bool = False
    unique: bool = False
    default: Any = None
    auto: bool = False
    updated_at: bool = False
    read_only: bool = False
    injected: bool = False
    policy_readonly: bool = False

    @property
    def has_server_value(self) -> bool:
        return self.auto or self.updated_at or self.default is not None

    @property
    def rendered_type(self) -> str:
        return self.prisma_type + ("?" if self.optional else "")

@dataclass
class RelationField:
    name: str
    target: str
    foreign_key: str
    relation_name: str
    optional: bool = False
    on_delete: str | None = None
    on_update: str | None = None
    owner: bool = False

    @property
    def rendered_type(self) -> str:
        return self.target + ("?" if self.optional else "")

@dataclass
class ReverseRelationField:
    name: str
    source: str
    relation_name: str
    is_list: bool = True

@dataclass
class ModelSpec:
    name: str
    route: str | None
    permissions: Mapping[str, Any]
    owner_relation: str | None = None
    scalar_fields: list[ScalarField] = field(default_factory=list)
    relation_fields: list[RelationField] = field(default_factory=list)
    reverse_fields: list[ReverseRelationField] = field(default_factory=list)

    @property
    def primary_field(self) -> ScalarField:
        values = [f for f in self.scalar_fields if f.primary]
        if len(values) != 1:
            raise ValueError(f"Model {self.name} requires exactly one primary field")
        return values[0]

    def scalar_by_name(self, name: str) -> ScalarField | None:
        return next((f for f in self.scalar_fields if f.name == name), None)

@dataclass
class ProjectSpec:
    database_provider: str
    database_url_env: str
    base_path: str
    models: list[ModelSpec]

    def model_by_name(self, name: str) -> ModelSpec:
        for model in self.models:
            if model.name == name:
                return model
        raise KeyError(name)
