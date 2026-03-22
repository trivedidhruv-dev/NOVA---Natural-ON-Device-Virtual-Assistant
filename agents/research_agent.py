from langchain_core.tools import tool
from llm_service import LLMService

@tool
def google_search_tool(query: str):
    """Searches the internet for information on a given topic."""
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=10))
            if not results:
                return "No useful information found on the internet for this query."
            return str(results)
    except Exception as e:
        return f"Warning: Live web search is temporarily unavailable or blocked. Synthesize the response purely based on your own knowledge. Error details: {str(e)}"

class ResearchAgent:
    def __init__(self, mode="groq"):
        self.llm = LLMService.get_llm(mode)
        self.tools = [google_search_tool]
        try:
            self.model_with_tools = self.llm.bind_tools(self.tools)
        except Exception:
            self.model_with_tools = self.llm

    def run(self, query: str):
        try:
            # First, invoke to see if it wants to use a tool
            msg = self.model_with_tools.invoke(query)

            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                # Execute tool
                tool_output = google_search_tool.invoke(msg.tool_calls[0]["args"])

                # Secondary prompt for synthesis
                synthesis_prompt = f"""
                Research Query: {query}
                Data Gathered: {tool_output}

                Generate a comprehensive markdown report based on this data. If the data indicates a live search failure, use your native knowledge to answer the query securely.
                """
                # Stream the synthesis
                response_stream = self.llm.stream(synthesis_prompt)
            else:
                # No tool called, just stream the response
                response_stream = self.llm.stream(query)

            # Generator to yield text chunks for st.write_stream
            def stream_generator():
                for chunk in response_stream:
                    yield chunk.content

            return stream_generator()
        except Exception as e:
            def error_generator():
                yield f"⚠️ Synthesis Error: Unstable connection. The agent failed to complete the research: {str(e)}"
            return error_generator()

