from expressgen.prisma import build_project_spec
from expressgen.diagnostics import summarize_project

def test_summary(enterprise_schema):
    s=summarize_project(build_project_spec(enterprise_schema)); assert s["models"]==6 and s["relations"]>=5
