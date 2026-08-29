from pathlib import Path
from expressgen.generator import ExpressGenerator

def test_generate_files(enterprise_schema,tmp_path):
    files=ExpressGenerator().generate(enterprise_schema,tmp_path/"app")
    assert Path("routes/Task.js") in files
    text=(tmp_path/"app/routes/Task.js").read_text()
    assert "updateMany" in text
    assert '"assigneeId":req.user.id' in text
    # Known next-stage gap is observable: list reads use clientWhere directly.
    assert "where:clientWhere" in text
