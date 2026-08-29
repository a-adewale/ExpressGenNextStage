import pytest
from expressgen.pagination import parse_page
from expressgen.errors import SchemaError

def test_page_defaults(): assert parse_page({}).limit==50
@pytest.mark.parametrize("q",[{"limit":"0"},{"limit":"999"},{"offset":"-1"}])
def test_bad_pages(q):
    with pytest.raises(SchemaError): parse_page(q)
