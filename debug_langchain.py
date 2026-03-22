import langchain
import langchain.agents
import inspect

print(f"LangChain version: {langchain.__version__}")
print(f"langchain.agents location: {langchain.agents.__file__}")
print("Available in langchain.agents:")
print(dir(langchain.agents))
