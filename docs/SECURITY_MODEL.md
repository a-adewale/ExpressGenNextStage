# Security model

Write-side ownership is enforced in the mutation predicate. A zero-row result is surfaced as 404 to avoid disclosing whether a row exists for another tenant.

Read-side ownership is currently a known gap. Client filters must never be merged in a way that can overwrite or weaken an owner predicate; use an explicit `AND` composition.
