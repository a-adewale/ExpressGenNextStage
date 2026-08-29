from expressgen.cli import main

def test_validate_cli(capsys):
    assert main(["validate","examples/enterprise_workspace.json"])==0
    assert "Schema is valid" in capsys.readouterr().out
