def compose_and(*clauses):
    parts=[c for c in clauses if c]
    if not parts: return {}
    if len(parts)==1: return parts[0]
    return {"AND":parts}
