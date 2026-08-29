def summarize_project(project):
    return {"models":len(project.models),"relations":sum(len(m.relation_fields) for m in project.models)}
