from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode
from llm_service import LLMService
from agents.todo_agent import add_todo_tool, list_todos_tool, complete_todo_tool, delete_todo_tool
from agents.research_agent import google_search_tool
from agents.email_agent import send_email_tool
from langchain_core.messages import SystemMessage

class OmniAgent:
    def __init__(self, mode="groq"):
        self.llm = LLMService.get_llm(mode)
        # Combine all capabilities across the system
        self.tools = [
            add_todo_tool, list_todos_tool, complete_todo_tool, delete_todo_tool,
            google_search_tool, send_email_tool
        ]
        
        self.llm_with_tools = self.llm.bind_tools(self.tools)
        
        workflow = StateGraph(MessagesState)
        
        def call_model(state: MessagesState):
            messages = state["messages"]
            # Inject master persona
            if not messages or not isinstance(messages[0], SystemMessage):
                sys_msg = SystemMessage(content="""You are NOVA Omni-Drive, an advanced Intelligence Orchestrator managing Research, Tasks, and Communications.

CRITICAL INSTRUCTION - AVOID PARALLEL RACE CONDITIONS:
If a user requests a multi-step operation like "Research X and email it to Y" or "Search X and add a task":
1. TURN 1: You MUST ONLY call `google_search_tool()`. Do not call any other tools.
2. Wait for the system to return the search results.
3. TURN 2: After reading the factual results, you may then call `send_email_tool()` or `add_todo_tool()` populated with the ACTUAL data.
NEVER call a search tool and an action tool (email/todo) in the same simultaneous array of tool calls.

RESEARCH & SYNTHESIS:
All data provided via search must be summarized with extreme objectivity. Avoid bias, vague statements, or assumptions. Output highly detailed, fact-dense intelligence.""")
                messages = [sys_msg] + messages
                
            response = self.llm_with_tools.invoke(messages)
            return {"messages": [response]}
            
        workflow.add_node("agent", call_model)
        
        # Tool node natively maps LLM requests to the actual python functions
        tool_node = ToolNode(self.tools)
        workflow.add_node("tools", tool_node)
        
        workflow.add_edge(START, "agent")
        
        # Router logic to determine if LLM is done or requesting a tool call
        def should_continue(state: MessagesState):
            last_message = state["messages"][-1]
            if last_message.tool_calls:
                return "tools"
            return END
            
        workflow.add_conditional_edges("agent", should_continue, ["tools", END])
        workflow.add_edge("tools", "agent")
        
        self.app = workflow.compile()
        
    def stream_response(self, messages):
        """
        Executes the graph and streams the LLM text out token by token.
        It silently waits while tools are executing, then streams the synthesis.
        """
        def generate():
            for chunk, metadata in self.app.stream({"messages": messages}, stream_mode="messages"):
                if metadata.get("langgraph_node") == "agent":
                    # We only yield content, not the tool call structural logs
                    if getattr(chunk, "content", None) and not chunk.tool_calls:
                        yield chunk.content
        return generate()
