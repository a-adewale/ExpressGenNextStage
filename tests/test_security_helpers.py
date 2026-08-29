from expressgen.security import compose_and

def test_compose_and_never_overwrites():
    assert compose_and({"ownerId":"u1"},{"status":"open"})=={"AND":[{"ownerId":"u1"},{"status":"open"}]}
