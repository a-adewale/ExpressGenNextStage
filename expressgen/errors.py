class SchemaError(ValueError):
    """Invalid generator input or unsupported schema construct."""

class PolicyParseError(ValueError):
    """Malformed policy metadata embedded in Prisma doc comments."""
