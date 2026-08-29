from expressgen.generator import ExpressGenerator

def test_write_rls_is_atomic(enterprise_schema):
    files=ExpressGenerator().render_files(enterprise_schema)
    task=files[next(p for p in files if str(p)=="routes/Task.js")]
    assert 'updateMany({where:{[PK]:id,"assigneeId":req.user.id}' in task
    assert 'deleteMany({where:{[PK]:id,"assigneeId":req.user.id}' in task

def test_read_rls_is_known_missing(enterprise_schema):
    files=ExpressGenerator().render_files(enterprise_schema)
    task=files[next(p for p in files if str(p)=="routes/Task.js")]
    assert "NEXT-STAGE GAP: read policy is NOT composed" in task
    assert "findUnique({where:{[PK]:id}})" in task
