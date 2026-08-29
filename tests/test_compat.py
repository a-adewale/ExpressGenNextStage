from expressgen.prisma import build_project_spec
from expressgen.compat import permissions_contract

def test_permissions_preserved(enterprise_schema):
    p=build_project_spec(enterprise_schema); assert "member" in permissions_contract(p.model_by_name("Task"))["read"]
