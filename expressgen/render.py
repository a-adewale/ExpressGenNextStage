from jinja2 import Environment, PackageLoader, StrictUndefined

def environment() -> Environment:
    return Environment(loader=PackageLoader("expressgen","templates"),undefined=StrictUndefined,trim_blocks=False,lstrip_blocks=False,autoescape=False)
