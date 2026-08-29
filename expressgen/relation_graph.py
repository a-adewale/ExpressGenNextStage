def relation_edges(project):
    return [(m.name,r.name,r.target) for m in project.models for r in m.relation_fields]
