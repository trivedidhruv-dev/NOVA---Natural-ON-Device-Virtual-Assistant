import pkgutil
import langchain.agents

print(f"Submodules of langchain.agents:")
for loader, module_name, is_pkg in pkgutil.walk_packages(langchain.agents.__path__):
    print(module_name)
