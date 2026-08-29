def permissions_contract(model):
    return {"read":tuple(model.permissions.get("read") or ()),"write":tuple(model.permissions.get("write") or ())}
