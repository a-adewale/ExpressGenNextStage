class PluginRegistry:
    def __init__(self): self._plugins=[]
    def register(self,plugin): self._plugins.append(plugin); return plugin
    @property
    def plugins(self): return tuple(self._plugins)
    def validate(self,project):
        for p in self._plugins: p.validate_project(project)
