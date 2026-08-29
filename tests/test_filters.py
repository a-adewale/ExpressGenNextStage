import pytest
from expressgen.filters import parse_filter_query, compile_prisma_where
from expressgen.errors import SchemaError

def test_client_filters_compile():
    terms=parse_filter_query({"filter[priority:gte]":"2","filter[done]":"false"},{"priority","done"})
    where=compile_prisma_where(terms)
    assert where["priority"]=={"gte":"2"}
    assert where["done"]=="false"

def test_unknown_filter_rejected():
    with pytest.raises(SchemaError): parse_filter_query({"filter[assigneeId]":"victim"},{"title"})
