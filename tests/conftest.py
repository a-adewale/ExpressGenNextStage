import copy, pytest
from pathlib import Path
from expressgen.generator import load_schema

@pytest.fixture
def enterprise_schema():
    return load_schema(Path(__file__).parents[1]/"examples"/"enterprise_workspace.json")
