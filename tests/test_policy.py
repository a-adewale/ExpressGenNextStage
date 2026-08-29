from expressgen.generator import ExpressGenerator
from expressgen.policy import extract_policy_from_prisma, policy_from_project

def test_policy_roundtrip(enterprise_schema):
    g=ExpressGenerator(); p=g.build(enterprise_schema); text=g._render_schema(p)
    assert extract_policy_from_prisma(text)==policy_from_project(p)
    parsed=extract_policy_from_prisma(text)
    assert parsed.for_model("User").readonly_fields == ("role",)
    assert parsed.for_model("Task").owner_relation == "assignee"
