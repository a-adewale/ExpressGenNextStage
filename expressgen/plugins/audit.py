class AuditPlugin:
    name="audit"
    def validate_project(self,project): return None
    def extra_files(self,project,routers):
        return {"middleware/audit.js": "export function audit(req,res,next){ next(); }\n"}
