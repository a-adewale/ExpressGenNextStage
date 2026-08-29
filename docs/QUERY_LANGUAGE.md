# Query language

Supported filter keys are `filter[field]` and `filter[field:op]`, with ops `eq`, `ne`, `lt`, `lte`, `gt`, `gte`, and `in`. Only scalar fields in each router's allow-list may be referenced.

The current implementation is syntactic only. Security policy composition is the next task.
