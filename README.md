# ExpressGen — next-stage continuation codebase

This repository is a **continuation exercise** based on the selected Model A architecture. It is intentionally larger than the minimal prototype and keeps the existing Prisma model/relation engine while carrying policy metadata through Prisma `///` comments.

Current guarantees:

- deterministic JSON -> Prisma -> Express generation;
- two-pass relation resolution;
- `/// @@owner(<relation>)` and `/// @readonly` policy metadata;
- strict create/PUT/PATCH Zod shapes;
- owner foreign keys are server-managed;
- owner-protected PUT/PATCH/DELETE use an atomic ownership predicate;
- generated read routes intentionally **do not yet have owner RLS**;
- query filtering/pagination exists as a first-pass parser but is not yet composed with policy constraints;
- Python tests do not require npm; runtime fixtures may use stubs.

The next task should harden read isolation and query composition without replacing the core Prisma engine or the existing `permissions` contract.

## Layout

- `expressgen/prisma.py` — normalized model engine and two-pass relation resolver
- `expressgen/policy.py` — Prisma doc-comment policy parser
- `expressgen/router.py` — route specs and write-side RLS metadata
- `expressgen/filters.py` — client filter parser (deliberately not policy-aware yet)
- `expressgen/pagination.py` — cursor/offset helpers
- `expressgen/generator.py` — render, round-trip policy parse, generate
- `expressgen/templates/` — generated Express/Prisma/Zod files
- `tests/` — parser, schema, router, generation and security regression tests

## Baseline

```bash
python -m pip install -e ".[dev]"
pytest
python -m expressgen validate examples/enterprise_workspace.json
python -m expressgen generate examples/enterprise_workspace.json -o /tmp/expressgen-app --force
```

## Known next-stage gaps

1. GET list and GET-by-id are not owner filtered.
2. `filters.py` parses client filters but does not guarantee policy predicates cannot be weakened or shadowed.
3. offset pagination is implemented; cursor pagination is sketched but not wired to generated routes.
4. Node runtime tests are isolated from npm and therefore do not prove the exact production Zod package API.
5. no composite-key support.
