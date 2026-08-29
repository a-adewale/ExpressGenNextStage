import argparse, sys
from .generator import ExpressGenerator, load_schema
from .errors import SchemaError

def parser():
    p=argparse.ArgumentParser(prog='expressgen'); sub=p.add_subparsers(dest='cmd',required=True)
    v=sub.add_parser('validate'); v.add_argument('schema')
    g=sub.add_parser('generate'); g.add_argument('schema'); g.add_argument('-o','--output',required=True); g.add_argument('--force',action='store_true')
    return p

def main(argv=None):
    args=parser().parse_args(argv); gen=ExpressGenerator()
    try:
        payload=load_schema(args.schema)
        if args.cmd=='validate':
            project=gen.build(payload); print(f'Schema is valid: {len(project.models)} model(s).'); return 0
        files=gen.generate(payload,args.output,args.force); print(f'Generated {len(files)} files in {args.output}'); return 0
    except SchemaError as exc:
        print(f'error: {exc}',file=sys.stderr); return 1
