# Testing strategy

The Python suite checks schema normalization, relation resolution, policy round-tripping, Zod/router rendering, query parsing, CLI behavior, and explicit known security gaps.

The next stage should add a real npm-backed Node runtime lane with generated routers, real Zod, and an in-memory Prisma-compatible delegate that evaluates AND clauses, pagination and cursor behavior.
