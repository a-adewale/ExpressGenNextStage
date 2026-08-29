import pytest
from expressgen.prisma import build_project_spec
from expressgen.errors import SchemaError

def test_two_pass_relations_and_owner_fk(enterprise_schema):
    p=build_project_spec(enterprise_schema)
    task=p.model_by_name("Task")
    assert task.scalar_by_name("assigneeId").policy_readonly is True
    assert task.scalar_by_name("projectId").generic_type == "string"
    user=p.model_by_name("User")
    assert any(r.source=="Task" for r in user.reverse_fields)

def test_owner_must_be_required_relation(enterprise_schema):
    bad=enterprise_schema.copy(); import copy; bad=copy.deepcopy(enterprise_schema)
    model=next(m for m in bad["models"] if m["name"]=="Task")
    model["fields"]["assignee"]["optional"]=True
    with pytest.raises(SchemaError,match="cannot be optional"): build_project_spec(bad)
