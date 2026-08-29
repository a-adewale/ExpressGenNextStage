# Threat model

Adversary: an authenticated ordinary user who knows or can guess another user's primary keys and can fully control query parameters and JSON request bodies.

Protected assets: tenant-owned rows, immutable role/ownership fields, and the existence of rows outside the caller's tenant.

Current write controls: ownership is injected server-side on create and included in update/delete predicates. Current known read gap: GET list and GET-by-id do not yet include the ownership predicate.

The next-stage implementation must treat client filters and cursors as untrusted input and compose them under an immutable policy predicate.
