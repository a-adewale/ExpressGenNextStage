from expressgen.prisma import build_project_spec
from expressgen.policy import policy_from_project
from expressgen.router import build_router_specs

def test_owner_router_write_policy(enterprise_schema):
    p=build_project_spec(enterprise_schema); specs=build_router_specs(p,policy_from_project(p))
    task=next(r for r in specs if r.model_name=="Task")
    assert task.owner.foreign_key=="assigneeId"
    assert "assigneeId" in task.readonly_fields
    assert all(f.name!="assigneeId" for f in task.zod_fields)

def test_filter_fields_are_scalar(enterprise_schema):
    p=build_project_spec(enterprise_schema); specs=build_router_specs(p,policy_from_project(p))
    task=next(r for r in specs if r.model_name=="Task")
    assert "title" in task.filter_fields and "assignee" not in task.filter_fields
