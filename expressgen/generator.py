from __future__ import annotations
import json
from pathlib import Path
from .errors import SchemaError
from .prisma import build_project_spec
from .policy import extract_policy_from_prisma, policy_from_project
from .router import build_router_specs
from .render import environment

class ExpressGenerator:
    def __init__(self): self.env=environment()

    def build(self,payload): return build_project_spec(payload)

    def _render_schema(self,project): return self.env.get_template('schema.prisma.j2').render(project=project)

    def _policy_roundtrip(self,project,prisma_text):
        parsed=extract_policy_from_prisma(prisma_text); expected=policy_from_project(project)
        if parsed != expected:
            raise SchemaError('Internal policy round-trip drift between project and Prisma AST comments')
        return parsed

    def render_files(self,payload):
        project=self.build(payload)
        prisma=self._render_schema(project)
        policy=self._policy_roundtrip(project,prisma)
        routers=build_router_specs(project,policy)
        ctx={'project':project,'routers':routers}
        out={Path('prisma/schema.prisma'):prisma,
             Path('package.json'):self.env.get_template('package.json.j2').render(**ctx),
             Path('index.js'):self.env.get_template('index.js.j2').render(**ctx),
             Path('lib/prisma.js'):self.env.get_template('prisma.js.j2').render(**ctx),
             Path('lib/validation.js'):self.env.get_template('validation.js.j2').render(**ctx),
             Path('lib/query.js'):self.env.get_template('query.js.j2').render(**ctx),
             Path('middleware/auth.js'):self.env.get_template('auth.js.j2').render(**ctx)}
        for r in routers:
            out[Path('routes')/f'{r.model_name}.js']=self.env.get_template('router.js.j2').render(project=project,router=r)
            out[Path('validation')/f'{r.model_name}.js']=self.env.get_template('zod.js.j2').render(router=r)
        return out

    def generate(self,payload,output_dir,force=False):
        output=Path(output_dir)
        if output.exists() and any(output.iterdir()):
            if not force: raise SchemaError(f'output directory {output} is not empty; use --force')
        output.mkdir(parents=True,exist_ok=True)
        files=self.render_files(payload)
        for rel,text in files.items():
            path=output/rel; path.parent.mkdir(parents=True,exist_ok=True); path.write_text(text,encoding='utf-8')
        return tuple(sorted(files))

def load_schema(path):
    try: return json.loads(Path(path).read_text(encoding='utf-8'))
    except OSError as exc: raise SchemaError(str(exc)) from exc
    except json.JSONDecodeError as exc: raise SchemaError(f'invalid JSON: {exc}') from exc
