# Architecture

The generator has four intentional boundaries: schema normalization, Prisma rendering, policy round-trip parsing, and route rendering. Policy consumers must read the parsed `SchemaPolicy`, not the original JSON policy object. This keeps Prisma comments observable as the transport format.

The next-stage security work must preserve the two-pass relation resolver and existing permissions contract.
